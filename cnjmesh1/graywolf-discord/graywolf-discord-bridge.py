#!/usr/bin/env python3
import asyncio, logging, os, re, signal, sqlite3, sys, time
from datetime import datetime, timezone
import aiohttp

DISCORD_WEBHOOK_RF       = os.environ.get("DISCORD_WEBHOOK_RF", "")
DISCORD_WEBHOOK_INTERNET = os.environ.get("DISCORD_WEBHOOK_INTERNET", "")
DISCORD_WEBHOOK_RF_MESHCORE       = os.environ.get("DISCORD_WEBHOOK_RF_MESHCORE", "")
DISCORD_WEBHOOK_INTERNET_MESHCORE = os.environ.get("DISCORD_WEBHOOK_INTERNET_MESHCORE", "")
# Optional third Discord (APRS New Jersey): a copy of every RF and Internet post. Unset = nothing extra is posted.
DISCORD_WEBHOOK_RF_NJAPRS       = os.environ.get("DISCORD_WEBHOOK_RF_NJAPRS", "")
DISCORD_WEBHOOK_INTERNET_NJAPRS = os.environ.get("DISCORD_WEBHOOK_INTERNET_NJAPRS", "")
# Tactical group chats (e.g. NJAPRS): messages addressed to these names go to their
# own channel (APRS New Jersey server) instead of the rf/internet feeds.
DISCORD_WEBHOOK_GROUP = os.environ.get("DISCORD_WEBHOOK_GROUP", "")
GROUP_NAMES = {g.upper() for g in os.environ.get("GROUP_NAMES", "").split()}
GRAYWOLF_DB          = "/var/lib/graywolf/graywolf.db"
# Relay-channel posts go out as Discord "silent" messages (flag 1<<12, SUPPRESS_NOTIFICATIONS):
# no push or desktop alert for anyone, whatever their notification settings (Dec 10).
# DISCORD_SILENT=0 in .env turns it off. The tactical group channel is not silent.
SUPPRESS_NOTIFICATIONS = 1 << 12
SILENT_POSTS = os.environ.get("DISCORD_SILENT", "1") != "0"
MAX_POSTS_PER_MINUTE = 20
DEDUP_WINDOW         = 120
# Same text from the same station again within this window is a retry (its
# addressee never acked), not a new message (Dec 6: KE2CNN-7 "Call me back" x3)
DEDUP_WINDOW_MSG     = 1800
# Paused stations: one callsign per line (# comments ok). Re-read when the file
# changes, so pausing/unpausing needs no restart. Hides them from Discord only.
PAUSED_FILE          = os.environ.get("PAUSED_FILE", "/opt/graywolf-discord/paused.txt")
DB_POLL_INTERVAL     = 10
BLOCKLIST = {
    "ANSRVR", "9W2KEY-12", "CT7AQH-5", "OTA",
    # APRS bots/gateways: queries to them and their replies are private
    # exchanges, not conversation (Dec 6: MPAD, UTC flooding #aprs-rf-nj)
    "MPAD", "UTC", "WXBOT", "QRX", "CQSRVR", "WLNK-1", "EMAIL-2", "SMSGTE",
}
HOTG_RE = re.compile(r"^(N:|CQ\s+|U\s+)?HOTG\b")
# APRS auto-answer messages must begin "AA:" (APRS spec addendum 1.1; Kenwood radios add it
# themselves). Drop them all, whatever follows, tolerating stray leading bytes (Dec 10).
AA_RE = re.compile(r"^[^A-Za-z0-9]*AA:")
TELEMETRY_SETUP = ("PARM.", "UNIT.", "UNITS.", "EQNS.", "BITS.")

_paused = {"mtime": None, "calls": set()}

def paused_calls(path=None):
    path = path or PAUSED_FILE
    try:
        mt = os.path.getmtime(path)
    except OSError:
        _paused.update(mtime=None, calls=set()); return _paused["calls"]
    if mt != _paused["mtime"]:
        calls = set()
        try:
            with open(path) as fh:
                for ln in fh:
                    ln = ln.split("#", 1)[0].strip().upper()
                    if ln: calls.add(ln)
        except OSError:
            pass
        _paused.update(mtime=mt, calls=calls)
    return _paused["calls"]

