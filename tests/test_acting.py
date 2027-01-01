"""Chapters 10 to 22."""
import sqlite3
import unittest

from chapters import ch10_agent_loop as c10, ch12_memory as c12, ch13_email_calendar as c13
from chapters import ch14_coding_agent as c14, ch15_browser_agent as c15, ch16_long_claim as c16
from chapters import ch17_events as c17, ch18_many_agents as c18, ch19_tool_gateway as c19
from chapters import ch20_voice as c20, ch21_meeting_notes as c21, ch22_moderation as c22
from chapters.ch11_refund_agent import FakeBank, Proposal, demo_desk


class Loop(unittest.TestCase):
    def test_limits(self):
        n = iter(range(99))
        busy = lambda h: {"tool": "t", "args": {"x": next(n)}, "tokens": 100}
        self.assertEqual(c10.run("g", busy, {"t": lambda x: x})["stopped"], "step limit")
        self.assertEqual(c10.run("g", busy, {"t": lambda x: x}, max_tokens=150)["stopped"], "token limit")

    def test_polling_is_not_stuck(self):
        n = iter(range(99))
        poll = lambda h: {"answer": "ok", "tokens": 1} if h[-1][1] == 4 else {"tool": "t", "args": {}, "tokens": 1}
        self.assertEqual(c10.run("g", poll, {"t": lambda: next(n)})["answer"], "ok")


class Refunds(unittest.TestCase):
    def setUp(self):
        self.bank = FakeBank()
        self.desk = demo_desk(self.bank)

    def ask(self, rid="q1", order="A1", amount=40_00, who="amara", today=103):
        return self.desk.handle(rid, who, today, Proposal(order, amount))

    def test_lost_reply_pays_once(self):
        self.bank.lose_replies = 1
        self.assertEqual(self.ask(), "paying")
        self.assertIn("refused", self.ask(rid="q2"))
        self.assertEqual([self.ask(), self.ask()], ["paid", "paid"])
        self.assertEqual(list(self.bank.done.values()), [40_00])

    def test_refusals(self):
        self.assertEqual(self.ask(who="leo"), self.ask(order="none"))
        for i, a in enumerate((0, -5, 40_01, 1.5, True, "9")):
            self.assertIn("refused", self.ask(rid=f"b{i}", amount=a))
        self.assertIn("refused", self.ask(today=108))
        self.assertIn("refused", self.ask(today=99))

    def test_reused_id(self):
        self.ask(amount=10_00)
        self.assertIn("refused", self.ask(amount=20_00))

    def test_splitting(self):
        self.assertEqual(self.ask("s1", "A2", 90_00), "paid")
        self.assertEqual(self.ask("s2", "A2", 90_00), "waiting")

    def test_approval(self):
        self.assertEqual(self.ask("q4", "A2", 250_00), "waiting")
        self.assertEqual(self.bank.done, {})
        self.assertEqual(self.desk.decide("q4", "kenji", True), "paid")
        self.assertIn("refused", self.desk.decide("q4", "kenji", True))

    def test_rejection_frees_money(self):
        self.ask("q4", "A2", 250_00)
        self.desk.decide("q4", "kenji", False)
        self.assertEqual(self.ask("q5", "A2", 50_00), "paid")


