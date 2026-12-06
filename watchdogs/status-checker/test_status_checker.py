import json, os, tempfile, threading, unittest, urllib.request, urllib.error
import status_checker as sc


class Fake:
    def __init__(self): self.up = {}; self.posts = []; self.post_ok = True; self.t = 1000.0
    def probe(self, url):
        host = sc.urlsplit(url).hostname
        return (True, 200) if self.up.get(host, True) else (False, 530)
    def post(self, text):
        self.posts.append(text); return self.post_ok
    def clock(self): return self.t


class CheckerTests(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        self.f = Fake()
        self.cfg = sc.settings({"STATE_FILE": os.path.join(self.d.name, "s.json"),
                                "TARGETS": "https://a.cnjmesh.me https://b.cnjmesh.me/x"})
        self.c = sc.Checker(self.cfg, self.f.probe, self.f.post, self.f.clock)

    def tearDown(self): self.d.cleanup()

    def step(self, secs=300):
        self.f.t += secs; return self.c.run_once()

    def test_down_after_two_fails_then_recovery(self):
        self.step()
        self.assertTrue(self.c.status()["services"]["a.cnjmesh.me"]["up"])
        self.f.up["a.cnjmesh.me"] = False
        self.step()
        self.assertTrue(self.c.status()["services"]["a.cnjmesh.me"]["up"])      # one blip: still up
        self.step()
        self.assertFalse(self.c.status()["services"]["a.cnjmesh.me"]["up"])
        self.assertTrue(self.c.status()["services"]["b.cnjmesh.me"]["up"])
        self.assertEqual(len(self.f.posts), 1); self.assertIn("a.cnjmesh.me** is down", self.f.posts[0])
        self.step()
        self.assertEqual(len(self.f.posts), 1)                                   # no repeat yet
        self.f.up["a.cnjmesh.me"] = True
        self.step()
        self.assertTrue(self.c.status()["services"]["a.cnjmesh.me"]["up"])
        self.assertIn("back up", self.f.posts[-1])

    def test_reminder_and_unsent_alert_retried(self):
        self.step(); self.f.up["a.cnjmesh.me"] = False; self.f.post_ok = False
        self.step(); self.step()
        self.assertEqual(len(self.f.posts), 1)
        self.f.post_ok = True; self.step()
        self.assertEqual(len(self.f.posts), 2)                                   # retried, now sent
        self.step(6 * 3600 + 1)
        self.assertIn("still down", self.f.posts[-1])

    def test_all_fail_means_our_own_outage(self):
        self.step(); gen = self.c.status()["generated"]
        self.f.up.update({"a.cnjmesh.me": False, "b.cnjmesh.me": False})
        self.assertFalse(self.step()); self.assertFalse(self.step())
        st = self.c.status()
        self.assertEqual(st["generated"], gen)                                   # goes stale -> page fails safe
        self.assertTrue(all(v["up"] for v in st["services"].values()))
        self.assertEqual(self.f.posts, [])

    def test_state_survives_restart(self):
        self.step(); self.f.up["a.cnjmesh.me"] = False; self.step(); self.step()
        c2 = sc.Checker(self.cfg, self.f.probe, self.f.post, self.f.clock)
        self.assertFalse(c2.hosts["a.cnjmesh.me"]["up"])
        self.assertTrue(c2.hosts["a.cnjmesh.me"]["alerted_down"])

    def test_http_endpoint_cors_and_page_contract(self):
        srv = sc.ThreadingHTTPServer(("127.0.0.1", 0), sc.make_handler(self.c, "https://cnjmesh.me"))
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        base = "http://127.0.0.1:%d" % srv.server_address[1]
        try:
            with self.assertRaises(urllib.error.HTTPError) as cm:
                urllib.request.urlopen(base + "/status.json")
            self.assertEqual(cm.exception.code, 503)                             # before first check
            self.step()
            r = urllib.request.urlopen(base + "/status.json")
            self.assertEqual(r.headers["Access-Control-Allow-Origin"], "https://cnjmesh.me")
            d = json.loads(r.read())
            self.assertRegex(d["generated"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")
            self.assertIs(d["services"]["b.cnjmesh.me"]["up"], True)
            with self.assertRaises(urllib.error.HTTPError):
                urllib.request.urlopen(base + "/etc/passwd")
        finally:
            srv.shutdown()


class ProbeTests(unittest.TestCase):
    def test_http_error_and_exception(self):
        def err(req, timeout): raise urllib.error.HTTPError(req.full_url, 530, "x", {}, None)
        self.assertEqual(sc.probe("https://x", 1, err), (False, 530))
        def boom(req, timeout): raise TimeoutError()
        self.assertEqual(sc.probe("https://x", 1, boom), (False, "TimeoutError"))


if __name__ == "__main__":
    unittest.main()
