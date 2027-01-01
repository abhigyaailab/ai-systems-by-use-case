"""Chapter 1: why the same question can get different answers."""
import math
import random


def probabilities(scores, temperature):
    """Turn a model's raw scores into chances. Lower temperature = less variety."""
    if temperature <= 0:
        raise ValueError("temperature must be above 0")
    biggest = max(scores.values())
    weights = {w: math.exp((s - biggest) / temperature) for w, s in scores.items()}
    total = sum(weights.values())
    return {w: v / total for w, v in weights.items()}


def pick(scores, temperature, rng):
    chances = probabilities(scores, temperature)
    return rng.choices(list(chances), list(chances.values()))[0]


if __name__ == "__main__":
    scores = {"Paris": 5.0, "Lyon": 3.0, "London": 1.0}
    for t in (0.2, 1.0, 2.0):
        print(t, {w: round(p, 3) for w, p in probabilities(scores, t).items()})
