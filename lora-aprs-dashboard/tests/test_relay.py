import json
import socket
import sys
import threading
import unittest
from unittest import mock
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "relay"))
import aprs_discord_relay as r  # noqa: E402


class Pieces(unittest.TestCase):
    def test_passcode_known_value(self):
        self.assertEqual(r.passcode("K2GIA"), 16025)
        self.assertEqual(r.passcode("K2GIA-12"), 16025)

    def test_message_packet_pads_addressee(self):
        self.assertEqual(r.message_packet("K2GIA-12", "WXBOT", "07860", "1"),
                         "K2GIA-12>APRS,TCPIP*::WXBOT    :07860{1\r\n")

    def test_parse_message(self):
        line = "WXBOT>APRS,TCPIP*,qAC,T2X::K2GIA-12 :Mon: Sunny, high 41.{12"
        self.assertEqual(r.parse_message(line),
                         ("WXBOT", "K2GIA-12", "Mon: Sunny, high 41.", "12"))
        self.assertIsNone(r.parse_message("N0CALL>APRS:!4000.00N/07400.00W-"))

    def test_decode_wx_positional(self):
        s = r.decode_wx("!4012.34N/07412.34W_220/004g010t034r000p000h62b10160",
                        "K2GIA-13")
        self.assertIn("34°F", s)
        self.assertIn("wind 4 mph from the SW, gusting 10", s)
        self.assertIn("humidity 62%", s)
        self.assertIn("pressure 30.00 inHg", s)

    def test_decode_wx_positionless_and_negative_temp(self):
        s = r.decode_wx("_10090556c000s000g000t-05r000p000h00b10300")
        self.assertIn("-5°F", s)
        self.assertIn("wind calm", s)
        self.assertIn("humidity 100%", s)

    def test_decode_wx_missing_values(self):
        s = r.decode_wx("!4012.34N/07412.34W_.../...g...t070")
        self.assertEqual(s, "weather: 70°F")

    def test_not_weather(self):
        self.assertIsNone(r.decode_wx("!4012.34N/07412.34W-hello"))

    def test_limiter(self):
        lim = r.Limiter(2)
        self.assertTrue(lim.ok(0))
        self.assertTrue(lim.ok(1))
        self.assertFalse(lim.ok(2))
        self.assertTrue(lim.ok(61))


class Handle(unittest.TestCase):
    def setUp(self):
        self.cfg = r.config({"RELAY_CALL": "K2GIA-12", "NJLORA_GROUP": "NJLORA",
                             "WX_WATCH": "K2GIA-13"})
        self.state = {"dupes": {}, "wx_last": {}}
        self.posts, self.sent = [], []

    def feed(self, line):
        r.handle_line(line, self.cfg, self.state, self.posts.append,
                      self.sent.append)

    def test_group_message_is_posted_acked_and_deduped(self):
        line = "N2ABC-9>APRS,TCPIP*::K2GIA-12 :hello group{7"
        self.feed(line)
        self.feed(line)
        self.assertEqual(self.posts, ["**NJLORA** — N2ABC-9: hello group"])
        self.assertEqual(len(self.sent), 2)  # acked both times

    def test_messages_for_others_ignored(self):
        self.feed("N2ABC-9>APRS,TCPIP*::W1AW     :hi{1")
        self.assertEqual(self.posts, [])

    def test_ack_not_posted(self):
        self.feed("ANSRVR>APRS,TCPIP*::K2GIA-12 :ack1")
        self.assertEqual(self.posts, [])

    def test_wx_throttled(self):
        pkt = "K2GIA-13>APRS,WIDE1-1:!4012.34N/07412.34W_220/004g010t034h62"
        self.feed(pkt)
        self.feed(pkt)
        self.assertEqual(len(self.posts), 1)

    def test_unwatched_station_ignored(self):
        self.feed("N0CALL>APRS:!4012.34N/07412.34W_220/004g010t034")
        self.assertEqual(self.posts, [])


