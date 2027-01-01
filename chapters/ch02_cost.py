"""Chapter 2: estimate what an AI feature costs before you build it.

    python -m chapters.ch02_cost --input 2 --output 10 --cached 0.2 --currency USD

The default prices are round practice numbers. Enter your provider's prices.
"""
import argparse
from dataclasses import dataclass


@dataclass(frozen=True)
class Price:
    """Money per one million tokens, in any currency."""
    input: float
    output: float
    cached: float


@dataclass(frozen=True)
class Task:
    calls: int
    input_tokens: int       # per call
    output_tokens: int      # per call
    cached_share: float = 0.0
    retry_rate: float = 0.0


def cost_per_task(task, price):
    if not 0 <= task.cached_share <= 1:
        raise ValueError("cached_share must be between 0 and 1")
    cached = task.input_tokens * task.cached_share
    fresh = task.input_tokens - cached
    one_call = (fresh * price.input + cached * price.cached
                + task.output_tokens * price.output) / 1_000_000
    return task.calls * (1 + task.retry_rate) * one_call


def cost_per_success(task, price, success_rate):
    if not 0 < success_rate <= 1:
        raise ValueError("success_rate must be above 0 and at most 1")
    return cost_per_task(task, price) / success_rate


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--input", type=float, default=2)
    a.add_argument("--output", type=float, default=10)
    a.add_argument("--cached", type=float, default=0.2)
    a.add_argument("--currency", default="USD")
    a.add_argument("--tasks-per-day", type=int, default=4000)
    o = a.parse_args()
    price = Price(o.input, o.output, o.cached)
    for name, share in (("no cache", 0), ("70% cached", 0.7)):
        one = cost_per_task(Task(3, 3000, 300, share), price)
        print(f"{name:11}{one:.4f} {o.currency} per task, {one * o.tasks_per_day:,.2f} per day")
