"""Chapter 23: fair limits and a short queue for a traffic spike."""
from collections import deque


class TokenBucket:
    """Each customer may use `rate` model tokens a second, saving up to `size`."""
    def __init__(self, rate, size):
        self.rate, self.size, self.level, self.last = rate, size, size, 0.0

    def take(self, amount, now):
        self.level = min(self.size, self.level + (now - self.last) * self.rate)
        self.last = now
        if amount > self.level:
            return False
        self.level -= amount
        return True


class FairQueue:
    """One short line per customer, served in turn."""
    def __init__(self, per_customer):
        self.limit, self.lines = per_customer, {}

    def add(self, customer, job, deadline):
        line = self.lines.setdefault(customer, deque())
        if len(line) >= self.limit:
            return False  # tell the caller to retry later, rather than wait for ever
        line.append((job, deadline))
        return True

    def next(self, now):
        for customer in list(self.lines):
            line = self.lines.pop(customer)
            while line:
                job, deadline = line.popleft()
                if deadline > now:       # skip work nobody is waiting for any more
                    if line:
                        self.lines[customer] = line  # back of the round
                    return customer, job
        return None


def in_flight(arrivals_per_second, seconds_each):
    """Little's law: average number of requests being served at once."""
    return arrivals_per_second * seconds_each


if __name__ == "__main__":
    print("20 a second, 6 s each:", in_flight(20, 6), "at once")
    q = FairQueue(3)
    print([q.add("big", n, 30) for n in range(5)], q.add("small", "s", 30))
    print([q.next(0) for _ in range(4)])