class Rf(unittest.TestCase):
    BL = {"ANSRVR", "OTA"}

    def row(self, i, kind="rx", type_="message", info="K2GIA-10 :hello there{12",
            sender="N0CALL-9"):
        return {"id": i, "kind": kind, "type": type_, "info": info, "sender": sender}

    def test_event_channels_and_format(self):
        key, ch, text = r.rf_event(self.row(1))
        self.assertEqual(ch, "rf")
        self.assertEqual(text, "📡 **RF Message**\n**From:** N0CALL-9\n**To:** K2GIA-10\n**Message:** hello there")
        _, ch, text = r.rf_event(self.row(2, kind="tx"))
        self.assertEqual(ch, "is")
        self.assertIn("🌐 **Internet Message (sent by K2GIA-10)**", text)
        self.assertIsNotNone(r.rf_event(self.row(3, info="::K2GIA-10 :via mqtt{5")))

    def test_not_posted(self):
        for row in (self.row(1, type_="position"), self.row(2, kind="crc"),
                    self.row(3, info="K2GIA-10 :ack12"),
                    self.row(4, info="K2GIA-10 :\x01\x02\x03\x04\x05"),
                    self.row(5, info="K2GIA-10 :"),
                    self.row(6, info="K2GIA-10 :ok"),          # under 3 characters
                    self.row(7, sender="ANSRVR"),
                    self.row(8, info="OTA      :hello there")):
            self.assertIsNone(r.rf_event(row, blocklist=self.BL), row)

    def test_poll_skips_history_then_posts_new_once(self):
        cfg = r.config({})
        state = {"dupes": {}, "last_id": 0, "first": True}
        posts = []
        post = lambda text, channel="rf": posts.append((channel, text))
        rows = [self.row(1), self.row(2, info="K2GIA-10 :second{2")]
        fetch = lambda base, rows=rows: [dict(x) for x in rows]
        self.assertEqual(r.rf_poll_once(cfg, state, post, fetch), 0)
        self.assertEqual(posts, [])              # history not reposted
        rows.append(self.row(3, info="K2GIA-10 :third{3"))
        rows.append(self.row(4, info="K2GIA-10 :third{3"))  # retry of the same
        rows.append(self.row(5, kind="tx", info="W1AW     :from the internet{9"))
        self.assertEqual(r.rf_poll_once(cfg, state, post, fetch), 2)
        self.assertEqual(r.rf_poll_once(cfg, state, post, fetch), 0)
        self.assertEqual([c for c, _ in posts], ["rf", "is"])
        self.assertIn("third", posts[0][1])

    def test_real_v4_tx_message_posts_to_internet_channel(self):
        # Seen Dec 4 22:27: the dashboard row for a message K2GIA-10 transmitted.
        row = self.row(1, kind="tx", sender=None,
                       info="KD2ETU-7 ---> K2GIA-9:Replying back to your test!{00}")
        key, ch, text = r.rf_event(row)
        self.assertEqual(ch, "is")
        self.assertEqual(key[1:4], ("KD2ETU-7", "K2GIA-9", "Replying back to your test!"))
        self.assertIn("**From:** KD2ETU-7\n**To:** K2GIA-9\n", text)
        self.assertIsNone(r.rf_event(self.row(2, kind="tx", sender=None,
                                              info="QRX ---> K2GIA-9:ack5")))
        self.assertIsNone(r.rf_event(self.row(3, kind="tx", sender=None,
                                              info="ANSRVR ---> K2GIA-9:hello there"),
                                     blocklist=self.BL))

    def test_retries_with_message_id_deduped_for_30_minutes(self):
        cfg = r.config({})
        state = {"dupes": {}, "last_id": 0, "first": False}
        posts = []
        post = lambda text, channel="rf": posts.append(channel)
        rows = []
        fetch = lambda base: [dict(x) for x in rows]
        clock = [1000.0]
        with mock.patch.object(r.time, "time", lambda: clock[0]):
            rows.append(self.row(1, info="KD2ETU   :Hi from K2GIA{7"))
            rows.append(self.row(2, info="KD2ETU   :no id here"))
            self.assertEqual(r.rf_poll_once(cfg, state, post, fetch), 2)
            clock[0] += 210                      # APRSdroid retry 3.5 min later
            rows.append(self.row(3, info="KD2ETU   :Hi from K2GIA{7"))
            rows.append(self.row(4, info="KD2ETU   :no id here"))
            self.assertEqual(r.rf_poll_once(cfg, state, post, fetch), 1)  # id one held
            clock[0] += 1800                     # past 30 minutes: new post
            rows.append(self.row(5, info="KD2ETU   :Hi from K2GIA{7"))
            self.assertEqual(r.rf_poll_once(cfg, state, post, fetch), 1)

    def test_default_blocklist_and_webhook_fallbacks(self):
        self.assertIn("ANSRVR", r.config({})["blocklist"])
        c = r.config({"DISCORD_WEBHOOK_URL": "a"})
        self.assertEqual((c["rf_webhook"], c["is_webhook"]), ("a", "a"))
        c = r.config({"DISCORD_WEBHOOK_URL": "a", "DISCORD_WEBHOOK_RF": "b"})
        self.assertEqual((c["rf_webhook"], c["is_webhook"]), ("b", "b"))
        c = r.config({"DISCORD_WEBHOOK_URL": "a", "DISCORD_WEBHOOK_RF": "b",
                      "DISCORD_WEBHOOK_IS": "c"})
        self.assertEqual((c["rf_webhook"], c["is_webhook"]), ("b", "c"))


