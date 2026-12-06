#!/usr/bin/env python3
"""CNJ Mesh status checker: feeds the "Currently unavailable" notice on cnjmesh.me.

Every CHECK_SECS it fetches each tool linked from the cnjmesh.me homepage,
from the outside (through Cloudflare, like a visitor), and serves the result
as /status.json on HTTP_PORT. The homepage script reads
https://status.cnjmesh.me/status.json (cnjmesh1's tunnel -> this port) and
marks buttons whose host has "up": false. If the file is missing or older
than 15 minutes the page shows every button normally (fail safe).

- Down = HTTP status >= 400 (Cloudflare's 1033/502/530 pages included),
  a timeout, or a connection error. A host is marked down only after
  FAIL_THRESHOLD failed checks in a row; one good check marks it up.
- If EVERY target fails at once, this Pi's own internet is probably out:
  nothing changes and "generated" is not refreshed, so the page goes stale
  and fails safe instead of showing everything as down.
- Optional Discord alerts (ALERT_WEBHOOK_URL): one when a host goes down,
  a reminder every REMIND_HOURS, one on recovery with the downtime. An alert
  counts as sent only when Discord accepts it.

Written Dec 6 2026 (todo 15). Runs on cnjmesh3 as status-checker.service.
"""
import json
import os
import sys
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

DEFAULT_TARGETS = " ".join([
    "https://meshview.cnjmesh.me/nodegraph",
    "https://sbnj.meshview.comfx.com/nodegraph",
    "https://malla.cnjmesh.me",
    "https://malla2.cnjmesh.me",
    "https://corescope.cnjmesh.me/",
    "https://meshcorehub.cnjmesh.me",
    "https://analyzer.letsmesh.net/packets",
    "https://map.meshomatic.net/",
    "https://aprs.cnjmesh.me",
])


def settings(env=os.environ):
    g = lambda k, d: (env.get(k, "") or "").strip() or d
    return {
        "targets": g("TARGETS", DEFAULT_TARGETS).split(),
        "check_secs": int(g("CHECK_SECS", "300")),
        "fail_threshold": int(g("FAIL_THRESHOLD", "2")),
        "timeout": float(g("TIMEOUT_SECS", "20")),
        "http_bind": g("HTTP_BIND", "0.0.0.0"),
        "http_port": int(g("HTTP_PORT", "8092")),
        "allow_origin": g("ALLOW_ORIGIN", "https://cnjmesh.me"),
        "state": g("STATE_FILE", "/var/lib/status-checker/state.json"),
        "webhook": g("ALERT_WEBHOOK_URL", ""),
        "remind_hours": float(g("REMIND_HOURS", "6")),
    }


def iso(t):
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def probe(url, timeout, opener=urllib.request.urlopen):
    """(ok, code_or_error)."""
    req = urllib.request.Request(url, headers={"User-Agent": "cnjmesh-status-checker/1"})
    try:
        with opener(req, timeout=timeout) as r:
            r.read(2048)
            return r.status < 400, r.status
    except urllib.error.HTTPError as e:
        return False, e.code
    except Exception as e:  # timeout, DNS, refused, TLS
        return False, type(e).__name__


