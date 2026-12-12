#!/usr/bin/env python3
"""Offline test: outgoing messages go to Discord only after Graywolf has sent them.

Run:  python3 test_bridge_poll.py     (finishes on its own; needs aiohttp installed, like the bridge)
"""
import importlib.util, os, sqlite3, sys, types, unittest

sys.modules.setdefault("aiohttp", types.ModuleType("aiohttp"))  # the bridge imports it; these tests do not need it

spec = importlib.util.spec_from_file_location("bridge", os.path.join(os.path.dirname(os.path.abspath(__file__)), "graywolf-discord-bridge.py"))
b = importlib.util.module_from_spec(spec); spec.loader.exec_module(b)

# Column order copied from the live Graywolf database (Nov 8 2026, `SELECT *` header).
COLS = ("id direction our_call peer_call from_call to_call text msg_id created_at updated_at received_at sent_at "
        "acked_at ack_state source channel path via raw_tnc2 unread attempts next_retry_at failure_reason reply_ack_id "
        "is_ack is_rej is_bulletin is_nws prefer_is deleted_at thread_kind thread_key received_by_call kind "
        "invite_tactical invite_accepted_at").split()
SCHEMA = "CREATE TABLE messages (id INTEGER PRIMARY KEY, " + ", ".join(
    c + (" INTEGER DEFAULT 0" if c in ("is_ack", "is_rej") else "") for c in COLS[1:]) + ")"

class Poll(unittest.TestCase):
    def setUp(self):
        self.c = sqlite3.connect(":memory:"); self.c.row_factory = sqlite3.Row; self.c.execute(SCHEMA)

    def add(self, direction, sent_at=None, **kw):
        cur = self.c.execute("INSERT INTO messages (direction, from_call, to_call, text, sent_at, source, path, is_ack) VALUES (?,?,?,?,?,?,?,?)",
                             (direction, "K2GIA-1", "K2GIA-7", "Test to K2GIA-7", sent_at, kw.get("source", ""), "", kw.get("is_ack", 0)))
        return cur.lastrowid

    def test_outgoing_waits_for_sent_at_then_posts_once(self):
        mid = self.add("out")
        ready, last, pending = b.select_ready(self.c, 0, {})
        self.assertEqual(ready, []); self.assertIn(mid, pending)       # queued, not sent: nothing posted
        ready, last, pending = b.select_ready(self.c, last, pending)
        self.assertEqual(ready, [])                                    # still waiting
        self.c.execute("UPDATE messages SET sent_at='2026-11-08 23:18:04' WHERE id=?", (mid,))
        ready, last, pending = b.select_ready(self.c, last, pending)
        self.assertEqual([r["id"] for r in ready], [mid]); self.assertEqual(pending, {})
        ready, last, pending = b.select_ready(self.c, last, pending)
        self.assertEqual(ready, [])                                    # never posted twice

    def test_outgoing_already_sent_posts_immediately(self):
        mid = self.add("out", sent_at="2026-11-08 23:18:04")
        ready, _, pending = b.select_ready(self.c, 0, {})
        self.assertEqual([r["id"] for r in ready], [mid]); self.assertEqual(pending, {})

    def test_incoming_posts_immediately_and_in_id_order(self):
        a = self.add("in", source="rf"); o = self.add("out"); c = self.add("in", source="is")
        ready, last, pending = b.select_ready(self.c, 0, {})
        self.assertEqual([r["id"] for r in ready], [a, c]); self.assertIn(o, pending); self.assertEqual(last, c)

    def test_acks_are_ignored(self):
        self.add("out", is_ack=1)
        ready, _, pending = b.select_ready(self.c, 0, {})
        self.assertEqual(ready, []); self.assertEqual(pending, {})

    def test_never_sent_message_is_dropped_after_an_hour(self):
        mid = self.add("out")
        old = {mid: b.time.time() - b.PENDING_OUT_MAX_AGE - 5}
        ready, _, pending = b.select_ready(self.c, mid, old)
        self.assertEqual(ready, []); self.assertEqual(pending, {})

    def test_discord_text_is_built_from_the_right_columns(self):
        mid = self.add("out", sent_at="2026-11-08 23:18:04")
        row = self.c.execute("SELECT * FROM messages WHERE id=?", (mid,)).fetchone()
        payload, channel = b.format_db_message(row)
        self.assertEqual(channel, "rf")
        self.assertIn("From: K2GIA-1", payload["content"])
        self.assertIn("To: K2GIA-7", payload["content"])
        self.assertIn("Test to K2GIA-7", payload["content"])


