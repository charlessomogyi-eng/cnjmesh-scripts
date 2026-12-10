import json
import time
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


class GroupMsg(unittest.TestCase):
    G = {"NJAPRS"}

    def test_parse(self):
        f = r.group_msg
        self.assertEqual(f("K2ERK-9>APY400,WIDE1-1,qAR,KB2EAR-1::NJAPRS   :Hello group{12", self.G),
                         ("K2ERK-9", "NJAPRS", "Hello group"))
        self.assertEqual(f("K2GIA-6>APZ,TCPIP*,qAC,T2X::njaprs   :no number", self.G),
                         ("K2GIA-6", "NJAPRS", "no number"))
        # third-party wrapped
        self.assertEqual(f("K2GIA-10>APLRG1,qAR,K2GIA-10:}KD2UWR-7>APLRT1,TCPIP,K2GIA-10*::NJAPRS   :from LoRa", self.G),
                         ("KD2UWR-7", "NJAPRS", "from LoRa"))
        for bad in ("K2ERK-9>APY400::K2GIA-1  :not a group{1",
                    "K2ERK-9>APY400::NJAPRS   :ack12",
                    "K2ERK-9>APY400::NJAPRS   :   ",
                    "K2ERK-9>APY400:!4024.00N/07433.00W>position"):
            self.assertIsNone(f(bad, self.G), bad)
        self.assertIsNone(f("K2ERK-9>APY400::NJAPRS   :hi there", set()))

    def test_post_is_neutral(self):
        self.assertEqual(r.group_post("K2ERK-9", "NJAPRS", "Hello *group*"),
                         "👥 **NJAPRS** · K2ERK-9: **Hello \\*group\\***")


class Rf(unittest.TestCase):
    BL = {"ANSRVR", "OTA"}

    def row(self, i, kind="rx", type_="message", info="K2GIA-10 :hello there{12",
            sender="N0CALL-9"):
        return {"id": i, "kind": kind, "type": type_, "info": info, "sender": sender}

    def test_event_channels_and_format(self):
        key, ch, text = r.rf_event(self.row(1))
        self.assertEqual(ch, "rf")
        self.assertTrue(text.startswith("📡 From: N0CALL-9 · To: K2GIA-10 · Msg: **hello there**\n-# Via: LoRa, heard by K2GIA-10 · "), text)
        _, ch, text = r.rf_event(self.row(2, kind="tx"))
        self.assertEqual(ch, "is")
        self.assertIn("-# Via: internet, sent out on LoRa by K2GIA-10", text)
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
        self.assertIn("From: KD2ETU-7 · To: K2GIA-9 · ", text)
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


