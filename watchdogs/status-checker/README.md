# status-checker (cnjmesh3)

Feeds the "Currently unavailable" notice on the cnjmesh.me homepage (todo 15).

```
status_checker.py (cnjmesh3, port 8092) --GET each tool every 5 min, from outside via Cloudflare
        |
        +-- /status.json  <-- https://status.cnjmesh.me (cnjmesh1 tunnel)  <-- cnjmesh.me page script
        +-- optional Discord alerts: down / reminder every 6 h / recovered
```

- Targets default to every `.link-btn` on the homepage (Meshview x2, Malla x2, CoreScope, Hub, Analyzer, Meshomatic, aprs.cnjmesh.me). Override with `TARGETS` (space-separated URLs). Status is keyed by host name, which is what the page matches on.
- Down = HTTP >= 400 (Cloudflare 1033/502/530 included), timeout or connection error, `FAIL_THRESHOLD` (2) checks in a row. One good check = up.
- Every target failing at once = this Pi's own internet is out: nothing changes and `generated` goes stale, so after 15 min the page shows all buttons normally (fail safe). Same if cnjmesh1/the tunnel is down: the page can't fetch the file. It flags single tools, not a whole-house outage.
- `Access-Control-Allow-Origin: https://cnjmesh.me` (`ALLOW_ORIGIN`) so the homepage may read it. Only `/status.json` is served.
- Settings (all optional) in `/opt/status-checker/status.env`: `ALERT_WEBHOOK_URL`, `CHECK_SECS` (300), `FAIL_THRESHOLD` (2), `REMIND_HOURS` (6), `TIMEOUT_SECS` (20), `HTTP_PORT` (8092). State: `/var/lib/status-checker/state.json`.
- Tests: `python3 -m pytest -q test_status_checker.py` (debounce, alerts only counted when Discord accepts, own-outage guard, restart, HTTP/CORS contract). Page contract also checked in Chromium against `website/cnjmesh-me/index.html` with a faked status.json (Dec 6).
