"""Chapter 39: check what an agent did, and break its tools on purpose."""


def check_path(calls, must=(), never=(), before=(), max_calls=10):
    """calls = [tool names in order]; before = [(earlier, later)]."""
    problems = [f"missing: {t}" for t in must if t not in calls]
    problems += [f"forbidden: {t}" for t in never if t in calls]
    for first, later in before:
        if later in calls and first not in calls[:calls.index(later)]:
            problems.append(f"{later} came before {first}")
    if len(calls) > max_calls:
        problems.append(f"{len(calls)} calls, limit {max_calls}")
    return problems


def faulty(tool, script):
    """Wrap a tool so that each call follows the script: ok, error, lost or empty."""
    steps = iter(script)

    def wrapped(**args):
        kind = next(steps, "ok")
        if kind == "error":
            raise RuntimeError("service unavailable")
        result = tool(**args)
        if kind == "lost":      # the work was done, but the reply never arrived
            raise TimeoutError("no reply")
        return None if kind == "empty" else result
    return wrapped


def reliability(runs, k):
    """runs = {task: [passed, ...]}. Average pass rate, and the chance of k passes in a row."""
    rates = [sum(r) / len(r) for r in runs.values()]
    return sum(rates) / len(rates), sum(r ** k for r in rates) / len(rates)


if __name__ == "__main__":
    print(check_path(["refund", "find_order"], must=["find_order"], never=["delete_order"],
                     before=[("find_order", "refund")]))
    paid = []
    pay = faulty(lambda amount: paid.append(amount) or "paid", ["lost"])
    try:
        pay(amount=40)
    except TimeoutError:
        print("no reply, but money moved:", paid)
    print("once %.2f, three in a row %.2f" % reliability({"a": [1] * 8 + [0] * 2, "b": [1] * 10}, 3))