def is_paused(*calls):
    p = paused_calls()
    return any((c or "").upper() in p for c in calls)

def group_text(group, sender, message, rf, via=""):
    message = re.sub(r'\{[A-Za-z0-9]{1,5}\}?"*$', '', (message or "")).rstrip('"').strip()
    if len(message) < 2 or (message.lower().startswith(("ack", "rej")) and len(message) < 12): return None
    # neutral on purpose: a multi-state channel shouldn't be labelled from one station's point of view
    return {"content": f"\U0001f465 **{group}** \u00b7 **{sender}**: {message[:200]}"}

def is_service(call):
    """True for APRS bots/services: a real callsign always has a digit before
    the SSID (K2GIA-1); MPAD, UTC, WXNOW, WLNK-1, EMAIL-2, NWS_STMNT do not."""
    base = (call or "").upper().split("-")[0]
    return bool(base) and not any(c.isdigit() for c in base)

def is_noise(dest, text, source=""):
    """Bot traffic (either side), raw NWS statements, telemetry set-up messages."""
    if is_service(source) or (is_service(dest) and (dest or "").upper() not in GROUP_NAMES):
        return True
    dest = (dest or "").upper()
    # a station messaging itself is telemetry set-up (even typo'd, e.g. "MQNS.")
    if source and dest and source.upper() == dest:
        return True
    text = (text or "").strip().strip('"')
    # malformed / automatic acks some radios send as text, e.g. "AA:ack", "AA: auto-ack"
    if re.match(r'^[A-Za-z0-9]{1,5}:\s*(auto-?)?(ack|rej)\b', text, re.I):
        return True
    inner = INNER_RE.search(text)
    body = (inner.group(1) if inner else text).strip().upper()
    if AA_RE.match(body) or AA_RE.match(text.upper()):
        return True
    # #APRSThursday group chatter (ANSRVR group HOTG, relayed as "N:HOTG ...") floods the channel every Thursday
    if HOTG_RE.match(body) or HOTG_RE.match(text.upper()):
        return True
    return dest.startswith("NWS") or body.startswith(TELEMETRY_SETUP)

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s", datefmt="%Y-%m-%dT%H:%M:%S")
log = logging.getLogger("gw-discord")

LOG_RE = re.compile(r'msg="aprs packet".*?type=(\S+).*?source=(\S+).*?dest=(\S+).*?path="\[([^\]]*)\]"(?:.*?lat=([\d.\-]+))?(?:.*?lon=([\d.\-]+))?(?:.*?comment=(.*))?')
TEXT_RE  = re.compile(r'text="([^"]*)"')
TO_RE    = re.compile(r'\bto=(\S+)')
INNER_RE = re.compile(r'::[^\s:]+\s*:(.+?)(?:\{[A-Z0-9]+\})?$')

def is_aprs_message(comment):
    return bool(re.search(r"::[A-Z0-9\-]+\s*:", comment)) if comment else False

def msg_key(sender, text, to=""):
    """One dedupe key per message, whichever path it came by (packet log or message DB,
    direct or via another digi): sender + text without the {msgid}. The addressee is
    deliberately NOT part of it (a sender repeating one text to many callsigns is spam),
    with one exception, a "73": it keys on the addressee too, so a "73" to two different
    stations both post while a retry to the same station still collapses (Dec 10)."""
    t = re.sub(r'\{[A-Za-z0-9]{1,5}\}?"*$', '', (text or "").strip().strip('"')).strip().lower()
    if re.match(r"^73s?\b", t) and len(t) <= 20:
        return f"MSG:{(sender or '').upper()}>{(to or '').strip().upper()}:{t}"
    return f"MSG:{(sender or '').upper()}:{t}"

def extract_inner(comment):
    if not comment: return None, None
    comment = comment.strip().strip('"')
    sender_match = re.match(r'^([A-Z0-9\-]+)>', comment)
    sender = sender_match.group(1) if sender_match else None
    msg_match = INNER_RE.search(comment)
    message = msg_match.group(1).strip() if msg_match else comment
    if message and re.match(r'^(ack|rej)[A-Za-z0-9]*', message.strip(), re.IGNORECASE):
        return sender, None
    return sender, message

