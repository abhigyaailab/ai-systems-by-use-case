"""Chapter 37: check a test set for holes and for leaks."""
import re
from collections import Counter
from itertools import product


def holes(cases, dimensions, minimum):
    """Which combinations have fewer than `minimum` cases?"""
    names = list(dimensions)
    have = Counter(tuple(c[n] for n in names) for c in cases)
    return {combo: have[combo] for combo in product(*dimensions.values()) if have[combo] < minimum}


def pairs(text):
    w = re.findall(r"\w+", text.lower())
    return set(zip(w, w[1:])) or set(w)


def leaks(prompt_examples, test_inputs, limit=0.6):
    """Test inputs that are nearly the same as an example in the prompt or training data."""
    found = []
    for t in test_inputs:
        for e in prompt_examples:
            a, b = pairs(t), pairs(e)
            if a | b and len(a & b) / len(a | b) >= limit:
                found.append((t, e))
                break
    return found


if __name__ == "__main__":
    cases = [{"language": "en", "kind": "answer"}] * 5 + [{"language": "es", "kind": "answer"}] * 3 \
        + [{"language": "en", "kind": "no answer"}] * 2
    print(holes(cases, {"language": ["en", "es"], "kind": ["answer", "no answer"]}, 3))
    print(leaks(["How long do I have to return shoes?"],
                ["how long do I have to return boots", "Where is my order?"]))
