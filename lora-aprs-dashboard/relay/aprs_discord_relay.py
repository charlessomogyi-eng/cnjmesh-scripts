#!/usr/bin/env python3
"""One-way APRS -> Discord relay. Nothing ever goes from Discord to APRS.

The relay logs in to APRS-IS under its own callsign-SSID (default K2GIA-12),
independent of the iGate and of Graywolf. Modes:

  forecast   Ask WXBOT for the NWS forecast for each region (zip code by
             message), wait for the replies, post one Discord message per region, exit.
             Meant to run from a systemd timer once or twice a day.

  listen     Stay connected and post to Discord:
               - messages addressed to the relay's SSID (e.g. NJLORA group
                 traffic delivered by ANSRVR), and
               - decoded weather packets from stations named in WX_WATCH
                 (at most one post per station per WX_INTERVAL_MIN).

Everything comes from environment variables (see relay.env.example), so the
webhook URL never sits in the repo. Add --dry-run to print what would be
posted instead of posting it.

  watchdog   Run every 10 minutes from a timer. Alerts a PRIVATE channel once
             per problem (relay timer/service down, last forecast failed or
             stale, dashboard down, K2GIA-10 silent) and says when it clears.

  rf         Stay running on cnjmesh3 and post the text messages K2GIA-10 hears
             (RF channel) or transmits (Internet channel: internet messages
             gated to LoRa), read from the dashboard's /api/packets. Same
             filters as the 2 m relay: no beacons, positions, acks, junk,
             very short text, or blocklisted stations (ANSRVR etc.).

  onair      Stay running and post each station heard over the radio (any
             iGate) within ONAIR_RADIUS_KM, once a day, labelled 2 m or LoRa.
             Skips internet-only stations, weather, digis/iGates, objects.
             Transmits nothing.

The relay only transmits APRS-IS messages: the WXBOT queries, acks for
replies it receives, and (optional) one "J <group>" join to ANSRVR.
"""
import argparse
import json
import os
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

VERS = "k2gia-aprs-discord-relay 0.1"
USER_AGENT = "k2gia-aprs-discord-relay/0.1"

REGIONS = (("North NJ", "FORECAST_NORTH"),
           ("Central NJ", "FORECAST_CENTRAL"),
           ("South NJ", "FORECAST_SOUTH"))


# --------------------------------------------------------------- APRS bits

def passcode(call: str) -> int:
    """Standard public APRS-IS passcode hash (derived from the callsign)."""
    call = call.split("-")[0].upper()
    h = 0x73E2
    for i in range(0, len(call), 2):
        h ^= ord(call[i]) << 8
        if i + 1 < len(call):
            h ^= ord(call[i + 1])
    return h & 0x7FFF


def message_packet(src: str, dest: str, text: str, msgid: str = "") -> str:
    addressee = dest.ljust(9)[:9]
    tail = "{" + msgid if msgid else ""
    return f"{src}>APRS,TCPIP*::{addressee}:{text}{tail}\r\n"


MSG_RE = re.compile(r"^([A-Za-z0-9\-]+)>[^:]*::(.{9}):(.*)$")
ANY_RE = re.compile(r"^([A-Za-z0-9\-]+)>[^:]*:(.*)$")


def parse_message(line: str):
    """-> (src, addressee, text, msgid) for an APRS message packet, else None."""
    m = MSG_RE.match(line.strip())
    if not m:
        return None
    src, addressee, body = m.group(1), m.group(2).strip(), m.group(3)
    msgid = ""
    if "{" in body:
        body, msgid = body.rsplit("{", 1)
        msgid = msgid.strip()
    return src.upper(), addressee.upper(), body.strip(), msgid


def parse_packet(line: str):
    """-> (src, info) for any APRS-IS packet line, else None."""
    m = ANY_RE.match(line.strip())
    return (m.group(1).upper(), m.group(2)) if m else None


COMPASS = ("N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
           "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW")


def _num(v):
    try:
        return int(v)
    except (TypeError, ValueError):
        return None


def decode_wx(info: str, station: str = ""):
    """Turn an APRS weather packet's info field into one readable sentence.

    Handles the positional form (`...N/...W_220/004g010t034r000p000h62b10160`)
    and the positionless form (`_10090556c220s004g010t034...`).
    Returns None if this is not a weather packet or has nothing readable.
    """
    f = {}
    m = re.search(r"_(\d{3}|\.{3}|\s{3})/(\d{3}|\.{3}|\s{3})(.*)$", info)
    if m:
        f["c"], f["s"] = _num(m.group(1)), _num(m.group(2))
        rest, tags = m.group(3), "gtrpPhb"
    else:
        m = re.match(r"_\d{8}(.*)$", info)
        if not m:
            return None
        rest, tags = m.group(1), "csgtrpPhb"
    for tag, val in re.findall(r"([%s])(-?\d{2,5}|\.{2,5})" % tags, rest):
        f.setdefault(tag, _num(val))

    parts = []
    if f.get("t") is not None:
        parts.append(f"{f['t']}°F")
    if f.get("s") is not None:
        if f["s"] == 0:
            parts.append("wind calm")
        else:
            w = f"wind {f['s']} mph"
            if f.get("c") is not None:
                w += f" from the {COMPASS[int((f['c'] % 360) / 22.5 + 0.5) % 16]}"
            if f.get("g"):
                w += f", gusting {f['g']}"
            parts.append(w)
    if f.get("h") is not None:
        parts.append(f"humidity {100 if f['h'] == 0 else f['h']}%")
    if f.get("b") is not None:
        parts.append(f"pressure {f['b'] / 10 * 0.02953:.2f} inHg")
    if f.get("r") is not None:
        parts.append(f"rain {f['r'] / 100:.2f} in last hour")
    if f.get("p") is not None and f["p"] > 0:
        parts.append(f"{f['p'] / 100:.2f} in last 24 h")
    if not parts:
        return None
    who = f"**{station}** " if station else ""
    return f"{who}weather: " + ", ".join(parts)