def classify_path(path_str):
    if not path_str: return "rf"
    return "internet" if "TCPIP" in path_str.upper() else "rf"

def is_direct_rf(path_str): return "*" not in path_str

def format_path_human(path_str):
    if not path_str: return "APRS-IS"
    parts = [p.strip().rstrip('*') for p in path_str.split(',') if p.strip()]
    filtered = [p for p in parts if p not in ('TCPIP','RFONLY','NOGATE','qAC','qAR','qAO','qAS','WIDE1-1','WIDE2-1','WIDE2')]
    return " -> ".join(filtered) if filtered else "APRS-IS"

def looks_gated(raw="", via=""):
    """True when a packet heard on RF is really an internet message an iGate put on the
    air (Dec 12: Puerto Rico chat appeared in the RF channel). Third-party packets carry
    ':}' then the original header, whose path has TCPIP."""
    raw = raw or ""; via = via or ""
    return ":}" in raw or "TCPIP" in raw.upper() or "TCPIP" in via.upper()

def compact_post(icon, frm, to, msg, via, gated=False):
    """One line + a small grey line (Dec 9, Charlie): all four labels kept, local time
    in the footer because Discord only stamps the first post of a run. gated=True adds
    "gated from internet" (Dec 12) so it does not read as a station heard directly."""
    t = datetime.now().strftime("%-I:%M %p")   # Pi local time (America/New_York)
    m = (msg or '').strip()[:200].replace("*", "\\*")
    tag = " \u00b7 gated from internet" if gated else ""
    return (f"{icon} From: {frm} \u00b7 To: {to} \u00b7 Msg: **{m}**\n"
            f"-# Via: {via}{tag} \u00b7 {t}")

def format_message(fields, channel_type):
    icon  = "\U0001f4fb" if channel_type == "rf" else "\U0001f310"   # 📻 2 m RF (matches #whos-on-the-air-nj)
    path  = fields.get("path", "") or ""
    ptype = fields.get("type", "")
    comment = fields.get("comment") or ""
    ts = datetime.now(timezone.utc).strftime("%B %-d, %Y %-I:%M %p UTC")
    label = ("2 m RF Direct" if is_direct_rf(path) else "2 m RF Message") if channel_type == "rf" else "Internet Message"
    if ptype == "third-party":
        pass  # K2GIA> packets handled by extract_inner below
        if not is_aprs_message(comment): return None
        inner_sender, message = extract_inner(comment)
        if not message: return None
        if re.match(r'^(ack|rej)[A-Za-z0-9]*', message.strip(), re.IGNORECASE): return None
        display_from = inner_sender if inner_sender else fields.get("source","Unknown")
    elif ptype == "message":
        display_from = fields.get("source","Unknown")
        message = comment.strip() if comment else None
        if message and re.match(r'^(ack|rej)[A-Za-z0-9]*', message, re.IGNORECASE): return None
    else:
        display_from = fields.get("source","Unknown")
        message = comment.strip() if comment else None
    if not message: return None
    message = re.sub(r'\{[A-Za-z0-9]{1,5}\}?"*$', '', message).rstrip('"').strip()
    if not message or len(message.strip()) < 3: return None
    if any(ord(c) < 32 for c in message.strip()): return None
    printable = sum(1 for c in message.strip() if c.isprintable())
    if printable / len(message.strip()) < 0.7: return None
    addressee_match = re.search(r'::([A-Z0-9\-]+)\s*:', comment)
    addressee = addressee_match.group(1).strip() if addressee_match else fields.get("dest","")
    via = format_path_human(path)
    if channel_type == "rf" and is_direct_rf(path): via = "Direct"
    return {"content": compact_post(icon, display_from, addressee, message, via,
                                    gated=(ptype == "third-party" and channel_type == "rf"))}

