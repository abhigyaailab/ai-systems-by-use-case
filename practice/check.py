"""Check your answers.

    python -m practice.check              all exercises
    python -m practice.check ex04         one exercise
    python -m practice.check --solutions  check the given solutions
"""
import importlib
import sys

# exercise: (function, [(arguments, expected)])
CASES = {
    "ex01_history_cost": ("history_tokens", [((1, 500), 0), ((2, 500), 500), ((10, 500), 22500)]),
    "ex02_launch_gate": ("launch_ok", [((18, 20, .9), False), ((180, 200, .9), False), ((960, 1000, .9), True)]),
    "ex03_numbers_in_quote": ("numbers_supported", [
        (("You have 30 days.", "within 30 days"), True), (("You have 30 days.", "within 130 days"), False),
        (("Yes, you can.", "within 30 days"), True), (("It costs 4.50", "price 4.50 or 5"), True)]),
    "ex04_join_rankings": ("fuse", [(([["a", "b"], ["b", "c"]],), ["b", "a", "c"]), (([["x"], ["a"]],), ["a", "x"])]),
    "ex05_refund_status": ("next_status", [(("paying", None), "paying"), (("paying", "declined"), "failed"),
                                           (("paying", "paid"), "paid"), (("paid", "declined"), "paid")]),
    "ex06_latest_event": ("latest", [(([{"thing": "lamp", "version": 2, "value": 3},
                                        {"thing": "lamp", "version": 1, "value": 12},
                                        {"thing": "cup", "version": 1, "value": 5}],), {"lamp": 3, "cup": 5})]),
    "ex07_retry_wait": ("wait_seconds", [((1, 1, 30, 1.0), 1), ((3, 1, 30, .5), 2), ((9, 1, 30, 1.0), 30),
                                         ((1, 1, 30, .5, 10), 10)]),
    "ex08_hold_money": ("accept", [((100, [("a", 60), ("b", 60), ("c", 40)]), ["a", "c"]), ((0, [("a", 1)]), [])]),
    "ex09_bad_caught": ("bad_caught", [(([True, False, False], [True, False, True]), .5), (([True], [True]), None)]),
    "ex10_approval_first": ("approved_first", [((["approve", "pay"],), True), ((["pay", "approve"],), False),
                                               ((["approve", "pay", "pay"],), False), (([],), True)]),
}


def check(name, folder):
    function, cases = CASES[name]
    answer = getattr(importlib.import_module(f"{folder}.{name}"), function)
    for arguments, expected in cases:
        try:
            got = answer(*arguments)
        except NotImplementedError:
            return "not started"
        except Exception as error:
            return f"{function}{arguments} raised {type(error).__name__}: {error}"
        if got != expected:
            return f"{function}{arguments} gave {got!r}, expected {expected!r}"
    return "correct"


def main(arguments):
    folder = "practice.solutions" if "--solutions" in arguments else "practice"
    wanted = [a for a in arguments if not a.startswith("--")]
    names = [n for n in CASES if not wanted or any(n.startswith(w) for w in wanted)]
    results = {n: check(n, folder) for n in names}
    for name, result in results.items():
        print(f"{name:24}{result}")
    return 0 if results and all(r == "correct" for r in results.values()) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
