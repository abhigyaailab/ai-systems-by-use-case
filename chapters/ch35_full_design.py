"""Chapter 35: the sums behind the full support system."""
from chapters.ch02_cost import Price, Task, cost_per_task
from chapters.ch23_traffic import in_flight

CHATS_PER_DAY, PEAK_HOUR_SHARE = 50_000, 0.12
MIX = {"answer": (0.70, Task(2, 4000, 250, 0.6)),
       "order status": (0.20, Task(2, 2000, 120, 0.6)),
       "refund": (0.10, Task(3, 3000, 300, 0.6))}


def daily_cost(price=Price(2, 10, 0.2)):
    return {name: CHATS_PER_DAY * share * cost_per_task(task, price)
            for name, (share, task) in MIX.items()}


def peak(seconds_each=6):
    per_second = CHATS_PER_DAY * PEAK_HOUR_SHARE / 3600
    return per_second, in_flight(per_second, seconds_each)


if __name__ == "__main__":
    costs = daily_cost()
    print({k: round(v, 2) for k, v in costs.items()}, "total", round(sum(costs.values()), 2))
    print("peak: %.2f new chats a second, %.0f at once" % peak())