class Mirrors(unittest.TestCase):
    """run_bridge sends each post to its own channel and to every extra webhook that is set, and to nothing else."""

    RF_LINE = 'msg="aprs packet" type=message source=W1AW-1 dest=K2GIA-1 path="[KB2XYZ-1*]" comment="hello from rf" text="hello from rf" to=K2GIA-1'
    IS_LINE = 'msg="aprs packet" type=message source=W1AW-2 dest=K2GIA-1 path="[TCPIP*,qAC,T2TEST]" comment="hello from net" text="hello from net" to=K2GIA-1'

    def run_with(self, **hooks):
        import asyncio
        posts = []
        class FakePoster:
            def __init__(self, url, name, silent=False): self.url, self.name, self.silent = url, name, silent
            async def post(self, session, payload): posts.append((self.name, payload["content"])); return True
        class FakeSession:
            async def __aenter__(self): return self
            async def __aexit__(self, *a): return False
        class FakeAiohttp:
            ClientSession = FakeSession
        saved = {k: getattr(b, k) for k in ("WebhookPoster", "tail_journal", "poll_db", "aiohttp",
                 "DISCORD_WEBHOOK_RF", "DISCORD_WEBHOOK_INTERNET", "DISCORD_WEBHOOK_RF_MESHCORE",
                 "DISCORD_WEBHOOK_INTERNET_MESHCORE", "DISCORD_WEBHOOK_RF_NJAPRS", "DISCORD_WEBHOOK_INTERNET_NJAPRS")}
        async def fake_tail(q):
            await q.put(self.RF_LINE); await q.put(self.IS_LINE)
        async def fake_poll(q): pass
        try:
            b.WebhookPoster, b.tail_journal, b.poll_db, b.aiohttp = FakePoster, fake_tail, fake_poll, FakeAiohttp
            for k in ("DISCORD_WEBHOOK_RF_MESHCORE", "DISCORD_WEBHOOK_INTERNET_MESHCORE", "DISCORD_WEBHOOK_RF_NJAPRS", "DISCORD_WEBHOOK_INTERNET_NJAPRS"):
                setattr(b, k, hooks.get(k, ""))
            b.DISCORD_WEBHOOK_RF, b.DISCORD_WEBHOOK_INTERNET = "rf-url", "is-url"
            async def go():
                task = asyncio.ensure_future(b.run_bridge())
                await asyncio.sleep(0.2)
                others = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]
                for t in others: t.cancel()
                await asyncio.gather(*others, return_exceptions=True)
            loop = asyncio.new_event_loop()
            try: loop.run_until_complete(go())
            finally: loop.close()
        finally:
            for k, v in saved.items(): setattr(b, k, v)
        return sorted((n, "rf" if "hello from rf" in c else "net") for n, c in posts)

    def test_no_extra_webhooks_posts_only_to_the_two_main_channels(self):
        self.assertEqual(self.run_with(), [("aprs-internet-nj", "net"), ("aprs-rf-nj", "rf")])

    def test_njaprs_pair_gets_a_copy_of_each_kind_in_its_own_channel(self):
        got = self.run_with(DISCORD_WEBHOOK_RF_NJAPRS="x", DISCORD_WEBHOOK_INTERNET_NJAPRS="y")
        self.assertEqual(got, [("aprs-internet-nj", "net"), ("aprs-internet-njaprs", "net"), ("aprs-rf-nj", "rf"), ("aprs-rf-njaprs", "rf")])

    def test_meshcore_and_njaprs_together_and_one_sided(self):
        got = self.run_with(DISCORD_WEBHOOK_RF_MESHCORE="a", DISCORD_WEBHOOK_INTERNET_MESHCORE="b", DISCORD_WEBHOOK_RF_NJAPRS="c")
        self.assertEqual(got, [("aprs-internet-nj", "net"), ("aprs-internet-nj-mc", "net"), ("aprs-rf-nj", "rf"),
                               ("aprs-rf-nj-mc", "rf"), ("aprs-rf-njaprs", "rf")])