def format_db_message(row):
    from_call = row[4]; to_call = row[5]; message = row[6] or ""; source = row[14] or ""; path = row[16] or ""
    if not message.strip() or len(message.strip()) < 2: return None, None
    ts = datetime.now(timezone.utc).strftime("%B %-d, %Y %-I:%M %p UTC")
    if source == "is":
        icon = "\U0001f310"; label = "Internet Message"; channel_type = "internet"
    else:
        icon = "\U0001f4fb"; label = "2 m RF Message"; channel_type = "rf"
    via = format_path_human(path) if path else ("APRS-IS" if source == "is" else "RF")
    try: raw = row["raw_tnc2"] or ""
    except (IndexError, KeyError): raw = ""
    try: via_col = row["via"] or ""
    except (IndexError, KeyError): via_col = ""
    gated = channel_type == "rf" and looks_gated(raw, via_col)
    return {"content": compact_post(icon, from_call, to_call, message, via, gated=gated)}, channel_type

class WebhookPoster:
    def __init__(self, url, name, silent=False): self.url=url; self.name=name; self.silent=silent and SILENT_POSTS; self._post_times=[]
    def _prune(self): cutoff=time.monotonic()-60; self._post_times=[t for t in self._post_times if t>cutoff]
    def _rate_limited(self): self._prune(); return len(self._post_times)>=MAX_POSTS_PER_MINUTE
    async def post(self, session, payload):
        if self._rate_limited(): log.warning("[%s] rate limit", self.name); return False
        try:
            async with session.post(self.url, json=({**payload, "flags": SUPPRESS_NOTIFICATIONS} if self.silent else payload), timeout=aiohttp.ClientTimeout(total=10)) as resp:
                if resp.status in (200,204): self._post_times.append(time.monotonic()); return True
                elif resp.status==429: await asyncio.sleep((await resp.json()).get("retry_after",5)); return False
                else: log.error("[%s] HTTP %d", self.name, resp.status); return False
        except Exception as exc: log.error("[%s] error: %s", self.name, exc); return False

class DedupeCache:
    def __init__(self): self._cache={}
    def is_duplicate(self, key, window=DEDUP_WINDOW):
        now=time.monotonic(); last=self._cache.get(key)
        if last and (now-last)<window: return True
        self._cache[key]=now
        if len(self._cache)>2000:
            cutoff=now-max(DEDUP_WINDOW, DEDUP_WINDOW_MSG); self._cache={k:v for k,v in self._cache.items() if v>cutoff}
        return False

async def tail_journal(queue):
    proc = await asyncio.create_subprocess_exec("journalctl","-u","graywolf","-f","-n","0","--no-pager",stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.DEVNULL)
    log.info("Tailing graywolf journal...")
    while True:
        line = await proc.stdout.readline()
        if not line: await asyncio.sleep(1); continue
        decoded = line.decode("utf-8", errors="replace").strip()
        if 'msg="aprs packet"' in decoded or 'msg="message sent on rf"' in decoded:
            await queue.put(decoded)

PENDING_OUT_MAX_AGE = 3600  # an outgoing message that never gets a sent_at is dropped after an hour

def select_ready(conn, last_id, pending):
    """Pick the DB rows to post to Discord.

    Incoming rows are posted as soon as they appear. Outgoing rows are posted only once Graywolf has
    actually transmitted them (sent_at is filled in), not while they wait in the queue: on Nov 8 2026
    a test message was queued at 18:16:29 but first sent at 18:18:04, and Discord showed it at 18:16.
    Returns (rows_to_post, new_last_id, new_pending); pending maps id -> time first seen.
    conn.row_factory must be sqlite3.Row (rows are read by column name and by index)."""
    now = time.time()
    ready = []
    new_pending = dict(pending)
    rows = conn.execute("SELECT * FROM messages WHERE direction IN ('in','out') AND is_ack=0 AND is_rej=0 AND id>? ORDER BY id ASC", (last_id,)).fetchall()
    for row in rows:
        last_id = row["id"]
        if row["direction"] == "out" and not row["sent_at"]:
            new_pending[row["id"]] = now
        else:
            ready.append(row)
    if new_pending:
        marks = ",".join("?" * len(new_pending))
        for row in conn.execute(f"SELECT * FROM messages WHERE id IN ({marks}) ORDER BY id ASC", list(new_pending)).fetchall():
            if row["sent_at"]:
                ready.append(row); new_pending.pop(row["id"], None)
        for mid, seen in list(new_pending.items()):
            if now - seen > PENDING_OUT_MAX_AGE: new_pending.pop(mid, None)
    ready.sort(key=lambda r: r["id"])
    return ready, last_id, new_pending

