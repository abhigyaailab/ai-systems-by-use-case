"""Chapter 38: test the judge before you trust its scores."""


def report(people, judge):
    """Both are lists of True (good) or False (bad) for the same answers."""
    if len(people) != len(judge) or not people:
        raise ValueError("need the same answers, marked by both")
    n = len(people)
    agree = sum(p == j for p, j in zip(people, judge)) / n
    yes_p, yes_j = sum(people) / n, sum(judge) / n
    chance = yes_p * yes_j + (1 - yes_p) * (1 - yes_j)
    good = [j for p, j in zip(people, judge) if p]
    bad = [j for p, j in zip(people, judge) if not p]
    return {"agreement": agree,
            "kappa": (agree - chance) / (1 - chance) if chance < 1 else 0.0,
            "good kept": sum(good) / len(good) if good else None,
            "bad caught": 1 - sum(bad) / len(bad) if bad else None}


def true_rate(judged_good, good_kept, bad_caught):
    """Correct a judge's pass rate for the errors we know it makes."""
    power = good_kept + bad_caught - 1
    if power <= 0:
        raise ValueError("this judge is no better than guessing")
    return min(1.0, max(0.0, (judged_good + bad_caught - 1) / power))


def compare_fairly(judge, question, a, b):
    """Ask twice with the order swapped. Count a win only if both agree."""
    first, second = judge(question, a, b), judge(question, b, a)
    if first == "first" and second == "second":
        return "a"
    if first == "second" and second == "first":
        return "b"
    return "tie"


if __name__ == "__main__":
    people = [True] * 95 + [False] * 5
    print("always says good:", report(people, [True] * 100))
    people = [True] * 80 + [False] * 20
    judge = [True] * 76 + [False] * 4 + [False] * 14 + [True] * 6
    r = report(people, judge)
    print({k: round(v, 3) for k, v in r.items()})
    print("judge says 90% good, likely", round(true_rate(.90, r["good kept"], r["bad caught"]), 3))
    print(compare_fairly(lambda q, x, y: "first", "q", "A", "B"))
