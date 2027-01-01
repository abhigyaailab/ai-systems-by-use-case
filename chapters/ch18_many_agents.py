"""Chapter 18: what splitting work between agents does to cost, time and success."""


def chain(success_rates):
    """Every agent must succeed, and failures are independent."""
    result = 1.0
    for rate in success_rates:
        result *= rate
    return result


def plan(jobs, parallel, shared_tokens, merge_tokens, merge_seconds):
    """jobs = [(tokens, seconds)]. Each separate agent reads the shared context again."""
    tokens = sum(t for t, _ in jobs) + shared_tokens * (len(jobs) if parallel else 1)
    seconds = max(s for _, s in jobs) if parallel else sum(s for _, s in jobs)
    if parallel:
        tokens, seconds = tokens + merge_tokens, seconds + merge_seconds
    return tokens, seconds


if __name__ == "__main__":
    print(f"five agents at 95% each: {chain([0.95] * 5):.0%}")
    jobs = [(4000, 20)] * 5
    print("one agent:  ", plan(jobs, False, 6000, 3000, 8))
    print("five agents:", plan(jobs, True, 6000, 3000, 8))
