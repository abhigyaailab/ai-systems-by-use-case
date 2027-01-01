"""Chapter 22: pick limits from the price of each mistake."""


def cost_at(limit, posts, miss_cost, wrong_removal_cost):
    """posts = [(score, is_bad)]. Remove a post when score >= limit."""
    missed = sum(bad and score < limit for score, bad in posts)
    wrong = sum(not bad and score >= limit for score, bad in posts)
    return missed * miss_cost + wrong * wrong_removal_cost


def best_limit(posts, miss_cost, wrong_removal_cost):
    limits = sorted({s for s, _ in posts}) + [1.01]
    return min(limits, key=lambda l: cost_at(l, posts, miss_cost, wrong_removal_cost))


def route(score, leave_below, remove_from):
    if leave_below > remove_from:
        raise ValueError("leave_below must not be above remove_from")
    return "leave" if score < leave_below else "remove" if score >= remove_from else "person"


if __name__ == "__main__":
    posts = [(0.1, False), (0.3, False), (0.4, True), (0.6, False), (0.8, True), (0.95, True)]
    print("spam (a miss costs 1, a wrong removal 5):", best_limit(posts, 1, 5))
    print("threats (a miss costs 50, a wrong removal 5):", best_limit(posts, 50, 5))
    print([route(s, 0.3, 0.9) for s in (0.1, 0.5, 0.95)])