class DedupeKey(unittest.TestCase):
    """The relay's duplicate check ignores the addressee (a sender repeating one text to many
    callsigns is spam), except for a "73", which keys on the addressee too (Dec 10)."""

    def test_same_text_to_different_stations_is_one_message(self):
        self.assertEqual(b.msg_key("K2GIA-1", "NJ APRS Discord: join", "KA2CZU"),
                         b.msg_key("K2GIA-1", "NJ APRS Discord: join", "KB2KDC-1"))

    def test_73_to_different_stations_are_separate(self):
        self.assertNotEqual(b.msg_key("K2GIA-1", "73", "KA2CZU"), b.msg_key("K2GIA-1", "73", "KB2KDC-1"))
        self.assertNotEqual(b.msg_key("K2GIA-1", "73 de K2GIA", "KA2CZU"), b.msg_key("K2GIA-1", "73 de K2GIA", "W2FA-7"))

    def test_73_retry_to_the_same_station_still_collapses(self):
        self.assertEqual(b.msg_key("K2GIA-1", "73{12", "KA2CZU"), b.msg_key("K2GIA-1", "73{13", "ka2czu "))

    def test_long_text_starting_with_73_is_not_special(self):
        t = "73 and also here is a long invitation to join"
        self.assertEqual(b.msg_key("K2GIA-1", t, "KA2CZU"), b.msg_key("K2GIA-1", t, "W2FA-7"))

class GatedTag(unittest.TestCase):
    """Dec 12: internet messages an iGate put on 2 m get a 'gated from internet' tag."""
    def setUp(self):
        self.c = sqlite3.connect(":memory:"); self.c.row_factory = sqlite3.Row; self.c.execute(SCHEMA)

    def row(self, source="rf", path="KB2EAR-1* WIDE2", raw="", via=""):
        self.c.execute("INSERT INTO messages (direction, from_call, to_call, text, source, path, via, raw_tnc2) VALUES (?,?,?,?,?,?,?,?)",
                       ("in", "WP4NVX", "KP4LB-7", "Nitido mi hermano", source, path, via, raw))
        return self.c.execute("SELECT * FROM messages ORDER BY id DESC LIMIT 1").fetchone()

    def test_third_party_raw_gets_tag(self):
        r = self.row(raw="KB2EAR-1>APRS,WIDE2-1:}WP4NVX>APRS,TCPIP,KB2EAR-1*::KP4LB-7 :Nitido mi hermano")
        payload, ch = b.format_db_message(r)
        self.assertEqual(ch, "rf"); self.assertIn("gated from internet", payload["content"])

    def test_plain_rf_message_has_no_tag(self):
        r = self.row(raw="W2ZQ>APRS,WIDE1-1:KD3ABC>APRS::K2GIA-1 :hello")
        payload, ch = b.format_db_message(r)
        self.assertNotIn("gated", payload["content"])

    def test_missing_raw_has_no_tag(self):
        payload, ch = b.format_db_message(self.row())
        self.assertNotIn("gated", payload["content"])

    def test_internet_channel_post_has_no_tag(self):
        r = self.row(source="is", path="", raw="x>APRS,TCPIP*:y")
        payload, ch = b.format_db_message(r)
        self.assertEqual(ch, "internet"); self.assertNotIn("gated", payload["content"])

    def test_journal_third_party_on_rf_gets_tag(self):
        f = {"type": "third-party", "source": "KB2EAR-1", "dest": "APRS", "path": "KB2EAR-1* WIDE2",
             "comment": "WP4NVX>APRS,TCPIP,KB2EAR-1*::KP4LB-7 :Desde El Coqui, Salinas PR"}
        out = b.format_message(f, "rf")["content"]
        self.assertIn("gated from internet", out); self.assertIn("From: WP4NVX", out)

    def test_plain_message_on_rf_has_no_tag(self):
        f = {"type": "message", "source": "KD3ABC", "dest": "K2GIA-1", "path": "W2ZQ*", "comment": "hello there"}
        self.assertNotIn("gated", b.format_message(f, "rf")["content"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