class AprsIs:
    """Minimal APRS-IS client: login, send a line, read whatever has arrived."""

    def __init__(self, host, port, call, aprs_filter, log=print):
        self.host, self.port, self.call = host, port, call
        self.filter, self.log = aprs_filter, log
        self.sock, self.buf = None, b""

    def connect(self, timeout=20):
        self.sock = socket.create_connection((self.host, self.port), timeout=15)
        self.sock.settimeout(1.0)
        self.buf = b""
        login = (f"user {self.call} pass {passcode(self.call)} vers {VERS}"
                 f" filter {self.filter}\r\n")
        self.sock.sendall(login.encode())
        end = time.time() + timeout
        while time.time() < end:
            for line in self.read():
                if line.startswith("#") and "logresp" in line:
                    if "unverified" in line:
                        raise RuntimeError(f"APRS-IS login not verified: {line}")
                    self.log(f"aprs-is: {line}")
                    return
        raise RuntimeError("no APRS-IS login reply")

    def send(self, line: str):
        self.sock.sendall(line.encode())

    def read(self):
        """Lines that arrived within about a second (may be empty)."""
        try:
            chunk = self.sock.recv(4096)
        except socket.timeout:
            chunk = None
        if chunk == b"":
            raise ConnectionError("APRS-IS closed the connection")
        if chunk:
            self.buf += chunk
        out = []
        while b"\n" in self.buf:
            raw, self.buf = self.buf.split(b"\n", 1)
            text = raw.decode("utf-8", "replace").strip()
            if text:
                out.append(text)
        return out

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


# ------------------------------------------------------------- Discord bit

def post_discord(url, text, dry_run=False, username="NJ LoRa APRS relay", log=print, silent=False):
    """silent: send as a Discord silent message (flag 1<<12, SUPPRESS_NOTIFICATIONS), so it
    triggers no push or desktop alert for anyone. DISCORD_SILENT=0 in the env turns it off."""
    text = text[:1900]
    if dry_run or not url:
        log("---- DISCORD (dry run, not posted) ----\n" + text + "\n----")
        return True
    payload = {"content": text, "username": username, "allowed_mentions": {"parse": []}}
    if silent and os.environ.get("DISCORD_SILENT", "1") != "0":
        payload["flags"] = 1 << 12
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json", "User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            r.read()
        return True
    except urllib.error.HTTPError as e:
        log(f"discord: HTTP {e.code} {e.reason}")  # never print the URL
    except Exception as e:
        log(f"discord: {type(e).__name__}")
    return False


# ------------------------------------------------------------ configuration

def load_env_file(path):
    """Read KEY=VALUE lines (no export, no quotes needed) into os.environ."""
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            os.environ.setdefault(k.strip(), v.strip().strip("'\""))


def config(env=None):
    e = os.environ if env is None else env
    g = lambda k, d="": (e.get(k) or d).strip()
    return {
        "call": g("RELAY_CALL", "K2GIA-12").upper(),
        "host": g("APRS_HOST", "rotate.aprs2.net"),
        "port": int(g("APRS_PORT", "14580")),
        "webhook": g("DISCORD_WEBHOOK_URL"),
        "when": g("FORECAST_WHEN"),            # "", "today" or "tomorrow"
        "regions": [(name, g(var)) for name, var in REGIONS if g(var)],
        "quiet": float(g("REPLY_QUIET_SECONDS", "20")),
        "maxwait": float(g("REPLY_MAX_SECONDS", "60")),
        "group": g("NJLORA_GROUP"),            # e.g. NJLORA
        "join": g("NJLORA_JOIN") == "1",
        "wx_watch": [c.upper() for c in g("WX_WATCH").split() if c],
        "wx_interval": float(g("WX_INTERVAL_MIN", "60")) * 60,
        "rate": int(g("RATE_PER_MIN", "6")),
        # rf mode: text messages K2GIA-10 hears or sends, read from the dashboard
        "dashboard": g("DASHBOARD_URL", "http://127.0.0.1:8090").rstrip("/"),
        "rf_webhook": g("DISCORD_WEBHOOK_RF") or g("DISCORD_WEBHOOK_URL"),
        # tactical group chats: messages to these names go to their own channel
        "groups": {x.upper() for x in g("GROUP_NAMES", "").split()},
        "group_webhook": g("DISCORD_WEBHOOK_GROUP"),
        # Internet messages (APRS-IS gated to LoRa) can go to their own channel
        "is_webhook": g("DISCORD_WEBHOOK_IS") or g("DISCORD_WEBHOOK_RF")
                      or g("DISCORD_WEBHOOK_URL"),
        # same noise sources the 2 m relay blocks; matched on sender or addressee
        "blocklist": {c.upper() for c in g(
            "RF_BLOCKLIST", "ANSRVR 9W2KEY-12 CT7AQH-5 OTA QRX MPAD UTC WXBOT CQSRVR WLNK-1 EMAIL-2 SMSGTE").split()},
        "rf_poll": float(g("RF_POLL_SECONDS", "10")),
        "rf_rate": int(g("RF_RATE_PER_MIN", "10")),
        "rf_call": g("IGATE_CALL", "K2GIA-10").upper(),
        # watchdog mode: alerts go to a PRIVATE channel, never the public ones
        "alert_webhook": g("ALERT_WEBHOOK_URL"),
        "wd_units": g("WATCH_UNITS",
                      "aprs-discord-forecast.timer aprs-discord-rf.service").split(),
        "wd_state": g("WATCHDOG_STATE",
                      "/var/lib/aprs-discord-watchdog/state.json"),
        "silent_hours": float(g("IGATE_SILENT_HOURS", "3")),
        "forecast_max_age_h": float(g("FORECAST_MAX_AGE_HOURS", "30")),
        "node": g("NODE_LABEL") or socket.gethostname(),
        # onair mode: first-heard-today stations, 2 m and LoRa, from APRS-IS
        "onair_webhook": g("DISCORD_WEBHOOK_ONAIR"),
        "onair_call": g("ONAIR_CALL", "K2GIA-13").upper(),
        "onair_lat": float(g("ONAIR_LAT")) if g("ONAIR_LAT") else None,
        "onair_lon": float(g("ONAIR_LON")) if g("ONAIR_LON") else None,
        "onair_km": float(g("ONAIR_RADIUS_KM", "175")),
        "onair_lora": {c.upper() for c in g("ONAIR_LORA_IGATES", "K2GIA-10").split()},
        "onair_rate": int(g("ONAIR_RATE_PER_MIN", "10")),
        # 2 m posts only for stations in these states (LoRa uses the whole circle)
        "onair_2m_states": {x.upper() for x in g("ONAIR_2M_STATES", "NJ").split()},
        # message senders with no known position post only if one of these iGates heard them
        "onair_local_igates": {c.upper() for c in g("ONAIR_LOCAL_IGATES", "K2GIA-1 K2GIA-10").split()},
        # 🆕 tag for stations never posted before, once the all-time list is this many days old
        "onair_new_after_days": int(g("ONAIR_NEW_AFTER_DAYS", "7")),
        # today's stations as JSON for the dashboard's on-air map tab
        "onair_map_file": g("ONAIR_MAP_FILE", "/run/aprs-discord-onair/today.json"),
        "onair_state": g("ONAIR_STATE", "/var/lib/aprs-discord-onair/state.json"),
    }


