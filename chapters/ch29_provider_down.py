"""Chapter 29: stop calling a provider that is down, and say what still works."""


class Breaker:
    """closed = normal, open = do not call, half-open = one trial call."""
    def __init__(self, failures=3, rest=30):
        self.limit, self.rest, self.failed, self.opened, self.trial = failures, rest, 0, None, False

    def allow(self, now):
        if self.opened is None:
            return True
        if now - self.opened >= self.rest and not self.trial:
            self.trial = True
            return True
        return False

    def record(self, ok, now):
        self.trial = False
        if ok:
            self.failed, self.opened = 0, None
        else:
            self.failed += 1
            if self.failed >= self.limit or self.opened is not None:
                self.opened = now


def answer(question, providers, now):
    """providers = [(name, call, breaker, passed_our_tests)] in order of preference."""
    for name, call, breaker, tested in providers:
        if not tested or not breaker.allow(now):
            continue
        try:
            text = call(question)
        except ConnectionError:
            breaker.record(False, now)
            continue
        breaker.record(True, now)
        return {"from": name, "text": text}
    return {"from": "plain page", "text": "Chat is down. Here are our help pages and phone number."}


if __name__ == "__main__":
    def down(_):
        raise ConnectionError

    a = ("A", down, Breaker(), True)
    b = ("B", lambda q: "Hello", Breaker(), True)
    print([answer("hi", [a, b], t)["from"] for t in range(4)], "A is open:", not a[2].allow(4))
    print(answer("hi", [a], 5))
