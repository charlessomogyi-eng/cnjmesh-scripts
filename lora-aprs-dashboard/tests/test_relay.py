import json
import socket
import sys
import threading
import unittest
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