class Watchdog(unittest.TestCase):
    NOW = 1_000_000.0

    def cfg(self):
        return r.config({"NODE_LABEL": "cnjmesh3"})

    def sysd(self, forecast_state="inactive", stamp_age_h=5, active="active"):
        def run(*a):
            if a[0] == "is-enabled":
                return "enabled"
            if a[0] == "is-active":
                return active
            if a[0] == "show":
                return (f"ActiveState={forecast_state}\nResult=success\n"
                        f"ExecMainStartTimestamp=@{int(self.NOW - stamp_age_h * 3600)}")
        return run

    def web(self, ts_age_h=0.1, up=True):
        def get(url):
            if not up:
                raise OSError("down")
            return [{"ts": self.NOW - ts_age_h * 3600}] if "packets" in url else {}
        return get

    def test_all_good(self):
        res = r.check_all(self.cfg(), self.sysd(), self.web(), self.NOW)
        self.assertTrue(all(ok for _, ok, _ in res), res)

    def test_each_failure_is_caught(self):
        bad = lambda *a, **k: {k_: ok for k_, ok, _ in r.check_all(self.cfg(), *a, now=self.NOW, **k)}
        self.assertFalse(bad(run=self.sysd(forecast_state="failed"), get=self.web())["forecast-run"])
        self.assertFalse(bad(run=self.sysd(stamp_age_h=40), get=self.web())["forecast-stale"])
        self.assertFalse(bad(run=self.sysd(active="failed"), get=self.web())["unit:aprs-discord-rf.service"])
        self.assertFalse(bad(run=self.sysd(), get=self.web(up=False))["dashboard"])
        self.assertFalse(bad(run=self.sysd(), get=self.web(ts_age_h=5))["igate-silent"])

    def test_not_installed_units_are_skipped(self):
        res = r.check_all(self.cfg(), lambda *a: "disabled", self.web(), self.NOW)
        self.assertEqual({k for k, _, _ in res}, {"dashboard", "igate-silent"})

    def test_alert_once_then_recover(self):
        posts, ok = [], [True]
        post = lambda t: (posts.append(t), ok[0])[1]
        cfg = self.cfg()
        down = [("dashboard", False, "the dashboard is not answering")]
        up = [("dashboard", True, "")]
        st = r.watchdog_step(cfg, down, {}, post)
        st = r.watchdog_step(cfg, down, st, post)       # still down: no repeat
        self.assertEqual(len(posts), 1)
        self.assertIn("🚨 cnjmesh3:", posts[0])
        st = r.watchdog_step(cfg, up, st, post)
        self.assertEqual(len(posts), 2)
        self.assertIn("✅", posts[1])
        self.assertEqual(st, {})

    def test_failed_post_is_retried(self):
        posts = []
        cfg, down = self.cfg(), [("dashboard", False, "down")]
        st = r.watchdog_step(cfg, down, {}, lambda t: False)
        self.assertEqual(st, {})                        # not marked as told
        st = r.watchdog_step(cfg, down, st, lambda t: posts.append(t) or True)
        self.assertEqual(len(posts), 1)


