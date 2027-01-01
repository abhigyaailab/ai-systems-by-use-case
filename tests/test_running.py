"""Chapters 23 to 35."""
import sqlite3
import unittest

from chapters import ch23_traffic as c23, ch24_gpu_memory as c24, ch25_tune_or_prompt as c25
from chapters import ch26_overnight as c26, ch27_cut_the_bill as c27, ch28_finops as c28
from chapters import ch29_provider_down as c29, ch30_injection as c30, ch31_privacy as c31
from chapters import ch32_quality_alert as c32, ch33_release as c33, ch35_full_design as c35


class Scale(unittest.TestCase):
    def test_bucket(self):
        b = c23.TokenBucket(10, 100)
        self.assertEqual([b.take(100, 0), b.take(50, 1), b.take(50, 5)], [True, False, True])

    def test_fair_queue(self):
        q = c23.FairQueue(2)
        self.assertEqual([q.add("big", i, 9) for i in range(3)], [True, True, False])
        q.add("small", "s", 9), q.add("late", "x", 1)
        self.assertEqual([q.next(2) for _ in range(4)], [("big", 0), ("small", "s"), ("big", 1), None])

    def test_gpu(self):
        self.assertAlmostEqual(c24.cache_gb(32, 8, 128, 8000, 1), 1.048576)
        self.assertEqual(c24.users_that_fit(10, 20, 1), 0)

    def test_tuning(self):
        self.assertEqual(c25.break_even_tasks(6000, .027, .003, .10), 281691)
        self.assertIsNone(c25.break_even_tasks(6000, .027, .003, .95))
        train, held = c25.split([{"customer": i % 10} for i in range(100)])
        self.assertFalse({e["customer"] for e in train} & {e["customer"] for e in held})

    def test_batch(self):
        calls, db = [], sqlite3.connect(":memory:")
        def work(t):
            calls.append(t)
            if t == "bad":
                raise ValueError
            return t
        self.assertEqual(c26.Batch(db, "v1").report()["done"], 0)
        for _ in range(5):
            b = c26.Batch(db, "v1")
            b.add(["a", "bad", "a"])
            b.run(work)
        self.assertEqual(b.report(), {"done": 1, "needs a person": 1, "to do": 0})
        self.assertEqual((calls.count("a"), calls.count("bad")), (1, 3))

    def test_cache_key(self):
        base = ("t", ["g", "h"], "Hi  there", "m", "p1", "d1")
        self.assertEqual(c27.cache_key(*base), c27.cache_key("t", ["h", "g"], "hi there", "m", "p1", "d1"))
        for i, other in enumerate(("u", ["g"], "no", "n", "p2", "d2")):
            changed = list(base)
            changed[i] = other
            self.assertNotEqual(c27.cache_key(*base), c27.cache_key(*changed))

    def test_budget(self):
        b = c28.Budget({"a": 100})
        self.assertEqual([b.reserve("1", "a", 60), b.reserve("1", "a", 60), b.reserve("2", "a", 60)], [True, True, False])
        b.settle("1", 20), b.settle("1", 20)
        self.assertEqual(b.spent["a"], 20)
        self.assertFalse(b.reserve("3", "unknown", 1))
        self.assertEqual(c28.unit_cost([("x", 5, False)]), {"x": None})

    def test_breaker(self):
        b = c29.Breaker(2, 10)
        b.record(False, 0), b.record(False, 1)
        self.assertEqual([b.allow(5), b.allow(11), b.allow(11)], [False, True, False])
        b.record(False, 11)
        self.assertEqual([b.allow(12), b.allow(21)], [False, True])
        b.record(True, 21)
        self.assertTrue(b.allow(22))

    def test_untested_provider_is_skipped(self):
        p = ("B", lambda q: "x", c29.Breaker(), False)
        self.assertEqual(c29.answer("q", [p], 0)["from"], "plain page")


class Trust(unittest.TestCase):
    def test_injection(self):
        s = c30.Session()
        self.assertEqual([s.check(t) for t in ("search_files", "send_email", "read_email", "send_email")],
                         ["allow", "allow", "allow", "ask a person"])
        self.assertEqual(s.check("send_email", approved=True), "allow")
        self.assertEqual(s.check("format_disk", approved=True), "deny")

    def test_privacy(self):
        text = "a@b.co, a@b.co, +1 415 555 0100, order 12345"
        safe, found = c31.hide(text)
        self.assertEqual(safe, "[EMAIL_1], [EMAIL_1], [PHONE_2], order 12345")
        self.assertEqual(c31.show(safe, found), text)
        def broken(_):
            raise OSError
        self.assertFalse(c31.erase("u", {"a": lambda p: 0, "b": broken})[1])

    def test_alerts(self):
        self.assertTrue(c32.dropped(276, 300, 240, 300))
        self.assertFalse(c32.dropped(18, 20, 10, 20))
        self.assertFalse(c32.dropped(99000, 100000, 98500, 100000))

    def test_release(self):
        users = [f"u{i}" for i in range(2000)]
        five = {u for u in users if c33.version_for(u, .05, "s") == "new"}
        ten = {u for u in users if c33.version_for(u, .10, "s") == "new"}
        self.assertTrue(five < ten)
        old = {"tasks": 900, "success": .9, "unsafe": 0, "cost": 1, "p95": 1}
        self.assertEqual(c33.decide({**old, "tasks": 1, "unsafe": 1}, old), "roll back")
        self.assertEqual(c33.decide({**old, "success": .87}, old), "roll back")

    def test_full_design(self):
        self.assertAlmostEqual(sum(c35.daily_cost().values()), 579.8)
        self.assertAlmostEqual(c35.peak()[1], 10)


if __name__ == "__main__":
    unittest.main()