async def poll_db(db_queue):
    last_id = 0
    pending = {}
    try:
        conn = sqlite3.connect(f"file:{GRAYWOLF_DB}?mode=ro", uri=True)
        row = conn.execute("SELECT MAX(id) FROM messages WHERE direction IN ('in','out') AND is_ack=0 AND is_rej=0").fetchone()
        if row and row[0]: last_id = row[0]
        conn.close()
        log.info("DB poller starting after id=%d", last_id)
    except Exception as e: log.error("DB init error: %s", e)
    while True:
        await asyncio.sleep(DB_POLL_INTERVAL)
        try:
            conn = sqlite3.connect(f"file:{GRAYWOLF_DB}?mode=ro", uri=True)
            conn.text_factory = lambda b: b.decode("utf-8", errors="replace")
            conn.row_factory = sqlite3.Row
            rows, last_id, pending = select_ready(conn, last_id, pending)
            conn.close()
            for row in rows: await db_queue.put(row)
        except Exception as e: log.error("DB poll error: %s", e)

async def run_bridge():
    if not DISCORD_WEBHOOK_RF or not DISCORD_WEBHOOK_INTERNET: log.error("Webhooks not set"); sys.exit(1)
    poster_rf=WebhookPoster(DISCORD_WEBHOOK_RF,"aprs-rf-nj",silent=True); poster_is=WebhookPoster(DISCORD_WEBHOOK_INTERNET,"aprs-internet-nj",silent=True)
    # Extra copies of each post, one WebhookPoster per webhook that is set (each has its own rate limit).
    mirrors_rf=[WebhookPoster(u,n,silent=True) for u,n in ((DISCORD_WEBHOOK_RF_MESHCORE,"aprs-rf-nj-mc"),(DISCORD_WEBHOOK_RF_NJAPRS,"aprs-rf-njaprs")) if u]
    poster_group=WebhookPoster(DISCORD_WEBHOOK_GROUP,"aprs-group") if DISCORD_WEBHOOK_GROUP and GROUP_NAMES else None
    mirrors_is=[WebhookPoster(u,n,silent=True) for u,n in ((DISCORD_WEBHOOK_INTERNET_MESHCORE,"aprs-internet-nj-mc"),(DISCORD_WEBHOOK_INTERNET_NJAPRS,"aprs-internet-njaprs")) if u]
    dedupe=DedupeCache(); queue=asyncio.Queue(); db_queue=asyncio.Queue()
    log.info("CNJ Mesh APRS -> Discord bridge starting")
    asyncio.create_task(tail_journal(queue)); asyncio.create_task(poll_db(db_queue))
    async with aiohttp.ClientSession() as http_session:
        async def process_journal():
            while True:
                line = await queue.get()
                if 'msg="message sent on rf"' in line: continue
                m=LOG_RE.search(line)
                if not m: continue
                fields={"type":m.group(1),"source":m.group(2),"dest":m.group(3),"path":m.group(4),"lat":m.group(5),"lon":m.group(6),"comment":m.group(7)}
                if fields["type"]=="message":
                    tm=TEXT_RE.search(line); tom=TO_RE.search(line)
                    if tm and tm.group(1).strip(): fields["comment"]=tm.group(1).strip()
                    if tom: fields["dest"]=tom.group(1).strip()
                if fields["type"] not in ("message","third-party"): continue
                _a = ""
                if fields["source"] in BLOCKLIST: continue
                if fields["dest"] in BLOCKLIST: continue
                if is_paused(fields["source"], fields["dest"]): continue
                if is_noise(fields["dest"], fields.get("comment",""), fields["source"]): continue
                if fields["type"] == "third-party":
                    # internet message an iGate put on the air: the real sender and
                    # addressee are inside ("REPEAT>APRS,TCPIP,KB2EAR-1*::KE2IIG-5 :...")
                    _c = (fields.get("comment") or "").strip().strip('"')
                    _s = re.match(r'^([A-Za-z0-9\-]+)>', _c)
                    _a = re.search(r'::([A-Za-z0-9\-]+)\s*:', _c)
                    _s = _s.group(1).upper() if _s else ""; _a = _a.group(1).upper() if _a else ""
                    if _s in BLOCKLIST or _a in BLOCKLIST: continue
                    if is_paused(_s, _a): continue
                    if is_noise(_a, _c, _s): continue
                # tactical group chat: its own channel, one post per message whichever path it came by
                _to = (_a if fields["type"] == "third-party" else (fields.get("dest") or "")).upper()
                if poster_group and _to in GROUP_NAMES:
                    if fields["type"] == "third-party":
                        _gs, _gm = extract_inner(fields.get("comment",""))
                    else:
                        _gs, _gm = fields["source"], fields.get("comment","")
                    _gp = group_text(_to, _gs or fields["source"], _gm, classify_path(fields["path"]) == "rf", format_path_human(fields["path"]))
                    if _gp and not dedupe.is_duplicate(f"GRP:{_gs}:{(_gm or '').strip()}", DEDUP_WINDOW_MSG):
                        if await poster_group.post(http_session, _gp): log.info("GROUP %s -> Discord: %s", _to, _gs)
                    continue
                if fields["type"] == "third-party":
                    _inner_s, _inner_m = extract_inner(fields.get("comment",""))
                    dedup_key = msg_key(_inner_s or fields['source'], _inner_m or fields.get('comment',''), _a)
                else:
                    dedup_key = msg_key(fields['source'], fields.get('comment'), fields.get('dest'))
                if dedupe.is_duplicate(dedup_key, DEDUP_WINDOW_MSG): continue
                channel_type=classify_path(fields["path"])
                payload=format_message(fields,channel_type)
                if payload is None: continue
                if channel_type=="rf":
                    if await poster_rf.post(http_session,payload): log.info("RF -> Discord: %s",fields["source"])
                    for mirror in mirrors_rf: await mirror.post(http_session,payload)
                else:
                    if await poster_is.post(http_session,payload): log.info("IS -> Discord: %s",fields["source"])
                    for mirror in mirrors_is: await mirror.post(http_session,payload)

        async def process_db():
            while True:
                row = await db_queue.get()
                from_call=row[4]; to_call=row[5]; message=row[6] or ""
                dedup_key = msg_key(from_call, message, to_call)
                if dedupe.is_duplicate(dedup_key, DEDUP_WINDOW_MSG): continue
                if from_call in BLOCKLIST or to_call in BLOCKLIST: continue
                if is_paused(from_call, to_call): continue
                if is_noise(to_call, message, from_call): continue
                if poster_group and (to_call or "").upper() in GROUP_NAMES:
                    _gp = group_text(to_call.upper(), from_call, message, (row[14] or "") != "is", row[16] or "")
                    if _gp and not dedupe.is_duplicate(f"GRP:{from_call}:{message.strip()}", DEDUP_WINDOW_MSG):
                        if await poster_group.post(http_session, _gp): log.info("DB GROUP %s -> Discord: %s", to_call, from_call)
                    continue
                payload,channel_type=format_db_message(row)
                if payload is None: continue
                if channel_type=="rf":
                    if await poster_rf.post(http_session,payload): log.info("DB-RF -> Discord: %s",from_call)
                    for mirror in mirrors_rf: await mirror.post(http_session,payload)
                else:
                    if await poster_is.post(http_session,payload): log.info("DB-IS -> Discord: %s",from_call)
                    for mirror in mirrors_is: await mirror.post(http_session,payload)

        asyncio.create_task(process_journal())
        asyncio.create_task(process_db())
        while True:
            await asyncio.sleep(3600)

def main():
    loop=asyncio.new_event_loop()
    def _shutdown(): log.info("Shutdown signal received.");[t.cancel() for t in asyncio.all_tasks(loop)]
    for sig in (signal.SIGTERM,signal.SIGINT): loop.add_signal_handler(sig,_shutdown)
    try: loop.run_until_complete(run_bridge())
    except asyncio.CancelledError: pass
    finally: loop.close(); log.info("Bridge stopped.")

if __name__=="__main__": main()
