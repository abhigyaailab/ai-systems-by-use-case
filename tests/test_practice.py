"""The given solutions must pass their own checks."""
import unittest

from practice.check import CASES, check


class Practice(unittest.TestCase):
    def test_solutions(self):
        for name in CASES:
            self.assertEqual(check(name, "practice.solutions"), "correct", name)


if __name__ == "__main__":
    unittest.main()
