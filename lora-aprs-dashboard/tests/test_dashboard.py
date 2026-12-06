import socket
import unittest

import support  # noqa: F401  (puts app/ on the path)
from dashboard import is_local, open_syslog_socket, settings


class Forwarding(unittest.TestCase):
    def cfg(self, forward, port=15140):
        return settings({"SYSLOG_BIND": "127.0.0.1", "SYSLOG_PORT": str(port),
                         "SYSLOG_FORWARD": forward})

    def test_local_addresses(self):
        self.assertTrue(is_local("127.0.0.1"))
        self.assertTrue(is_local("localhost"))
        self.assertFalse(is_local("192.0.2.1"))      # documentation range
        self.assertFalse(is_local("no-such-host.invalid"))

    def test_loop_to_own_port_is_refused(self):
        own = socket.gethostbyname(socket.gethostname())
        for target in ("127.0.0.1:15140", "localhost:15140", own + ":15140"):
            with self.subTest(target), self.assertRaises(ValueError):
                open_syslog_socket(self.cfg(target))

    def test_other_port_or_host_is_allowed(self):
        for target in ("127.0.0.1:15150", "192.0.2.1:15140"):
            with self.subTest(target):
                open_syslog_socket(self.cfg(target)).close()

    def test_bad_target(self):
        with self.assertRaises(ValueError):
            self.cfg("just-a-host")


if __name__ == "__main__":
    unittest.main()


class OnAirTab(unittest.TestCase):
    def test_reads_relay_file_or_reports_missing(self):
        import json, os, tempfile
        from dashboard import read_onair
        self.assertTrue(read_onair("/nonexistent/today.json")["missing"])
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "today.json")
            with open(p, "w") as fh:
                json.dump({"date": "2026-12-06", "updated": 1, "stations": [{"call": "N2DH-9"}]}, fh)
            got = read_onair(p)
            self.assertEqual(got["stations"][0]["call"], "N2DH-9")
            self.assertNotIn("missing", got)
            with open(p, "w") as fh:
                fh.write("{broken")
            self.assertTrue(read_onair(p)["missing"])


class PublicPort(unittest.TestCase):
    def test_public_server_serves_only_the_map(self):
        import json, os, tempfile, threading, urllib.request, urllib.error
        from http.server import ThreadingHTTPServer
        from dashboard import make_handler
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "today.json")
            json.dump({"date": "x", "updated": 1, "stations": [{"call": "N2DH-9"}]}, open(p, "w"))
            srv = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(None, onair_file=p, public=True))
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            base = "http://127.0.0.1:%d" % srv.server_address[1]
            try:
                self.assertIn(b"who's on the air", urllib.request.urlopen(base + "/").read())
                self.assertIn(b"N2DH-9", urllib.request.urlopen(base + "/api/onair").read())
                self.assertEqual(urllib.request.urlopen(base + "/leaflet/leaflet.js").status, 200)
                for path in ("/index.html", "/api/summary", "/api/packets", "/nope"):
                    with self.assertRaises(urllib.error.HTTPError) as cm:
                        urllib.request.urlopen(base + path)
                    self.assertEqual(cm.exception.code, 404)
            finally:
                srv.shutdown()
