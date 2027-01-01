"""Chapter 36: find the risks that have no test."""


def rank(risks):
    """risks = {name: (likelihood 1-5, harm 1-5)}. Worst first; harm breaks ties."""
    return sorted(risks, key=lambda r: (-risks[r][0] * risks[r][1], -risks[r][1], r))


def untested(risks, tests):
    """tests = [{"name", "covers": [risk, ...]}]. Uncovered risks, worst first."""
    covered = {r for t in tests for r in t["covers"]}
    unknown = covered - set(risks)
    if unknown:
        raise ValueError(f"tests cover risks that are not listed: {sorted(unknown)}")
    return [r for r in rank(risks) if r not in covered]


if __name__ == "__main__":
    risks = {"refund paid twice": (2, 5), "wrong tone": (4, 1),
             "other customer's order shown": (2, 5), "wrong return period": (3, 3)}
    tests = [{"name": "lost bank reply", "covers": ["refund paid twice"]},
             {"name": "policy questions", "covers": ["wrong return period"]}]
    print(rank(risks))
    print("no test yet:", untested(risks, tests))
