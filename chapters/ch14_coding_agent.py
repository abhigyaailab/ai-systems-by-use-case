"""Chapter 14: decide whether a coding agent's change may be reviewed.

Run the tests in a throwaway machine with no secrets and no network.
This file does NOT provide that machine. It checks what comes out of it.
"""
from pathlib import PurePosixPath

PROTECTED = (".github", "tests", "deploy")


def check_change(files, allowed, max_lines, old_tests, new_tests):
    """files = {path: changed lines}; tests = {name: passed}."""
    problems = []
    for path in files:
        p = PurePosixPath(path)
        if p.is_absolute() or ".." in p.parts:
            problems.append(f"unsafe path: {path}")
        elif p.parts[0] in PROTECTED:
            problems.append(f"protected file: {path}")
        elif p.parts[0] not in allowed:
            problems.append(f"outside the task: {path}")
    if sum(files.values()) > max_lines:
        problems.append("change is too large to review")
    for name, passed in old_tests.items():
        if name not in new_tests:
            problems.append(f"test disappeared: {name}")
        elif passed and not new_tests[name]:
            problems.append(f"test broke: {name}")
    if not any(new_tests.get(n) and not old_tests.get(n) for n in new_tests):
        problems.append("no test shows the bug is fixed")
    return problems


if __name__ == "__main__":
    before = {"adds": True, "rounds": False}
    print(check_change({"shop/tax.py": 6}, {"shop"}, 200, before, {"adds": True, "rounds": True}))
    print(check_change({"tests/test_tax.py": 3}, {"shop"}, 200, before, {"adds": True}))
