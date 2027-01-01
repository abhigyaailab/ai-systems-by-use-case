"""Chapter 25: when does a small tuned model pay for itself?"""
import math


def break_even_tasks(setup_cost, big_cost, small_cost, escalate_rate):
    """Tasks needed before the small model has repaid its setup cost.

    A share of tasks still goes to the big model after the small one tries.
    """
    saving = big_cost - (small_cost + escalate_rate * big_cost)
    return math.ceil(setup_cost / saving) if saving > 0 else None


def split(examples, held_out_every=5):
    """Split by customer, so one customer's near-identical cases stay together."""
    customers = sorted({e["customer"] for e in examples})
    held = set(customers[::held_out_every])
    return ([e for e in examples if e["customer"] not in held],
            [e for e in examples if e["customer"] in held])


if __name__ == "__main__":
    print(break_even_tasks(6000, 0.027, 0.003, 0.10), "tasks")
    print(break_even_tasks(6000, 0.027, 0.003, 0.95))