# ----------------------------------------------------------------- forecast

def collect_replies(conn, call, bot, quiet, maxwait, query, log=print):
    """Wait for the bot's reply lines to `query`, ack each, return them in order."""
    replies, seen = [], set()
    start = last = time.time()
    resent = False
    while True:
        now = time.time()
        if replies and now - last > quiet:
            break
        if now - start > maxwait:
            break
        if not replies and not resent and now - start > min(20, maxwait / 2):
            log(f"no reply yet from {bot}; sending the query once more")
            conn.send(message_packet(call, bot, query, "9"))
            resent = True
        for line in conn.read():
            msg = parse_message(line)
            if not msg:
                continue
            src, dest, text, msgid = msg
            if src != bot or dest != call:
                continue
            if text.lower().startswith(("ack", "rej")) and len(text) < 12:
                continue
            if msgid:
                conn.send(message_packet(call, bot, "ack" + msgid))
                if msgid in seen:
                    continue
                seen.add(msgid)
            replies.append(text)
            last = time.time()
    return replies


def run_forecast(cfg, dry_run=False, log=print):
    if not cfg["regions"]:
        log("no FORECAST_NORTH / FORECAST_CENTRAL / FORECAST_SOUTH set")
        return 2
    conn = AprsIs(cfg["host"], cfg["port"], cfg["call"],
                  f"g/{cfg['call']}", log)
    conn.connect()
    posts, failed = [], False
    try:
        for n, (name, zipcode) in enumerate(cfg["regions"], start=1):
            query = f"{zipcode} {cfg['when']}".strip()
            conn.send(message_packet(cfg["call"], "WXBOT", query, str(n)))
            log(f"asked WXBOT for {name}")
            replies = collect_replies(conn, cfg["call"], "WXBOT",
                                      cfg["quiet"], cfg["maxwait"], query, log)
            if replies:
                posts.append(f"**{name} forecast** (National Weather Service)\n"
                             + " ".join(replies))
            else:
                log(f"no reply for {name}")
    finally:
        conn.close()
    if not posts:
        log("WXBOT never answered; nothing posted")
        return 2
    # One Discord message per region, so nobody has to read the other regions.
    for text in posts:
        if not post_discord(cfg["webhook"], text, dry_run, log=log):
            failed = True
        time.sleep(0 if dry_run else 1)
    return 1 if failed else 0


# ------------------------------------------------------------------- listen

class Limiter:
    def __init__(self, per_min):
        self.per_min, self.stamps = per_min, []

    def ok(self, now=None):
        now = time.time() if now is None else now
        self.stamps = [t for t in self.stamps if now - t < 60]
        if len(self.stamps) >= self.per_min:
            return False
        self.stamps.append(now)
        return True


class Health:
    """Tell the private alerts channel when Discord posts keep failing.

    A post that fails 3 times in a row (or a webhook that Discord says no
    longer exists) raises ONE alert; a later success says it recovered.
    The 'already told you' flag is set only after the alert was accepted.
    """

    def __init__(self, alert, threshold=3):
        self.alert, self.threshold = alert, threshold
        self.fails, self.told = {}, set()

    def result(self, key, ok, problem, immediate=False):
        if ok:
            self.fails[key] = 0
            if key in self.told and self.alert(f"✅ recovered: {key} is fine again."):
                self.told.discard(key)
            return
        self.fails[key] = self.fails.get(key, 0) + 1
        if key not in self.told and (immediate or self.fails[key] >= self.threshold):
            if self.alert(f"⚠️ {problem}"):
                self.told.add(key)