class HealthTests(unittest.TestCase):
    def test_alerts_once_after_three_failures_then_recovery(self):
        sent = []
        h = r.Health(lambda t: sent.append(t) or True)
        h.result("post-rf", False, "RF posts failing")
        h.result("post-rf", False, "RF posts failing")
        self.assertEqual(sent, [])                       # not yet
        h.result("post-rf", False, "RF posts failing")
        self.assertEqual(len(sent), 1)
        h.result("post-rf", False, "RF posts failing")
        self.assertEqual(len(sent), 1)                   # only once
        h.result("post-rf", True, "")
        self.assertEqual(len(sent), 2)
        self.assertIn("recovered", sent[1])
        h.result("post-rf", True, "")
        self.assertEqual(len(sent), 2)                   # recovery only once

    def test_success_resets_the_count(self):
        sent = []
        h = r.Health(lambda t: sent.append(t) or True)
        for ok in (False, False, True, False, False):
            h.result("k", ok, "bad")
        self.assertEqual(sent, [])

    def test_immediate_alert_for_dead_webhook(self):
        sent = []
        h = r.Health(lambda t: sent.append(t) or True)
        h.result("webhook-is", False, "gone", immediate=True)
        self.assertEqual(len(sent), 1)

    def test_failed_alert_is_retried(self):
        results = iter([False, True])
        sent = []
        h = r.Health(lambda t: sent.append(t) or next(results))
        h.result("k", False, "gone", immediate=True)     # alert refused
        h.result("k", False, "gone", immediate=True)     # tried again
        h.result("k", False, "gone", immediate=True)     # accepted earlier: quiet
        self.assertEqual(len(sent), 2)

    def test_webhook_status(self):
        import io
        import urllib.error

        class Ok:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return b"{}"

        def err(code):
            def op(req, timeout=0):
                raise urllib.error.HTTPError("u", code, "x", {}, io.BytesIO())
            return op

        def net(req, timeout=0):
            raise urllib.error.URLError("down")

        self.assertEqual(r.webhook_status("http://x", lambda q, timeout=0: Ok()), "ok")
        self.assertEqual(r.webhook_status("http://x", err(404)), "dead")
        self.assertEqual(r.webhook_status("http://x", err(401)), "dead")
        self.assertEqual(r.webhook_status("http://x", err(500)), "unknown")
        self.assertEqual(r.webhook_status("http://x", net), "unknown")