class Agents(unittest.TestCase):
    def test_memory(self):
        m = c12.Memory()
        self.assertTrue(m.save("a", "level", "one", "user", 0))
        m.save("a", "level", "two", "user", 5)
        self.assertEqual(m.recall("a", 6), {"level": "two"})
        self.assertEqual(m.recall("b", 6), {})
        self.assertFalse(m.save("a", "health", "x", "user", 0))
        self.assertEqual((m.forget("a"), m.recall("a", 6)), (1, {}))

    def test_outbox(self):
        box, d = c13.Outbox(30), {"to": ["a"], "body": "b"}
        f = c13.fingerprint(d)
        self.assertIn("refused", box.approve({**d, "body": "c"}, f, 0))
        box.approve(d, f, 0), box.approve(d, f, 1)
        d["body"] = "changed later"
        for t in (29, 30, 90):
            box.tick(t)
        self.assertEqual(box.sent, [{"to": ["a"], "body": "b"}])
        self.assertFalse(box.undo(f))

    def test_code_change(self):
        old, new = {"a": True, "b": False}, {"a": True, "b": True}
        self.assertEqual(c14.check_change({"shop/x.py": 3}, {"shop"}, 50, old, new), [])
        for path in ("../x", "/etc/x", ".github/x", "other/x"):
            self.assertTrue(c14.check_change({path: 1}, {"shop"}, 50, old, new))
        self.assertIn("test broke: a", c14.check_change({"shop/x": 1}, {"shop"}, 50, old, {"a": False, "b": True}))

    def test_browser(self):
        a = {"kind": "click", "label": "Pay now", "url": "https://s.test/", "page_seen": 1}
        self.assertTrue(c15.gate(a, {"s.test"}, 1).startswith("ask"))
        self.assertTrue(c15.gate({**a, "url": "http://s.test"}, {"s.test"}, 1).startswith("stop"))
        self.assertTrue(c15.gate({**a, "kind": "type", "secret": True}, {"s.test"}, 1).startswith("stop"))

    def test_flow(self):
        db, log = sqlite3.connect(":memory:"), []
        c16.process(c16.Flow(db), "c", log)
        c16.Flow(db).answer("c", "survey", {"approved": True, "limit": 5})
        c16.Flow(db).answer("c", "survey", {"approved": False, "limit": 0})
        self.assertEqual([c16.process(c16.Flow(db), "c", log) for _ in "12"], ["paid 5"] * 2)
        self.assertEqual(log, ["read documents", "pay"])

    def test_events(self):
        b, e = c17.Inbox(), {"id": "1", "thing": "t", "version": 2, "caused_by": "x", "hops": 0}
        self.assertEqual([b.receive(e), b.receive(e)], ["job created", "ignored: duplicate"])
        self.assertEqual(b.receive({**e, "id": "0", "version": 1}), "ignored: old news")
        self.assertEqual(b.receive({**e, "id": "9", "hops": 3}), "ignored: loop")
        self.assertEqual(b.db.execute("SELECT COUNT(*) FROM jobs").fetchone()[0], 1)

    def test_team(self):
        self.assertAlmostEqual(c18.chain([.9, .9]), .81)
        self.assertEqual(c18.plan([(4000, 20)] * 5, True, 6000, 3000, 8), (53000, 28))

    def test_gateway(self):
        t = {"T": {"team": "a", "open": True}, "U": {"team": "b", "open": True}}
        me = {"user": "u", "team": "a", "scopes": {"tickets:read"}, "audience": "tickets-api"}
        log = []
        self.assertIn("ticket", c19.call(me, "read_ticket", {"ticket_id": "T"}, t, log))
        for who, tool, args in ((me, "read_ticket", {"ticket_id": "U"}),
                                (me, "close_ticket", {"ticket_id": "T", "reason": "r"}),
                                (me, "read_ticket", {"ticket_id": "T", "extra": 1}),
                                ({**me, "audience": "other"}, "read_ticket", {"ticket_id": "T"})):
            self.assertIn("error", c19.call(who, tool, args, t, log))
        self.assertEqual(len(log), 5)
        self.assertTrue(t["T"]["open"])


class Listening(unittest.TestCase):
    def test_voice(self):
        self.assertEqual(c20.heard(["a", "b", "c"], 300, 650), ["a", "b"])
        self.assertEqual(c20.heard(["a"], 300, 0), [])

    def test_notes(self):
        lines = c21.join([[(1, "A", "I will call Bo")], [(1, "A", "I will call Bo")]])
        self.assertEqual(len(lines), 1)
        a = {"task": "call", "owner": "Cy", "due": "Monday", "quote": "call Bo", "at": 1}
        self.assertEqual(c21.check_actions([a], lines)[0][0], {"task": "call", "owner": None, "due": None, "at": 1})
        self.assertEqual(c21.check_actions([{**a, "quote": "call Di"}], lines), ([], ["call"]))

    def test_moderation(self):
        posts = [(.4, True), (.6, False), (.8, True)]
        self.assertEqual((c22.best_limit(posts, 1, 5), c22.best_limit(posts, 50, 5)), (.8, .4))
        self.assertEqual([c22.route(s, .3, .9) for s in (.2, .3, .9)], ["leave", "person", "remove"])


if __name__ == "__main__":
    unittest.main()