def webhook_status(url, opener=urllib.request.urlopen):
    """GET the webhook (this posts nothing). 'ok', 'dead' (Discord says it
    is gone or invalid) or 'unknown' (network trouble; do not alarm)."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with opener(req, timeout=15) as r:
            r.read()
        return "ok"
    except urllib.error.HTTPError as e:
        return "dead" if e.code in (401, 404) else "unknown"
    except Exception:
        return "unknown"


def handle_line(line, cfg, state, post, send):
    """One APRS-IS line -> maybe a Discord post. Pure enough to test."""
    call = cfg["call"]
    msg = parse_message(line)
    if msg:
        src, dest, text, msgid = msg
        if dest != call:
            return
        if msgid:
            send(message_packet(call, src, "ack" + msgid))
        if text.lower().startswith(("ack", "rej")) and len(text) < 12:
            return
        key = (src, msgid, text)
        now = time.time()
        state["dupes"] = {k: t for k, t in state["dupes"].items() if now - t < 600}
        if key in state["dupes"]:
            return
        state["dupes"][key] = now
        label = cfg["group"] or "APRS message"
        body = text if src == "ANSRVR" else f"{src}: {text}"
        post(f"**{label}** — {body}")
        return
    pkt = parse_packet(line)
    if pkt and pkt[0] in cfg["wx_watch"]:
        src, info = pkt
        now = time.time()
        if now - state["wx_last"].get(src, 0) < cfg["wx_interval"]:
            return
        text = decode_wx(info, src)
        if text:
            state["wx_last"][src] = now
            post(text)


def run_listen(cfg, dry_run=False, log=print):
    flt = f"g/{cfg['call']}"
    if cfg["wx_watch"]:
        flt += " b/" + "/".join(cfg["wx_watch"])
    limiter = Limiter(cfg["rate"])
    state = {"dupes": {}, "wx_last": {}}

    def post(text):
        if not limiter.ok():
            log("rate limit: dropped one post")
            return
        post_discord(cfg["webhook"], text, dry_run, log=log)

    delay = 5
    while True:
        conn = AprsIs(cfg["host"], cfg["port"], cfg["call"], flt, log)
        try:
            conn.connect()
            delay = 5
            if cfg["join"] and cfg["group"]:
                conn.send(message_packet(cfg["call"], "ANSRVR",
                                         f"J {cfg['group']}", "1"))
                log(f"asked ANSRVR to join {cfg['group']}")
            while True:
                for line in conn.read():
                    handle_line(line, cfg, state, post, conn.send)
        except KeyboardInterrupt:
            conn.close()
            return 0
        except Exception as e:
            log(f"connection lost ({type(e).__name__}: {e}); retry in {delay}s")
            conn.close()
            time.sleep(delay)
            delay = min(delay * 2, 300)


# ----------------------------------------------------------------------- rf

RF_INFO_RE = re.compile(r"^:?:?(.{9}):(.*)$", re.S)
# How the dashboard stores a message K2GIA-10 transmitted (syslog "TX / MESSAGE /"
# line, firmware V4): "SENDER ---> DEST:text{id". No sender field on the row.
TX_INFO_RE = re.compile(r"^(\S+) ---> ([^:\s]{1,9}):(.*)$", re.S)
# Dedupe windows: a message with an id is deduped on it for 30 minutes, because
# APRSdroid retries an unacked message up to 7 times, 3 to 4 minutes apart.
DUPE_SECS, DUPE_SECS_MSGID = 120, 1800
# Bulletins and NWS statements are re-sent for hours with the same text: once per 12 h.
DUPE_SECS_BULLETIN = 12 * 3600


def dupe_window(key):
    if key[2].startswith(("BLN", "NWS")):
        return DUPE_SECS_BULLETIN
    return DUPE_SECS_MSGID if key[4] else DUPE_SECS


def rf_event(row, igate="K2GIA-10", blocklist=(), groups=()):
    """One dashboard packet row -> (dedupe key, channel, Discord text), or None.

    Only text messages: no positions, beacons, telemetry, acks, rejects, CRC
    errors, junk, text under 3 characters, or blocklisted stations.
    channel is "rf" for a message the iGate heard, "is" for one it transmitted
    (K2GIA-10 sends internet messages out over LoRa when the addressee was
    heard on RF; it can also be a digipeated copy or a query reply).
    """
    if row.get("type") != "message" or row.get("kind") not in ("rx", "tx"):
        return None
    info = row.get("info") or ""
    sender = (row.get("sender") or "?").upper()
    t = TX_INFO_RE.match(info) if row["kind"] == "tx" else None
    if t:
        sender, dest, body = t.group(1).upper(), t.group(2).upper(), t.group(3)
    else:
        m = RF_INFO_RE.match(info)
        if not m:
            return None
        dest, body = m.group(1).strip().upper(), m.group(2)
    text, msgid = body.strip(), ""
    if "{" in text:
        text, msgid = text.rsplit("{", 1)
        text, msgid = text.strip(), msgid.strip()
    if len(text) < 3 or (text.lower().startswith(("ack", "rej")) and len(text) < 12):
        return None
    if re.match(r"^[A-Za-z0-9]{1,5}:\s*(auto-?)?(ack|rej)\b", text, re.I):   # "AA:ack", "AA: auto-ack"
        return None
    # any auto-answer: the spec says they begin "AA:" (Dec 10); tolerate stray leading bytes
    if re.match(r"^[^A-Za-z0-9]*AA:", text, re.I):
        return None
    # telemetry set-up messages a station sends to itself (PARM./UNIT./EQNS./BITS.)
    if text.upper().startswith(("PARM.", "UNIT.", "UNITS.", "EQNS.", "BITS.")) or sender == dest:
        return None
    # #APRSThursday group chatter (ANSRVR group HOTG): too much volume (Charlie, Dec 9)
    if re.match(r"^(N:|CQ\s+|U\s+)?HOTG\b", text, re.I):
        return None
    # raw NWS statements (NWS_STMNT, NWS_WARN...): zone codes nobody reads (Charlie, Dec 6)
    if dest.startswith("NWS"):
        return None
    if sum(1 for c in text if c.isprintable()) < 0.9 * len(text):
        return None
    if sender in blocklist or dest in blocklist:
        return None
    # tactical group chat (e.g. NJAPRS): its own Discord channel, before the bot
    # filter below (a group name has no digit, like a bot's)
    if dest in groups:
        # neutral on purpose (multi-state channel; not labelled from one station's point of view)
        return ((row["kind"], sender, dest, text, msgid), "group",
                f"👥 **{dest}** · **{sender}**: {text[:200]}")
    # bots/services (no digit in the base call: MPAD, UTC, WXNOW, WLNK-1, EMAIL-2...)
    if any(c and not any(ch.isdigit() for ch in c.split("-")[0]) for c in (sender, dest)):
        return None
    if row["kind"] == "rx":
        channel, icon, via = "rf", "📡", f"LoRa, heard by {igate}"
    else:
        channel, icon, via = "is", "🌐", f"internet, sent out on LoRa by {igate}"
    # NWS statements repeat with the zone list in a different order: key on
    # "time,event" only, e.g. "071400z,Coastal Flood"
    keytext = ",".join(text.split(",")[:2]) if dest.startswith("NWS") else text
    return ((row["kind"], sender, dest, keytext, msgid), channel,
            f"{icon} From: {sender} · To: {dest} · Msg: **{text[:200].replace('*', chr(92) + '*')}**\n"
            f"-# Via: {via} · {time.strftime('%-I:%M %p')}")


def fetch_packets(base, limit=200):
    req = urllib.request.Request(f"{base}/api/packets?limit={limit}",
                                 headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())


def rf_poll_once(cfg, state, post, fetch=fetch_packets):
    """Fetch recent packets, post the new text messages, oldest first."""
    rows = fetch(cfg["dashboard"])
    rows.sort(key=lambda r: r.get("id", 0))
    now = time.time()
    state["dupes"] = {k: t for k, t in state["dupes"].items()
                      if now - t < dupe_window(k)}
    fresh = [r for r in rows if r.get("id", 0) > state["last_id"]]
    if rows:
        state["last_id"] = max(state["last_id"], rows[-1].get("id", 0))
    if state["first"]:                 # don't repost history on start-up
        state["first"] = False
        return 0
    n = 0
    for row in fresh:
        ev = rf_event(row, cfg["rf_call"], cfg["blocklist"], cfg.get("groups", ()))
        if not ev or ev[0] in state["dupes"]:
            continue
        if ev[1] == "group":       # posted from APRS-IS by the onair service (g/ filter)
            continue
        state["dupes"][ev[0]] = now
        post(ev[2], ev[1])
        n += 1
    return n


def run_rf(cfg, dry_run=False, log=print, status=webhook_status):
    limiter = Limiter(cfg["rf_rate"])
    state = {"dupes": {}, "last_id": 0, "first": True}
    node = cfg["node"]

    def alert(text):
        if not cfg["alert_webhook"]:
            log(f"(no ALERT_WEBHOOK_URL) {text}")
            return False
        return post_discord(cfg["alert_webhook"], f"{node} rf relay: {text}",
                            dry_run, log=log)

    health = Health(alert)
    names = {"rf": "RF channel", "is": "Internet channel", "group": "group channel"}

    def hook_for(channel):
        if channel == "group":
            return cfg.get("group_webhook") or cfg["rf_webhook"]
        return cfg["is_webhook"] if channel == "is" else cfg["rf_webhook"]

    def post(text, channel="rf"):
        if not limiter.ok():
            log("rate limit: dropped one post")
            return
        ok = post_discord(hook_for(channel), text, dry_run, log=log,
                          silent=channel in ("rf", "is"))
        if not dry_run and hook_for(channel):
            health.result(f"post-{channel}", ok,
                          f"posts to the {names[channel]} keep failing "
                          "(webhook deleted? see journalctl -u aprs-discord-rf)")

    def check_webhooks():
        for channel in ("rf", "is", "group"):
            url = hook_for(channel)
            if channel == "group" and not cfg.get("group_webhook"):
                continue
            if not url:
                continue
            st = status(url)
            if st != "unknown":
                health.result(f"webhook-{channel}", st == "ok",
                              f"the {names[channel]} webhook no longer exists "
                              "or was rejected by Discord; make a new one",
                              immediate=True)

    log(f"watching {cfg['dashboard']} for text messages")
    next_check = time.time() + 60
    while True:
        try:
            rf_poll_once(cfg, state, post)
        except KeyboardInterrupt:
            return 0
        except Exception as e:
            log(f"dashboard fetch failed ({type(e).__name__}); will retry")
        if not dry_run and time.time() >= next_check:
            next_check = time.time() + 3600
            try:
                check_webhooks()
            except Exception as e:
                log(f"webhook check failed ({type(e).__name__})")
        time.sleep(cfg["rf_poll"])


# ------------------------------------------------------------------- on air

# "Who's on the air": post each station heard over the radio within ONAIR_RADIUS_KM
# of ONAIR_LAT/ONAIR_LON, once per day, labelled 2 m or LoRa. Read from APRS-IS
# (any iGate in the area), so one connection covers both bands. Skipped: stations
# only on the internet, weather stations, digipeaters/iGates, objects and items.

# Destination ("tocall") prefixes of LoRa APRS firmware: CA2RXU iGate/tracker,
# F4MLV LVGL tracker, OE5BPA iGate/tracker, lora-aprs-pager (experimental).
LORA_TOCALLS = ("APLRG", "APLRT", "APLVG", "APLG0", "APLT0", "APZPGR")
RF_QCONSTRUCTS = {"qAR", "qAr", "qAo", "qAO"}
HEADER_RE = re.compile(r"^([A-Za-z0-9\-]+)>([A-Za-z0-9\-]+)((?:,[^,:]+)*):(.*)$", re.S)


def b91(s):
    n = 0
    for ch in s:
        n = n * 91 + ord(ch) - 33
    return n


def _ddmm(txt, deg_len):
    txt = txt.replace(" ", "0")
    return int(txt[:deg_len]) + float(txt[deg_len:]) / 60


def decode_position(dest, info):
    """-> (lat, lon, table, code) for position and Mic-E packets, else None."""
    if not info:
        return None
    dti = info[0]
    try:
        if dti in "`'\x1c\x1d" and len(info) >= 9:          # Mic-E
            d = dest.split("-")[0].upper()
            if len(d) != 6:
                return None
            digits = []
            for c in d:
                if c.isdigit():
                    digits.append(int(c))
                elif "A" <= c <= "J":
                    digits.append(ord(c) - 65)
                elif "P" <= c <= "Y":
                    digits.append(ord(c) - 80)
                elif c in "KLZ":
                    digits.append(0)
                else:
                    return None
            lat = digits[0] * 10 + digits[1] + (digits[2] * 10 + digits[3]
                                                 + (digits[4] * 10 + digits[5]) / 100) / 60
            if not ("P" <= d[3] <= "Z"):
                lat = -lat
            lon_d = ord(info[1]) - 28 + (100 if "P" <= d[4] <= "Z" else 0)
            if 180 <= lon_d <= 189:
                lon_d -= 80
            elif 190 <= lon_d <= 199:
                lon_d -= 190
            lon_m = ord(info[2]) - 28
            if lon_m >= 60:
                lon_m -= 60
            lon = lon_d + (lon_m + (ord(info[3]) - 28) / 100) / 60
            if "P" <= d[5] <= "Z":
                lon = -lon
            return lat, lon, info[8], info[7]
        if dti in "!=":
            body = info[1:]
        elif dti in "/@":
            body = info[8:]
        else:
            return None
        if body[:1].isdigit():                                 # uncompressed
            if len(body) < 19:
                return None
            lat = _ddmm(body[0:7], 2) * (1 if body[7] in "Nn" else -1)
            lon = _ddmm(body[9:17], 3) * (-1 if body[17] in "Ww" else 1)
            return lat, lon, body[8], body[18]
        if len(body) >= 10:                                    # compressed
            lat = 90 - b91(body[1:5]) / 380926
            lon = -180 + b91(body[5:9]) / 190463
            return lat, lon, body[0], body[9]
    except (ValueError, IndexError):
        return None
    return None


def km_between(lat1, lon1, lat2, lon2):
    import math
    p1, p2 = math.radians(lat1), math.radians(lat2)
    a = (math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2)
         * math.sin(math.radians(lon2 - lon1) / 2) ** 2)
    return 6371 * 2 * math.asin(math.sqrt(min(1, a)))


def onair_classify(line, lora_infra=None):
    """Look at one APRS-IS line. Returns a dict with 'skip' set to a reason,
    or None for lines that are not packets. Learns LoRa iGates/digis into
    lora_infra (a set) from their own beacons.
    """
    m = HEADER_RE.match(line.strip())
    if not m:
        return None
    src, dest, path_s, info = m.group(1).upper(), m.group(2).upper(), m.group(3), m.group(4)
    path = [p for p in path_s.split(",") if p]
    lora_infra = set() if lora_infra is None else lora_infra
    lora_fw = dest.startswith(LORA_TOCALLS)
    ev = {"src": src, "dest": dest, "path": path, "skip": None}
    if info[:1] in ";)}":                     # objects, items, third-party
        ev["skip"] = "object"
        return ev
    qi = next((i for i, p in enumerate(path) if p.startswith("q")), None)
    q = path[qi] if qi is not None else ""
    igate = path[qi + 1].upper() if qi is not None and qi + 1 < len(path) else ""
    before = path[:qi] if qi is not None else path
    rf = q in RF_QCONSTRUCTS and not any(p.upper().startswith("TCP") for p in before)
    digis = [p.rstrip("*").upper() for p in before if p.endswith("*")]
    mm = re.match(r"^:([^:]{9}):(.*)$", info, re.S)
    if mm:                                     # APRS message: no position of its own
        to, text = mm.group(1).strip().upper(), mm.group(2).strip()
        tl = text.lower()
        noise = (len(text) < 2 or tl.startswith(("ack", "rej")) or to == src
                 or to.startswith(("NWS", "BLN")) or text.upper().startswith(
                     ("PARM.", "UNIT.", "UNITS.", "EQNS.", "BITS."))
                 or any(c and not any(ch.isdigit() for ch in c.split("-")[0]) for c in (src, to)))
        if noise:
            ev["skip"] = "msg_noise"
        elif not rf:
            ev["skip"] = "internet"
        else:
            lora = lora_fw or igate in lora_infra or any(d in lora_infra for d in digis)
            ev.update(msg=True, igate=igate, band="LoRa" if lora else "2 m",
                      via=next((d for d in digis if not d.startswith("WIDE")), ""))
        return ev
    pos = decode_position(dest, info)
    if not pos:
        ev["skip"] = "nopos"
        return ev
    lat, lon, table, code = pos
    ev.update(lat=lat, lon=lon, table=table, code=code)
    if code in "#&" or (table == "/" and code == "r"):
        if lora_fw:
            lora_infra.add(src)
        ev["skip"] = "infra"
        ev["band"] = "LoRa" if lora_fw else "2 m"
        ev["kind"] = "digi" if code == "#" else "iGate"
        return ev
    if code == "_" or decode_wx(info):
        ev["skip"] = "wx"
        return ev
    if not rf:
        ev["skip"] = "internet"
        return ev
    ev["igate"] = igate
    ev["via"] = next((d for d in digis if not d.startswith("WIDE")), "")
    lora = lora_fw or igate in lora_infra or any(d in lora_infra for d in digis)
    ev["band"] = "LoRa" if lora else "2 m"
    return ev


def nws_place(lat, lon, cache, opener=urllib.request.urlopen):
    """Nearest town from the NWS points API ("Freehold, NJ"), cached by ~5 km."""
    key = (round(lat * 20) / 20, round(lon * 20) / 20)
    if key in cache:
        return cache[key]
    place = ""
    try:
        req = urllib.request.Request(
            f"https://api.weather.gov/points/{key[0]:.4f},{key[1]:.4f}",
            headers={"User-Agent": USER_AGENT, "Accept": "application/geo+json"})
        with opener(req, timeout=10) as r:
            rel = json.loads(r.read().decode())["properties"]["relativeLocation"]["properties"]
        place = f"{rel['city']}, {rel['state']}"
    except Exception:
        place = ""
    cache[key] = place
    return place


def onair_text(ev, when, place="", new=False):
    icon = "💬" if ev.get("msg") else ("📡" if ev["band"] == "LoRa" else "📻")
    parts = [f"{icon} **{ev['band']}**", ("🆕 " if new else "") + f"**{ev['src']}**"]
    if place:
        parts.append(f"near {place}")
    elif ev.get("msg"):
        parts.append(f"heard by {ev['igate']}")
    if ev.get("via"):
        parts.append(f"via {ev['via']}")
    parts.append(time.strftime("%-I:%M %p", time.localtime(when)))
    parts.append(f"<https://aprs.fi/info/a/{ev['src']}>")
    return " · ".join(parts)


INFRA_MAX_AGE = 48 * 3600   # an iGate/digi stays on the map layer this long after its last beacon


class OnAir:
    """Daily 'first heard' bookkeeping, saved to a small JSON file."""

    def __init__(self, path="", seed_lora=(), today=None):
        self.path = path
        self.today = today or time.strftime("%Y-%m-%d")
        self.seen, self.lora = set(), set(seed_lora)
        self.counts = {}
        # all-time list of stations ever posted: call -> first date; "since" = when it started
        self.known, self.since = {}, self.today
        self.pos = {}   # last position per station (memory only), to place message senders
        self.map = {}   # today's posted stations for the dashboard's on-air map
        self.posted_before_map = set()   # seen today, from a state file older than the map
        self.infra = {}  # iGates/digis for the map's optional layer; kept across days, aged out
        if path and os.path.exists(path):
            try:
                with open(path) as fh:
                    d = json.load(fh)
                if d.get("date") == self.today:
                    self.seen = set(d.get("seen", []))
                    self.map = dict(d.get("map", {}))
                    if "map" not in d:
                        self.posted_before_map = set(self.seen)
                self.lora |= set(d.get("lora", []))
                self.infra = dict(d.get("infra", {}))
                self.known = dict(d.get("known", {}))
                self.since = d.get("since", self.since)
                for c in self.seen:
                    self.known.setdefault(c, self.today)
            except (OSError, ValueError):
                pass

    def roll(self, today):
        if today != self.today:
            self.today, self.seen, self.counts, self.map = today, set(), {}, {}
            self.posted_before_map = set()

    def count(self, key):
        self.counts[key] = self.counts.get(key, 0) + 1

    def first(self, call):
        if call in self.seen:
            return False
        self.seen.add(call)
        return True

    def is_new(self, call, warmup_days):
        """True if never posted before, once the list is warmup_days old; records it."""
        new = call not in self.known
        if new:
            self.known[call] = self.today
        try:
            age = (time.mktime(time.strptime(self.today, "%Y-%m-%d"))
                   - time.mktime(time.strptime(self.since, "%Y-%m-%d"))) / 86400
        except ValueError:
            age = 0
        return new and age >= warmup_days

    def infra_list(self, now=None, max_age=INFRA_MAX_AGE):
        """iGates/digis heard within max_age seconds (drops older ones)."""
        now = time.time() if now is None else now
        for c in [c for c, e in self.infra.items() if now - e["last"] > max_age]:
            del self.infra[c]
        return sorted(self.infra.values(), key=lambda e: e["call"])

    def write_map(self, path):
        """Today's stations as JSON for the dashboard (world-readable, atomic)."""
        if not path:
            return
        try:
            tmp = path + ".tmp"
            with open(tmp, "w") as fh:
                json.dump({"date": self.today, "updated": int(time.time()),
                           "stations": sorted(self.map.values(), key=lambda e: e["first"]),
                           "infra": self.infra_list()}, fh)
            os.chmod(tmp, 0o644)
            os.replace(tmp, path)
        except OSError:
            pass

    def save(self):
        if not self.path:
            return
        try:
            tmp = self.path + ".tmp"
            with open(tmp, "w") as fh:
                json.dump({"date": self.today, "seen": sorted(self.seen),
                           "lora": sorted(self.lora), "since": self.since, "map": self.map,
                           "infra": self.infra,
                           "known": dict(sorted(self.known.items()))}, fh)
            os.replace(tmp, self.path)
        except OSError:
            pass