class FakeAprsIs(threading.Thread):
    """Answers the login, then replies to each WXBOT query with two lines."""

    def __init__(self):
        super().__init__(daemon=True)
        self.srv = socket.socket()
        self.srv.bind(("127.0.0.1", 0))
        self.srv.listen(1)
        self.port = self.srv.getsockname()[1]
        self.received = []

    def run(self):
        c, _ = self.srv.accept()
        c.settimeout(10)
        buf = b""
        while True:
            try:
                data = c.recv(4096)
            except Exception:
                return
            if not data:
                return
            buf += data
            while b"\n" in buf:
                line, buf = buf.split(b"\n", 1)
                text = line.decode().strip()
                self.received.append(text)
                if text.startswith("user "):
                    c.sendall(b"# logresp K2GIA-12 verified, server TEST\r\n")
                elif "::WXBOT" in text and "{" in text:
                    n = text.rsplit("{", 1)[1]
                    q = text.split(":", 3)[3].rsplit("{", 1)[0]
                    for i, part in enumerate((f"Forecast for {q} part one.",
                                              "Part two.")):
                        mid = f"{n}{i}"
                        c.sendall((f"WXBOT>APRS,TCPIP*::K2GIA-12 :{part}{{{mid}\r\n"
                                   ).encode())
                        # resend of the first line: must not be duplicated
                        if i == 0:
                            c.sendall((f"WXBOT>APRS,TCPIP*::K2GIA-12 :{part}{{{mid}\r\n"
                                       ).encode())


class FakeDiscord(BaseHTTPRequestHandler):
    bodies = []

    def do_POST(self):
        n = int(self.headers["Content-Length"])
        FakeDiscord.bodies.append((json.loads(self.rfile.read(n)),
                                   self.headers.get("User-Agent")))
        self.send_response(204)
        self.end_headers()

    def log_message(self, *a):
        pass


class Forecast(unittest.TestCase):
    def test_end_to_end(self):
        aprs = FakeAprsIs()
        aprs.start()
        web = HTTPServer(("127.0.0.1", 0), FakeDiscord)
        threading.Thread(target=web.serve_forever, daemon=True).start()
        FakeDiscord.bodies.clear()
        cfg = r.config({
            "APRS_HOST": "127.0.0.1", "APRS_PORT": str(aprs.port),
            "DISCORD_WEBHOOK_URL": f"http://127.0.0.1:{web.server_port}/hook",
            "FORECAST_NORTH": "07860", "FORECAST_SOUTH": "08401",
            "REPLY_QUIET_SECONDS": "2", "REPLY_MAX_SECONDS": "10"})
        logs = []
        code = r.run_forecast(cfg, log=logs.append)
        web.shutdown()
        self.assertEqual(code, 0, logs)
        self.assertEqual(len(FakeDiscord.bodies), 2)  # one post per region
        (north, ua), (south, _) = FakeDiscord.bodies
        self.assertEqual(north["allowed_mentions"], {"parse": []})
        self.assertEqual(ua, r.USER_AGENT)
        self.assertIn("**North NJ forecast**", north["content"])
        self.assertIn("Forecast for 07860 part one. Part two.", north["content"])
        self.assertNotIn("South", north["content"])
        self.assertIn("**South NJ forecast**", south["content"])
        self.assertIn("Forecast for 08401 part one. Part two.", south["content"])
        self.assertEqual(north["content"].count("part one"), 1)  # resend not duplicated
        self.assertTrue(any(l.startswith("K2GIA-12>APRS,TCPIP*::WXBOT    :ack")
                            for l in aprs.received))
        self.assertTrue(aprs.received[0].endswith("filter g/K2GIA-12"))
        self.assertNotIn("hook", "\n".join(logs))  # webhook URL never logged

    def test_dry_run_posts_nothing(self):
        aprs = FakeAprsIs()
        aprs.start()
        cfg = r.config({"APRS_HOST": "127.0.0.1", "APRS_PORT": str(aprs.port),
                        "FORECAST_NORTH": "07860", "REPLY_QUIET_SECONDS": "2",
                        "REPLY_MAX_SECONDS": "10"})
        logs = []
        self.assertEqual(r.run_forecast(cfg, dry_run=True, log=logs.append), 0)
        self.assertTrue(any("dry run" in l for l in logs))


if __name__ == "__main__":
    unittest.main()
