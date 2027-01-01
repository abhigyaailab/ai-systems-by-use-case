"""Chapter 13: send exactly the email the person approved, once."""
import hashlib
import json


def fingerprint(draft):
    return hashlib.sha256(json.dumps(draft, sort_keys=True).encode()).hexdigest()


class Outbox:
    def __init__(self, hold_seconds=30):
        self.hold, self.items, self.sent = hold_seconds, {}, []

    def approve(self, draft, seen_fingerprint, now):
        """seen_fingerprint comes from the screen the person looked at."""
        key = fingerprint(draft)
        if key != seen_fingerprint:
            return "refused: the draft changed after you read it"
        self.items.setdefault(key, {"draft": json.loads(json.dumps(draft)),
                                    "at": now + self.hold, "state": "held"})
        return self.items[key]["state"]

    def undo(self, key):
        item = self.items.get(key)
        if item and item["state"] == "held":
            item["state"] = "cancelled"
            return True
        return False

    def tick(self, now):
        for item in self.items.values():
            if item["state"] == "held" and now >= item["at"]:
                item["state"] = "sent"
                self.sent.append(item["draft"])


if __name__ == "__main__":
    box, draft = Outbox(), {"to": ["leo@example.com"], "body": "Tuesday at 10 works."}
    seen = fingerprint(draft)
    print(box.approve({**draft, "to": ["all@example.com"]}, seen, 0))
    print(box.approve(draft, seen, 0), "undo:", box.undo(seen))
    box.tick(60)
    print("sent:", box.sent)