def onair_step(line, cfg, st, out, now=None, place=None):
    """Handle one APRS-IS line; append Discord text to out for a new station."""
    now = time.time() if now is None else now
    st.roll(time.strftime("%Y-%m-%d", time.localtime(now)))
    ev = onair_classify(line, st.lora)
    if not ev:
        return
    if "lat" in ev:
        st.pos[ev["src"]] = (ev["lat"], ev["lon"])
    local = False
    if ev.get("msg"):
        if ev["src"] in st.pos:
            ev["lat"], ev["lon"] = st.pos[ev["src"]]
        elif ev["igate"] in cfg.get("onair_local_igates", ()):
            local = True          # heard over RF by Charlie's own iGate: local by definition
        else:
            ev["skip"] = "msg_nopos"
    if ev["skip"] == "infra" and "lat" in ev and \
            km_between(cfg["onair_lat"], cfg["onair_lon"], ev["lat"], ev["lon"]) <= cfg["onair_km"]:
        st.infra[ev["src"]] = {"call": ev["src"], "band": ev["band"], "kind": ev["kind"],
                               "lat": round(ev["lat"], 4), "lon": round(ev["lon"], 4),
                               "last": int(now)}
    if ev["skip"]:
        st.count("skip_" + ev["skip"])
        return
    if not local and km_between(cfg["onair_lat"], cfg["onair_lon"], ev["lat"], ev["lon"]) > cfg["onair_km"]:
        st.count("skip_far")
        return
    def map_entry(where, new):
        return {"call": ev["src"], "band": ev["band"], "place": where, "via": ev.get("via", ""),
                "msg": bool(ev.get("msg")), "heard_by": ev.get("igate", "") if local else "",
                "lat": None if local else round(ev["lat"], 4),
                "lon": None if local else round(ev["lon"], 4),
                "first": int(now), "last": int(now), "new": new}

    def in_states(where):
        states = cfg.get("onair_2m_states")
        # 2 m is busy: only stations in these states (from the town lookup; unknown = skip)
        return local or ev["band"] != "2 m" or not states or \
            where.rsplit(", ", 1)[-1].upper() in states

    if not st.first(ev["src"]):
        m = st.map.get(ev["src"])          # already posted today: keep the map pin current
        if m is not None:
            m["last"] = int(now)
            if not local:
                m["lat"], m["lon"] = round(ev["lat"], 4), round(ev["lon"], 4)
            if ev.get("msg"):
                m["msg"] = True
        elif ev["src"] in st.posted_before_map:
            # posted earlier today by a version without the map: add the pin, no new post
            where = "" if local else (place or (lambda la, lo: ""))(ev["lat"], ev["lon"])
            if in_states(where):
                st.map[ev["src"]] = map_entry(where, False)
        return
    where = "" if local else (place or (lambda la, lo: ""))(ev["lat"], ev["lon"])
    if not in_states(where):
        st.count("skip_2m_state")
        return
    st.count(ev["band"])
    new = st.is_new(ev["src"], cfg.get("onair_new_after_days", 7))
    if new:
        st.count("new")
    out.append(onair_text(ev, now, where, new))
    st.map[ev["src"]] = map_entry(where, new)


