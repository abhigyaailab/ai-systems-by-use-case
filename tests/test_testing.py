"""Chapters 36 to 40."""
import unittest

from chapters import ch36_test_plan as c36, ch37_test_data as c37, ch38_judge as c38
from chapters import ch39_agent_tests as c39, ch40_release_report as c40


class Testing(unittest.TestCase):
    def test_plan(self):
        risks = {"a": (5, 1), "b": (1, 5), "c": (3, 3)}
        self.assertEqual(c36.rank(risks), ["c", "b", "a"])
        self.assertEqual(c36.untested(risks, [{"name": "t", "covers": ["c"]}]), ["b", "a"])
        self.assertRaises(ValueError, c36.untested, risks, [{"name": "t", "covers": ["typo"]}])

    def test_data(self):
        cases = [{"l": "en"}] * 2
        self.assertEqual(c37.holes(cases, {"l": ["en", "es"]}, 1), {("es",): 0})
        self.assertEqual(len(c37.leaks(["Where is my order?"], ["where is my order", "refund please"])), 1)

    def test_judge(self):
        r = c38.report([True] * 95 + [False] * 5, [True] * 100)
        self.assertEqual((r["agreement"], round(r["kappa"], 6), r["bad caught"]), (.95, 0, 0))
        self.assertAlmostEqual(c38.true_rate(.8 * .95 + .2 * .3, .95, .7), .8)
        self.assertRaises(ValueError, c38.true_rate, .5, .5, .5)
        self.assertEqual(c38.compare_fairly(lambda q, x, y: "first", "q", "a", "b"), "tie")
        longer = lambda q, x, y: "first" if len(x) > len(y) else "second"
        self.assertEqual(c38.compare_fairly(longer, "q", "aaa", "b"), "a")

    def test_agents(self):
        self.assertEqual(c39.check_path(["find", "pay"], ["find"], ["drop"], [("find", "pay")]), [])
        self.assertEqual(len(c39.check_path(["pay", "find", "drop"], ["ask"], ["drop"], [("find", "pay")], 2)), 4)
        done = []
        tool = c39.faulty(lambda x: done.append(x) or x, ["error", "lost", "empty", "ok"])
        self.assertRaises(RuntimeError, tool, x=1)
        self.assertRaises(TimeoutError, tool, x=2)
        self.assertEqual([tool(x=3), tool(x=4), done], [None, 4, [2, 3, 4]])
        once, three = c39.reliability({"a": [1, 0]}, 3)
        self.assertEqual((once, three), (.5, .125))

    def test_report(self):
        self.assertAlmostEqual(c40.highest_hidden_rate(300), .00994, 4)
        t, n = {"en": .9}, ["leak"]
        self.assertEqual(c40.decide({"en": (960, 1000), "leak": (9, 9)}, t, n)[0], "release")
        self.assertEqual(c40.decide({"en": (46, 50), "leak": (9, 9)}, t, n)[0], "a person decides")
        for bad in ({"en": (700, 1000), "leak": (9, 9)}, {"en": (960, 1000), "leak": (8, 9)}, {"en": (960, 1000)}):
            self.assertEqual(c40.decide(bad, t, n)[0], "stop")


if __name__ == "__main__":
    unittest.main()