class Checker:
    def __init__(self, cfg, probe_fn=None, post_fn=None, clock=time.time):
        self.cfg, self.clock = cfg, clock
        self.probe = probe_fn or (lambda u: probe(u, cfg["timeout"]))
        self.post = post_fn or self._post_discord
        self.hosts = {}          # host -> dict(up, fails, since, checked, code, alerted_down, last_alert)
        self.generated = None
        self.lock = threading.Lock()
        self._load()

    # --- persistence
    def _load(self):
        try:
            with open(self.cfg["state"]) as fh:
                d = json.load(fh)
            self.hosts = d.get("hosts", {})
        except (OSError, ValueError):
            pass

    def _save(self):
        p = self.cfg["state"]
        try:
            with open(p + ".tmp", "w") as fh:
                json.dump({"hosts": self.hosts}, fh)
            os.replace(p + ".tmp", p)
        except OSError:
            pass

    # --- alerts
    def _post_discord(self, text):
        url = self.cfg["webhook"]
        if not url:
            return True
        body = json.dumps({"content": text, "username": "CNJ status checker"}).encode()
        req = urllib.request.Request(url, data=body, headers={
            "Content-Type": "application/json", "User-Agent": "cnjmesh-status-checker/1"})
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                return 200 <= r.status < 300
        except Exception:
            return False

    def _alerts(self, host, h, now):
        if not h["up"] and not h.get("alerted_down"):
            if self.post(f"🔴 **{host}** is down (since {iso(h['since'])}, last result: {h['code']}). "
                         f"cnjmesh.me now shows it as unavailable."):
                h["alerted_down"], h["last_alert"] = True, now
        elif not h["up"] and now - h.get("last_alert", 0) > self.cfg["remind_hours"] * 3600:
            mins = int((now - h["since"]) / 60)
            if self.post(f"🔴 **{host}** still down ({mins // 60} h {mins % 60} min, last result: {h['code']})."):
                h["last_alert"] = now
        elif h["up"] and h.get("alerted_down"):
            mins = int((now - h.get("down_since", now)) / 60)
            if self.post(f"🟢 **{host}** is back up (was down about {mins // 60} h {mins % 60} min)."):
                h["alerted_down"] = False

    # --- one pass
    def run_once(self):
        now = self.clock()
        results = {}
        for url in self.cfg["targets"]:
            host = urlsplit(url).hostname
            ok, code = self.probe(url)
            prev = results.get(host)
            if prev is None or (ok and not prev[0]):   # several URLs on one host: up if any is
                results[host] = (ok, code)
        if results and not any(ok for ok, _ in results.values()):
            return False          # our own connection is out: change nothing, let the page go stale
        with self.lock:
            for host, (ok, code) in results.items():
                h = self.hosts.setdefault(host, {"up": True, "fails": 0, "since": now})
                h["checked"], h["code"] = now, code
                if ok:
                    if not h["up"]:
                        h["down_since"] = h["since"]
                        h["up"], h["since"] = True, now
                    h["fails"] = 0
                else:
                    h["fails"] = h.get("fails", 0) + 1
                    if h["up"] and h["fails"] >= self.cfg["fail_threshold"]:
                        h["up"], h["since"] = False, now
                self._alerts(host, h, now)
            for host in list(self.hosts):
                if host not in results:
                    del self.hosts[host]
            self.generated = now
            self._save()
        return True

    def status(self):
        with self.lock:
            if self.generated is None:
                return None
            return {"generated": iso(self.generated), "services": {
                h: {"up": v["up"], "since": iso(v["since"]),
                    "checked": iso(v.get("checked", v["since"])), "last": v.get("code")}
                for h, v in sorted(self.hosts.items())}}


def make_handler(checker, allow_origin):
    class H(BaseHTTPRequestHandler):
        server_version = "cnjmesh-status"

        def do_GET(self):
            if urlsplit(self.path).path not in ("/status.json", "/"):
                self.send_error(404)
                return
            st = checker.status()
            if st is None:
                self.send_error(503, "first check not finished")
                return
            body = json.dumps(st, indent=1).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("Access-Control-Allow-Origin", allow_origin)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass
    return H


def main():
    cfg = settings()
    checker = Checker(cfg)
    srv = ThreadingHTTPServer((cfg["http_bind"], cfg["http_port"]), make_handler(checker, cfg["allow_origin"]))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    print(f"status checker: {len(cfg['targets'])} targets every {cfg['check_secs']} s, "
          f"serving http://{cfg['http_bind']}:{cfg['http_port']}/status.json, "
          f"alerts {'on' if cfg['webhook'] else 'off'}", flush=True)
    while True:
        t0 = time.time()
        if checker.run_once():
            down = [h for h, v in checker.hosts.items() if not v["up"]]
            if down:
                print("down: " + ", ".join(sorted(down)), flush=True)
        else:
            print("every target failed: assuming our own connection is out, nothing changed", flush=True)
        time.sleep(max(5, cfg["check_secs"] - (time.time() - t0)))


if __name__ == "__main__":
    sys.exit(main())