def group_msg(line, groups):
    """APRS-IS line -> (sender, group, text) for a message addressed to one of our
    group names (Yaesu/Kenwood-style group / Graywolf tactical / APRS Connect group),
    else None. Unwraps third-party ('}') packets; drops acks and empty text."""
    if not groups or ":" not in line:
        return None
    head, _, body = line.partition(":")
    src = head.split(">", 1)[0].upper()
    if body.startswith("}"):
        head, _, body = body[1:].partition(":")
        src = head.split(">", 1)[0].upper()
    if len(body) < 11 or body[0] != ":" or body[10] != ":":
        return None
    group = body[1:10].strip().upper()
    if group not in groups:
        return None
    text = body[11:]
    if "{" in text:
        text = text.rsplit("{", 1)[0]
    text = text.strip()
    if not text or re.match(r"^(ack|rej)[A-Za-z0-9}]*$", text, re.I):
        return None
    return src, group, text


def group_post(sender, group, text):
    # neutral on purpose: a multi-state channel, not labelled from one station's point of view
    return f"👥 **{group}** · {sender}: **{text[:200].replace('*', chr(92) + '*')}**"


def run_onair(cfg, dry_run=False, log=print):
    if cfg["onair_lat"] is None or cfg["onair_lon"] is None:
        log("set ONAIR_LAT and ONAIR_LON (the circle's centre) in relay.env")
        return 2
    flt = f"r/{cfg['onair_lat']:.2f}/{cfg['onair_lon']:.2f}/{cfg['onair_km']:.0f}"
    groups = cfg.get("groups") or set()
    if groups and cfg.get("group_webhook"):
        flt += " g/" + "/".join(sorted(groups))   # every message to our group names, worldwide
    else:
        groups = set()
    group_seen = {}
    st = OnAir(cfg["onair_state"], cfg["onair_lora"])
    limiter, queue, cache = Limiter(cfg["onair_rate"]), [], {}
    place = lambda la, lo: nws_place(la, lo, cache)
    last_save = last_summary = last_map = time.time()
    st.write_map(cfg["onair_map_file"])
    delay = 5
    while True:
        conn = AprsIs(cfg["host"], cfg["port"], cfg["onair_call"], flt, log)
        try:
            conn.connect()
            delay = 5
            while True:
                for line in conn.read():
                    if line.startswith("#"):
                        continue
                    gm = group_msg(line, groups)
                    if gm:
                        k, now = (gm[0], gm[2].lower()), time.time()
                        if now - group_seen.get(k, 0) > 1800:   # same sender+text: once per 30 min
                            group_seen[k] = now
                            post_discord(cfg["group_webhook"], group_post(*gm), dry_run,
                                         username="NJ APRS group chat", log=log)
                        if len(group_seen) > 2000:
                            group_seen.clear()
                    onair_step(line, cfg, st, queue, place=place)
                while queue and limiter.ok():
                    post_discord(cfg["onair_webhook"], queue.pop(0), dry_run,
                                 username="NJ APRS on the air", log=log)
                if len(queue) > 300:
                    log(f"on-air: queue full, dropped {len(queue) - 300} posts")
                    del queue[:-300]
                t = time.time()
                if t - last_map > 15:
                    st.write_map(cfg["onair_map_file"])
                    last_map = t
                if t - last_save > 60:
                    st.save()
                    last_save = t
                if t - last_summary > 3600:
                    log(f"on-air counts {st.today}: {json.dumps(st.counts, sort_keys=True)}"
                        f", queued {len(queue)}")
                    last_summary = t
        except KeyboardInterrupt:
            st.save()
            conn.close()
            return 0
        except Exception as e:
            log(f"connection lost ({type(e).__name__}: {e}); retry in {delay}s")
            conn.close()
            time.sleep(delay)
            delay = min(delay * 2, 300)


