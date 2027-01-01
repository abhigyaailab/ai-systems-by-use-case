"""Chapter 33: release a new model to a few people first."""
import hashlib


def version_for(user, share, salt):
    """The same user always gets the same version, and a bigger share only adds users."""
    spot = int(hashlib.sha256(f"{salt}:{user}".encode()).hexdigest()[:8], 16) / 2 ** 32
    return "new" if spot < share else "old"


def decide(new, old, min_tasks=500):
    """new, old = {"tasks", "success", "unsafe", "cost", "p95"}"""
    if new["unsafe"] > 0:
        return "roll back"
    if new["tasks"] < min_tasks:
        return "wait"
    if new["success"] < old["success"] - 0.02:
        return "roll back"
    if new["cost"] > old["cost"] * 1.2 or new["p95"] > old["p95"] * 1.2:
        return "stop and look"
    return "increase share"


if __name__ == "__main__":
    print(sum(version_for(f"u{i}", 0.05, "june") == "new" for i in range(10_000)), "of 10,000")
    old = {"tasks": 9000, "success": .91, "unsafe": 0, "cost": .027, "p95": 6.0}
    for new in ({**old, "tasks": 120}, {**old, "cost": .040}, {**old, "unsafe": 1}, old):
        print(decide(new, old))
