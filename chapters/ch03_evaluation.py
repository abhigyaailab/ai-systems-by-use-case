"""Chapter 3: how sure are you about that score?"""
import math


def score_range(passed, total, z=1.96):
    """Wilson interval: where the true pass rate probably lies (95%)."""
    if total <= 0 or not 0 <= passed <= total:
        raise ValueError("need 0 <= passed <= total and total > 0")
    p = passed / total
    middle = (p + z * z / (2 * total)) / (1 + z * z / total)
    half = z * math.sqrt(p * (1 - p) / total + z * z / (4 * total ** 2)) / (1 + z * z / total)
    return middle - half, middle + half


def compare(old, new):
    """Compare two versions on the SAME examples.

    Returns (fixed, broken, p). A small p means luck is an unlikely explanation.
    """
    if len(old) != len(new):
        raise ValueError("both versions must answer the same examples")
    fixed = sum(n and not o for o, n in zip(old, new))
    broken = sum(o and not n for o, n in zip(old, new))
    changed = fixed + broken
    if not changed:
        return 0, 0, 1.0
    tail = sum(math.comb(changed, k) for k in range(min(fixed, broken) + 1))
    return fixed, broken, min(1.0, 2 * tail / 2 ** changed)


if __name__ == "__main__":
    for passed, total in ((18, 20), (180, 200), (1800, 2000)):
        low, high = score_range(passed, total)
        print(f"{passed}/{total}: between {low:.1%} and {high:.1%}")
    print("fixed 9, broke 3, p = %.2f" % compare([0] * 9 + [1] * 3, [1] * 9 + [0] * 3)[2])
