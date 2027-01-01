"""Chapters 1 to 9."""
import random
import unittest

from chapters import ch01_model_call as c1, ch02_cost as c2, ch03_evaluation as c3
from chapters import ch04_help_desk as c4, ch05_policy_search as c5, ch06_invoices as c6
from chapters import ch07_ask_database as c7, ch08_multilingual as c8, ch09_research as c9


class Basics(unittest.TestCase):
    def test_temperature(self):
        s = {"a": 2.0, "b": 1.0}
        self.assertGreater(c1.probabilities(s, .5)["a"], c1.probabilities(s, 2)["a"])
        self.assertAlmostEqual(sum(c1.probabilities(s, 1).values()), 1)
        self.assertIn(c1.pick(s, 1, random.Random(1)), s)
        self.assertRaises(ValueError, c1.probabilities, s, 0)

    def test_cost(self):
        p = c2.Price(2, 10, .2)
        self.assertAlmostEqual(c2.cost_per_task(c2.Task(3, 3000, 300), p), .027)
        self.assertAlmostEqual(c2.cost_per_task(c2.Task(3, 3000, 300, .7), p), .01566)
        self.assertAlmostEqual(c2.cost_per_success(c2.Task(3, 3000, 300), p, .5), .054)

    def test_scores(self):
        low, high = c3.score_range(190, 200)
        self.assertAlmostEqual(low, .910, 3)
        self.assertAlmostEqual(high, .973, 3)
        self.assertEqual(c3.compare([1, 0], [1, 0]), (0, 0, 1.0))
        self.assertAlmostEqual(c3.compare([0] * 10, [1] * 10)[2], 2 / 1024)


class Answers(unittest.TestCase):
    def test_help_desk(self):
        pages = {"r": "Return items within 30 days."}
        ok = {"answer": "x", "page": "r", "quote": "Within  30 days"}
        self.assertEqual(c4.check_answer(ok, pages)["action"], "reply")
        for bad in ({"quote": "within 60 days"}, {"page": "none"}, {"quote": ""}, {"quote": None}):
            self.assertEqual(c4.check_answer({**ok, **bad}, pages)["action"], "hand_over")

    def test_search_permissions(self):
        for q in ("salary bands", "bonus", "leave"):
            self.assertNotIn("salary-bands", c5.search(q, c5.PAGES, ["staff"], 10))
        self.assertEqual(c5.search("salary bands", c5.PAGES, ["hr"])[0], "salary-bands")
        self.assertEqual(c5.search("leave", c5.PAGES, []), [])

    def test_search_recall(self):
        q = [("earned leave days", "leave"), ("reimbursment of travell", "travel")]
        self.assertEqual(c5.recall_at(1, q, c5.PAGES, ["staff"]), 1)

    def test_invoice(self):
        good = {"supplier": "N", "number": "1", "bank_account": "X", "tax": 1, "total": 21,
                "lines": [{"quantity": 2, "unit_price": 10, "amount": 20}]}
        self.assertEqual(c6.check_invoice(good, {"N": "X"}, set()), [])
        self.assertEqual(c6.check_invoice(good, {"N": "Y"}, {("N", "1")}),
                         ["bank account changed", "already received"])

    def test_sql(self):
        db = c7.open_for(c7.demo_source(), "amara")
        self.assertEqual(c7.ask(db, "SELECT sum(amount) FROM my_orders")["rows"], [(10000,)])
        for sql in ("DELETE FROM my_orders", "SELECT * FROM orders", "PRAGMA table_info(my_orders)",
                    "ATTACH 'x' AS y", "SELECT load_extension('x')", "SELECT 1; SELECT 2",
                    "WITH RECURSIVE c(x) AS (SELECT 1 UNION ALL SELECT x+1 FROM c) SELECT max(x) FROM c"):
            self.assertIn("error", c7.ask(db, sql, seconds=.2), sql)
        self.assertTrue(c7.ask(db, "SELECT * FROM my_orders", max_rows=1)["cut_short"])

    def test_languages(self):
        self.assertEqual(c8.digits("١٢٣"), "123")
        self.assertEqual(c8.clean("ＡＢＣ  1"), "abc 1")
        data = [("en", True)] * 50 + [("ar", False)] * 30 + [("fr", False)] * 2
        self.assertEqual((c8.weakest(data)[0], c8.weakest(data)[2]), ("ar", ["fr"]))

    def test_research(self):
        src = {"a": {"origin": "x", "text": "up 12%"}, "b": {"origin": "y", "text": "up 12%"}}
        claim = {"text": "c", "needs": 2, "support": [("a", "up 12%"), ("b", "up 12%")]}
        self.assertEqual(c9.review([claim], src), (["c"], []))
        src["b"]["origin"] = "x"
        self.assertEqual(c9.review([claim], src), ([], ["c"]))
        self.assertFalse(c9.should_continue([3, 0, 0], 3))


if __name__ == "__main__":
    unittest.main()