# ------------------------------------------------------------------ watchdog

def systemctl(*args):
    try:
        r = subprocess.run(["systemctl", *args], capture_output=True,
                           text=True, timeout=15)
        return r.stdout.strip()
    except Exception:
        return ""


def http_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read())


def check_all(cfg, run=systemctl, get=http_json, now=None):
    """-> list of (key, ok, problem text). Pure enough to test."""
    now = time.time() if now is None else now
    out = []
    for unit in cfg["wd_units"]:
        if run("is-enabled", unit) != "enabled":
            continue                      # not installed on this Pi: skip
        state = run("is-active", unit)
        out.append((f"unit:{unit}", state == "active",
                    f"{unit} is {state or 'unknown'}, not active"))

    if run("is-enabled", "aprs-discord-forecast.timer") == "enabled":
        props = dict(l.split("=", 1) for l in run(
            "show", "aprs-discord-forecast.service", "-p", "ActiveState",
            "-p", "Result", "-p", "ExecMainStartTimestamp",
            "--timestamp=unix").splitlines() if "=" in l)
        failed = props.get("ActiveState") == "failed"
        out.append(("forecast-run", not failed,
                    "the last daily forecast run failed (WXBOT silent or "
                    "Discord refused the post); see journalctl -u "
                    "aprs-discord-forecast.service"))
        stamp = props.get("ExecMainStartTimestamp", "").lstrip("@")
        if stamp.isdigit():
            age_h = (now - int(stamp)) / 3600
            out.append(("forecast-stale", age_h <= cfg["forecast_max_age_h"],
                        f"no forecast run for {age_h:.0f} hours "
                        "(timer not firing, or the Pi was off at the time)"))

    base = cfg["dashboard"]
    try:
        get(f"{base}/api/summary")
        up = True
    except Exception:
        up = False
    out.append(("dashboard", up, f"the dashboard at {base} is not answering"))
    if up:
        try:
            rows = get(f"{base}/api/packets?limit=1")
        except Exception:
            rows = []
        if rows:
            age_h = (now - rows[0]["ts"]) / 3600
            out.append(("igate-silent", age_h <= cfg["silent_hours"],
                        f"{cfg['rf_call']} has produced nothing for "
                        f"{age_h:.1f} hours (iGate, syslog or power?)"))
    return out