class OnAirMode(unittest.TestCase):
    CFG = {"onair_lat": 40.40, "onair_lon": -74.50, "onair_km": 175.0}

    def test_2m_only_listed_states_lora_everywhere(self):
        cfg = dict(self.CFG, onair_2m_states={"NJ"})
        st = r.OnAir("", {"K2GIA-10"}, today="2026-12-06")
        out, pa = [], lambda a, b: "Morrisville, PA"
        noon = time.mktime((2026, 12, 6, 12, 0, 0, 0, 0, -1))
        r.onair_step("K1OBX-7>APRS,WIDE1-1,qAR,N2MH-15:!4012.00N/07447.00W>", cfg, st, out, noon, pa)
        r.onair_step("K3YLE-9>APLRT1,WIDE1-1,qAR,N2MH-15:!4012.00N/07447.00W>", cfg, st, out, noon, pa)
        r.onair_step("N2DH-9>APRS,WIDE1-1,qAR,N2MH-15:!4024.00N/07433.00W>", cfg, st, out, noon,
                     lambda a, b: "Edison, NJ")
        r.onair_step("N2XX-9>APRS,WIDE1-1,qAR,N2MH-15:!4024.00N/07433.00W>", cfg, st, out, noon,
                     lambda a, b: "")
        self.assertEqual(len(out), 2)
        self.assertIn("K3YLE-9", out[0]); self.assertIn("N2DH-9", out[1])
        self.assertEqual(st.counts["skip_2m_state"], 2)

    def test_new_tag_after_warmup_and_saved(self):
        import os, tempfile
        nj = lambda a, b: "Edison, NJ"
        line = "N2DH-9>APRS,WIDE1-1,qAR,N2MH-15:!4024.00N/07433.00W>"
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.json")
            st = r.OnAir(p, (), today="2026-12-06")
            out = []
            day = lambda n: time.mktime((2026, 12, n, 12, 0, 0, 0, 0, -1))
            r.onair_step(line, self.CFG, st, out, day(6), nj)       # warm-up: no tag
            self.assertNotIn("🆕", out[-1])
            st.save()
            st = r.OnAir(p, (), today="2026-12-13")                 # 7 days later
            self.assertEqual(st.since, "2026-12-06")
            r.onair_step(line, self.CFG, st, out, day(13), nj)      # known: no tag
            self.assertNotIn("🆕", out[-1])
            r.onair_step(line.replace("N2DH-9", "KD2NEW-7"), self.CFG, st, out, day(13), nj)
            self.assertIn("🆕 **KD2NEW-7**", out[-1])
            self.assertEqual(st.counts["new"], 1)

    def test_message_senders(self):
        cfg = dict(self.CFG, onair_2m_states={"NJ"}, onair_local_igates={"K2GIA-1"})
        st = r.OnAir("", (), today="2026-12-06")
        out, nj = [], lambda a, b: "Matawan, NJ"
        noon = time.mktime((2026, 12, 6, 12, 0, 0, 0, 0, -1))
        # no known position, heard by K2GIA-1 -> posts "heard by"
        r.onair_step("KE2CNN-7>APRS,KB2EAR-1*,WIDE2,qAR,K2GIA-1::KE2CNN   :On the way",
                     cfg, st, out, noon, nj)
        self.assertIn("💬 **2 m**", out[-1]); self.assertIn("heard by K2GIA-1", out[-1])
        # no known position, other iGate -> skipped
        r.onair_step("N2AAA-7>APRS,WIDE2,qAR,N2MH-15::N2BBB    :hello there", cfg, st, out, noon, nj)
        self.assertEqual(len(out), 1); self.assertEqual(st.counts["skip_msg_nopos"], 1)
        # known position (beacon out of state filter would skip; here NJ) -> placed
        r.onair_step("N2CCC>APRS,qAR,N2MH-15:!4024.00N/07433.00W#", cfg, st, out, noon, nj)  # digi: not posted, but cached
        r.onair_step("N2CCC>APRS,WIDE2,qAR,N2MH-15::N2DDD    :testing", cfg, st, out, noon, nj)
        self.assertIn("near Matawan, NJ", out[-1]); self.assertIn("💬", out[-1])
        # acks, bots and internet-only messages are ignored
        for ln in ("N2EEE>APRS,qAR,K2GIA-1::N2FFF    :ack12",
                   "N2EEE>APRS,qAR,K2GIA-1::MPAD     :wx",
                   "N2EEE>APRS,TCPIP*,qAC,T2X::N2FFF    :hi there"):
            r.onair_step(ln, cfg, st, out, noon, nj)
        self.assertEqual(len(out), 2)

    def test_map_file_for_dashboard(self):
        import json as _j, os, tempfile
        cfg = dict(self.CFG, onair_2m_states={"NJ"}, onair_local_igates={"K2GIA-1"})
        with tempfile.TemporaryDirectory() as d:
            sp, mp = os.path.join(d, "s.json"), os.path.join(d, "today.json")
            st = r.OnAir(sp, (), today="2026-12-06")
            out, nj = [], lambda a, b: "Edison, NJ"
            t0 = time.mktime((2026, 12, 6, 12, 0, 0, 0, 0, -1))
            r.onair_step("N2DH-9>APRS,KB2EAR-1*,WIDE2,qAR,N2MH-15:!4024.00N/07433.00W>", cfg, st, out, t0, nj)
            r.onair_step("N2DH-9>APRS,qAR,N2MH-15:!4025.00N/07433.00W>", cfg, st, out, t0 + 600, nj)
            r.onair_step("KE2CNN-7>APRS,qAR,K2GIA-1::KE2CNN   :Call me back", cfg, st, out, t0, nj)
            st.write_map(mp)
            m = _j.load(open(mp))
            self.assertEqual(oct(os.stat(mp).st_mode & 0o777), "0o644")
            by = {e["call"]: e for e in m["stations"]}
            self.assertEqual(by["N2DH-9"]["lat"], round(40 + 25 / 60, 4))       # moved: pin follows
            self.assertEqual(by["N2DH-9"]["last"], int(t0 + 600))
            self.assertEqual((by["N2DH-9"]["band"], by["N2DH-9"]["place"], by["N2DH-9"]["via"]),
                             ("2 m", "Edison, NJ", "KB2EAR-1"))
            self.assertIsNone(by["KE2CNN-7"]["lat"]); self.assertEqual(by["KE2CNN-7"]["heard_by"], "K2GIA-1")
            st.save()
            self.assertIn("N2DH-9", r.OnAir(sp, (), today="2026-12-06").map)   # survives restart
            again = r.OnAir(sp, (), today="2026-12-07"); again.write_map(mp)
            self.assertEqual(_j.load(open(mp))["stations"], [])                 # new day: empty

    def test_infra_layer(self):
        import os, tempfile
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "s.json")
            st = r.OnAir(sp, (), today="2026-12-06")
            out, nj = [], lambda a, b: "Edison, NJ"
            t0 = time.mktime((2026, 12, 6, 12, 0, 0, 0, 0, -1))
            # LoRa iGate beacon sent over the internet (qAC): still goes on the layer
            r.onair_step("N2VEN-10>APLRG1,TCPIP*,qAC,T2TEST:!4048.00NL07300.00W&LoRa iGate", self.CFG, st, out, t0, nj)
            r.onair_step("N2CCC>APRS,qAR,N2MH-15:!4024.00N/07433.00W#", self.CFG, st, out, t0, nj)   # 2 m digi
            r.onair_step("W9FAR-10>APLRG1,TCPIP*,qAC,T2TEST:!4100.00NL08800.00W&far", self.CFG, st, out, t0, nj)
            self.assertEqual(out, [])                                     # never posted to Discord
            self.assertEqual(st.map, {})                                  # not on the main view
            by = {e["call"]: e for e in st.infra_list(now=t0)}
            self.assertEqual(set(by), {"N2VEN-10", "N2CCC"})              # out-of-range one dropped
            self.assertEqual((by["N2VEN-10"]["band"], by["N2VEN-10"]["kind"]), ("LoRa", "iGate"))
            self.assertEqual((by["N2CCC"]["band"], by["N2CCC"]["kind"]), ("2 m", "digi"))
            st.save()
            nxt = r.OnAir(sp, (), today="2026-12-07")                     # new day: layer kept
            self.assertEqual(len(nxt.infra_list(now=t0 + 86400)), 2)
            self.assertEqual(nxt.infra_list(now=t0 + 3 * 86400), [])      # aged out after 2 days

    def test_map_fills_from_old_state_without_reposting(self):
        import json as _j, os, tempfile
        cfg = dict(self.CFG, onair_2m_states={"NJ"})
        with tempfile.TemporaryDirectory() as d:
            sp = os.path.join(d, "s.json")
            _j.dump({"date": "2026-12-06", "seen": ["N2DH-9", "K1OBX-7"], "lora": []}, open(sp, "w"))
            st = r.OnAir(sp, (), today="2026-12-06")
            out, t0 = [], time.mktime((2026, 12, 6, 16, 0, 0, 0, 0, -1))
            r.onair_step("N2DH-9>APRS,qAR,N2MH-15:!4024.00N/07433.00W>", cfg, st, out, t0, lambda a, b: "Edison, NJ")
            r.onair_step("K1OBX-7>APRS,qAR,N2MH-15:!4012.00N/07447.00W>", cfg, st, out, t0, lambda a, b: "Morrisville, PA")
            self.assertEqual(out, [])                          # no repeat posts
            self.assertEqual(set(st.map), {"N2DH-9"})          # NJ pin added, PA 2 m left off

    def test_group_messages_routed(self):
        row = {"type": "message", "kind": "rx", "sender": "KD2UWR-7",
               "info": ":NJAPRS   :Anyone on tonight?{12"}
        ev = r.rf_event(row, "K2GIA-10", (), {"NJAPRS"})
        self.assertEqual(ev[1], "group")
        self.assertIn("👥 **NJAPRS** · **KD2UWR-7**: Anyone on tonight?", ev[2])
        self.assertIsNone(r.rf_event(row, "K2GIA-10", (), set()))   # no groups set: bot filter as before
        ack = dict(row, info=":NJAPRS   :ack12")
        self.assertIsNone(r.rf_event(ack, "K2GIA-10", (), {"NJAPRS"}))

    def test_decode_uncompressed_compressed_mice(self):
        la, lo, t, c = r.decode_position("APRS", "!4024.00N/07433.00W>comment")
        self.assertAlmostEqual(la, 40.4, 3); self.assertAlmostEqual(lo, -74.55, 3)
        self.assertEqual((t, c), ("/", ">"))
        la, lo, t, c = r.decode_position("APRS", "@061200z4024.00N/07433.00W-x")
        self.assertEqual(c, "-")
        # compressed: lat 40.4, lon -74.55 built from the spec formulas
        def enc(n):
            out = ""
            for _ in range(4):
                out = chr(n % 91 + 33) + out
                n //= 91
            return out
        y = enc(round(380926 * (90 - 40.4))); x = enc(round(190463 * (180 - 74.55)))
        la, lo, t, c = r.decode_position("APRS", "!/" + y + x + ">  T")
        self.assertAlmostEqual(la, 40.4, 3); self.assertAlmostEqual(lo, -74.55, 3)
        # Mic-E: dest for 40 24.00 N, west, lon 74 33.00
        info = "`" + chr(74 + 28) + chr(33 + 28) + chr(0 + 28) + "\x1c\x1c\x1c>/"
        la, lo, t, c = r.decode_position("TPRT0P", info)
        self.assertAlmostEqual(la, 40.4, 3); self.assertAlmostEqual(lo, -74.55, 3)
        self.assertEqual((t, c), ("/", ">"))

    def test_classify_skips_and_bands(self):
        lora = {"K2GIA-10"}
        car = "KE2BSB-9>APRS,KB2EAR-1*,WIDE1*,WIDE2-1,qAR,N2MH-15:!4024.00N/07433.00W>"
        ev = r.onair_classify(car, lora)
        self.assertEqual((ev["skip"], ev["band"], ev["via"]), (None, "2 m", "KB2EAR-1"))
        # internet-only (APRSdroid over APRS-IS)
        self.assertEqual(r.onair_classify(
            "K2GIA-5>APDR16,TCPIP*,qAC,T2X:=4024.00N/07433.00W$", lora)["skip"], "internet")
        # weather symbol and weather data
        self.assertEqual(r.onair_classify(
            "W2X>APRS,WIDE1-1,qAR,N2MH-15:!4024.00N/07433.00W_220/004g010t034", lora)["skip"], "wx")
        # digipeater symbol; LoRa iGate beacon is learned even though it came via TCPIP
        self.assertEqual(r.onair_classify(
            "KB2EAR-1>APNU19,qAR,KB2EAR-1:!4024.00N/07433.00W#", lora)["skip"], "infra")
        r.onair_classify("AC2F-10>APLRG1,TCPIP*,qAC,T2HUN:!4018.21NL07415.21W&LoRa", lora)
        self.assertIn("AC2F-10", lora)
        # tracker gated by a known LoRa iGate counts as LoRa; LoRa tocall too
        ev = r.onair_classify("AC2F-7>TPRT0P,WIDE1-1,qAR,AC2F-10:`fA\x1c\x1c\x1c\x1c>/", lora)
        self.assertEqual(ev["band"], "LoRa")
        ev = r.onair_classify("K2GIA-9>APLRT1,WIDE1-1,qAR,N2MH-15:!4024.00N/07433.00W[", lora)
        self.assertEqual(ev["band"], "LoRa")
        # objects and third-party
        self.assertEqual(r.onair_classify(
            "N2X>APRS,qAR,N2MH-15:;147.000NJ*061200z4024.00N/07433.00Wr", lora)["skip"], "object")

    def test_step_posts_once_per_day_and_respects_radius(self):
        st = r.OnAir("", {"K2GIA-10"}, today="2026-12-06")
        out = []
        car = "KE2BSB-9>APRS,WIDE1-1,qAR,N2MH-15:!4024.00N/07433.00W>"
        noon = time.mktime((2026, 12, 6, 12, 0, 0, 0, 0, -1))
        r.onair_step(car, self.CFG, st, out, now=noon, place=lambda a, b: "Freehold, NJ")
        r.onair_step(car, self.CFG, st, out, now=noon + 60)
        self.assertEqual(len(out), 1)
        self.assertIn("📻 **2 m** · **KE2BSB-9** · near Freehold, NJ", out[0])
        self.assertIn("<https://aprs.fi/info/a/KE2BSB-9>", out[0])
        far = "W6X-9>APRS,WIDE1-1,qAR,W6Y:!3400.00N/11800.00W>"
        r.onair_step(far, self.CFG, st, out, now=noon)
        self.assertEqual((len(out), st.counts.get("skip_far")), (1, 1))
        r.onair_step(car, self.CFG, st, out, now=noon + 86400)   # next day
        self.assertEqual(len(out), 2)

    def test_state_file_roundtrip(self):
        import tempfile, os
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "s.json")
            st = r.OnAir(p, {"K2GIA-10"}, today="2026-12-06")
            st.first("KE2BSB-9"); st.lora.add("AC2F-10"); st.save()
            again = r.OnAir(p, (), today="2026-12-06")
            self.assertFalse(again.first("KE2BSB-9"))
            self.assertIn("AC2F-10", again.lora)
            self.assertTrue(r.OnAir(p, (), today="2026-12-07").first("KE2BSB-9"))

    def test_nws_place_parses_and_caches(self):
        calls = []

        class Resp:
            def __init__(self, b): self.b = b
            def read(self): return self.b
            def __enter__(self): return self
            def __exit__(self, *a): return False

        def opener(req, timeout=10):
            calls.append(req.full_url)
            return Resp(json.dumps({"properties": {"relativeLocation": {"properties": {
                "city": "Freehold", "state": "NJ"}}}}).encode())
        cache = {}
        self.assertEqual(r.nws_place(40.3, -74.25, cache, opener), "Freehold, NJ")
        self.assertEqual(r.nws_place(40.301, -74.251, cache, opener), "Freehold, NJ")
        self.assertEqual(len(calls), 1)
        self.assertEqual(r.nws_place(10, 10, {}, lambda *a, **k: (_ for _ in ()).throw(OSError)), "")


