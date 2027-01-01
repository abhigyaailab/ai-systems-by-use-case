"""Chapter 27: caching and routing, without serving one person's answer to another."""
import hashlib
import json


def cache_key(tenant, groups, question, model, prompt_version, data_version):
    """Everything that can change the answer, or who may see it, is in the key."""
    parts = [tenant, sorted(groups), " ".join(question.lower().split()),
             model, prompt_version, data_version]
    return hashlib.sha256(json.dumps(parts).encode()).hexdigest()


def cascade_cost(small, big, escalate_rate):
    """The small model tries every task. Some go on to the big one."""
    return small + escalate_rate * big


def bridge(start, steps):
    """steps = [(name, share saved of what is LEFT)]. Savings multiply, not add."""
    left, rows = start, []
    for name, saved in steps:
        left *= 1 - saved
        rows.append((name, round(left, 4)))
    return rows


if __name__ == "__main__":
    print(cascade_cost(0.003, 0.027, 0.2))
    for row in bridge(108.0, [("shorter prompt", .15), ("prompt cache", .25), ("routing", .30)]):
        print(row)