def watchdog_step(cfg, results, state, post):
    """Alert once per problem, say so when it clears. Returns new state.

    The 'already told you' flag is set only after Discord accepted the post,
    so a failed post is retried on the next run.
    """
    new = dict(state)
    tag = f"{cfg['node']}"
    for key, ok, text in results:
        if ok and state.get(key):
            if post(f"✅ {tag}: recovered, {key} is fine again."):
                new.pop(key, None)
        elif not ok and not state.get(key):
            if post(f"🚨 {tag}: {text}"):
                new[key] = True
    return new


def run_watchdog(cfg, dry_run=False, log=print, test_alert=False):
    hook = cfg["alert_webhook"]
    post = lambda t: post_discord(hook, t, dry_run, "Relay watchdog", log)
    if test_alert:
        return 0 if post(f"🧪 TEST from the relay watchdog on {cfg['node']}: "
                         "rehearsal only, everything is fine.") else 1
    results = check_all(cfg)
    for key, ok, text in results:
        log(f"{'ok ' if ok else 'BAD'} {key}" + ("" if ok else f": {text}"))
    if not hook and not dry_run:
        log("ALERT_WEBHOOK_URL is not set: problems are only in this log")
        return 0 if all(ok for _, ok, _ in results) else 1
    path = cfg["wd_state"]
    try:
        with open(path) as fh:
            state = json.load(fh)
    except Exception:
        state = {}
    new = watchdog_step(cfg, results, state, post)
    if not dry_run and new != state:
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w") as fh:
                json.dump(new, fh)
        except OSError as e:
            log(f"could not save state: {e}")
    return 0


# --------------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("mode", choices=("forecast", "listen", "rf", "watchdog", "onair"))
    ap.add_argument("--dry-run", action="store_true",
                    help="print what would be posted; post nothing")
    ap.add_argument("--test-alert", action="store_true",
                    help="watchdog only: post one TEST message to the alert channel")
    ap.add_argument("--env-file", help="read KEY=VALUE lines from this file")
    a = ap.parse_args(argv)
    if a.env_file:
        load_env_file(a.env_file)
    cfg = config()
    hook = {"rf": cfg["rf_webhook"], "watchdog": "x",
            "onair": cfg["onair_webhook"]}.get(a.mode, cfg["webhook"])
    if a.test_alert and not cfg["alert_webhook"] and not a.dry_run:
        print("ALERT_WEBHOOK_URL is not set", file=sys.stderr)
        return 2
    if not a.dry_run and not hook:
        print("DISCORD_WEBHOOK_URL is not set (use --dry-run to test without it)",
              file=sys.stderr)
        return 2
    log = lambda s: print(s, file=sys.stderr, flush=True)
    if a.mode == "watchdog":
        return run_watchdog(cfg, a.dry_run, log, a.test_alert)
    run = {"forecast": run_forecast, "listen": run_listen, "rf": run_rf,
           "onair": run_onair}[a.mode]
    return run(cfg, a.dry_run, log)


if __name__ == "__main__":
    sys.exit(main())