class RfNoise(unittest.TestCase):
    def row(self, i, info, kind="rx", sender="W2KGY-2"):
        return {"id": i, "kind": kind, "type": "message", "sender": sender, "info": info}

    def test_telemetry_setup_messages_dropped(self):
        self.assertIsNone(r.rf_event(self.row(1, ":W2KGY-2  :UNIT.V,V,V,C,Load")))
        self.assertIsNone(r.rf_event(self.row(2, ":W2KGY-2  :PARM.Vin,Vbat")))

    def test_nws_statements_dropped(self):
        self.assertIsNone(r.rf_event(self.row(
            1, ":NWS_STMNT:071400z,Coastal Flood,NJZ006-104-106-108-NYZ072-074", sender="KB2EAR-13")))


class SilentPostTests(unittest.TestCase):
    """Relay-channel posts carry Discord's SUPPRESS_NOTIFICATIONS flag (1 << 12)."""

    def _sent_body(self, **kw):
        import io, json, os
        from unittest import mock
        import aprs_discord_relay as r
        seen = {}
        def fake_urlopen(req, timeout=0):
            seen["body"] = json.loads(req.data)
            return io.BytesIO(b"")
        with mock.patch.object(r.urllib.request, "urlopen", fake_urlopen), \
             mock.patch.dict(os.environ, kw.pop("env", {}), clear=False):
            self.assertTrue(r.post_discord("https://example.invalid/hook", "hi", **kw))
        return seen["body"]

    def test_silent_post_sets_the_flag(self):
        self.assertEqual(self._sent_body(silent=True)["flags"], 4096)

    def test_normal_post_has_no_flag(self):
        self.assertNotIn("flags", self._sent_body())

    def test_discord_silent_zero_turns_it_off(self):
        self.assertNotIn("flags", self._sent_body(silent=True, env={"DISCORD_SILENT": "0"}))
