"""Chapter 28: who spent the money, and stopping before it is gone. Micro-dollars."""
from collections import Counter


class Budget:
    def __init__(self, limits):
        self.limits, self.spent, self.held = limits, Counter(), {}

    def reserve(self, request_id, team, worst_case):
        """Hold the most this request could cost, before the call starts."""
        if request_id in self.held:
            return True
        holding = sum(a for t, a in self.held.values() if t == team)
        if self.spent[team] + holding + worst_case > self.limits.get(team, 0):
            return False
        self.held[request_id] = (team, worst_case)
        return True

    def settle(self, request_id, real_cost):
        """Record the real cost and release the rest. A second call changes nothing."""
        if request_id in self.held:
            team, _ = self.held.pop(request_id)
            self.spent[team] += real_cost


def unit_cost(rows):
    """rows = [(feature, cost, succeeded)]. Returns cost per SUCCESS, by feature."""
    money, wins = Counter(), Counter()
    for feature, cost, ok in rows:
        money[feature] += cost
        wins[feature] += bool(ok)
    return {f: money[f] / wins[f] if wins[f] else None for f in money}


def month_end(spent, day, days):
    return spent / day * days


if __name__ == "__main__":
    b = Budget({"support": 100})
    print(b.reserve("r1", "support", 60), b.reserve("r2", "support", 60))
    b.settle("r1", 20)
    print(b.reserve("r2", "support", 60), dict(b.spent))
    print(unit_cost([("chat", 10, True), ("chat", 10, False), ("search", 4, True)]))
    print("heading for", month_end(1800, 9, 30))
