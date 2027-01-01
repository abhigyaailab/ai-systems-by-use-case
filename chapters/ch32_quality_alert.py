"""Chapter 32: notice a real drop in quality, by group."""
import math


def dropped(old_ok, old_n, new_ok, new_n, z=2.58, smallest=0.03):
    """True when the fall is both unlikely to be luck and big enough to matter."""
    if min(old_n, new_n) < 30:
        return False
    a, b = old_ok / old_n, new_ok / new_n
    pooled = (old_ok + new_ok) / (old_n + new_n)
    spread = math.sqrt(pooled * (1 - pooled) * (1 / old_n + 1 / new_n))
    return a - b >= smallest and spread > 0 and (a - b) / spread > z


def groups_dropped(old, new):
    """old, new = {group: (ok, total)}"""
    return [g for g in new if g in old and dropped(*old[g], *new[g])]


if __name__ == "__main__":
    old = {"English": (1840, 2000), "Spanish": (276, 300)}
    new = {"English": (1845, 2000), "Spanish": (240, 300)}
    print("overall alert:", dropped(2116, 2300, 2085, 2300))
    print("by language:  ", groups_dropped(old, new))
