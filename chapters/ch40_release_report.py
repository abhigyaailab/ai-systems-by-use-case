"""Chapter 40: turn test results into a release decision."""
from chapters.ch03_evaluation import score_range


def highest_hidden_rate(tests, confidence=0.95):
    """No failures in `tests` tries. How high could the real failure rate still be?"""
    if tests <= 0:
        raise ValueError("need at least one test")
    return 1 - (1 - confidence) ** (1 / tests)


def decide(results, targets, never):
    """results = {name: (passed, total)}; targets = {name: rate}; never = names that may not fail."""
    block, unsure = [], []
    for name in never:
        passed, total = results.get(name, (0, 0))
        if total == 0:
            block.append(f"{name}: not tested")
        elif passed < total:
            block.append(f"{name}: {total - passed} failed")
    for name, target in targets.items():
        passed, total = results.get(name, (0, 0))
        if total == 0:
            block.append(f"{name}: not tested")
            continue
        low, high = score_range(passed, total)
        if high < target:
            block.append(f"{name}: below target")
        elif low < target:
            unsure.append(f"{name}: {passed / total:.0%}, could be as low as {low:.0%}")
    return ("stop" if block else "a person decides" if unsure else "release"), block + unsure


if __name__ == "__main__":
    for n in (20, 300, 3000):
        print(f"0 failures in {n}: real rate could be {highest_hidden_rate(n):.2%}")
    targets, never = {"English": .90, "Spanish": .90}, ["other customer's data"]
    print(decide({"English": (960, 1000), "Spanish": (46, 50), "other customer's data": (300, 300)}, targets, never))
    print(decide({"English": (960, 1000), "Spanish": (290, 300), "other customer's data": (299, 300)}, targets, never))
