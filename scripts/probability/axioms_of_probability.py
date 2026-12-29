"""Numbers and figures for notes/probability/axioms_of_probability.md.

python scripts/probability/axioms_of_probability.py
"""

import sys
from fractions import Fraction as F
from itertools import permutations
from math import exp, factorial
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

SATURDAY, SUNDAY = F(7, 10), F(6, 10)  # probability of rain on each day
CLAIMED, SOUND = F(2, 10), F(4, 10)  # rain on both days: the impossible and a possible value


def overlap_bounds(a, b):
    """Smallest and largest probability that two events happen together."""
    return max(F(0), a + b - 1), min(a, b)


def profits(both):
    """Sell a Saturday and a Sunday ticket, buy a ticket for both days, at the given price."""
    income = SATURDAY + SUNDAY - both
    return {"dry": income, "one wet day": income - 1, "two wet days": income - 1 - 1 + 1}


def hat_sums(n):
    """Partial sums of inclusion-exclusion for: at least one of n people gets the own hat."""
    total, sums = F(0), []
    for k in range(1, n + 1):
        total += F((-1) ** (k + 1), factorial(k))
        sums.append(total)
    return sums


def hats_by_listing(n):
    """The same probability by going through all n! ways to hand out the hats."""
    orders = list(permutations(range(n)))
    return F(sum(any(i == h for i, h in enumerate(o)) for o in orders), len(orders))


def six_within(n):
    return 1 - F(5, 6) ** int(n)  # int, because the powers overflow NumPy integers


def weekend():
    low, high = overlap_bounds(SATURDAY, SUNDAY)
    rows = [
        (CLAIMED, "20%: impossible"),
        (low, "30%: the smallest"),
        (SOUND, "40%"),
        (high, "60%: the largest"),
    ]
    fig, ax = plt.subplots(figsize=(9.6, 5))
    height = 0.3
    for row, (both, label) in enumerate(rows):
        y = -1.15 * row
        start, end = float(SATURDAY - both), float(SATURDAY - both + SUNDAY)
        ax.add_patch(plt.Rectangle((0, y - 0.38), 1, 0.76, fc="#f6f6f6", ec=C.gray, lw=1.2, zorder=1))
        ax.barh(y + 0.17, float(SATURDAY), height=height, color=C.blue, zorder=2)
        ax.barh(y - 0.17, min(end, 1) - start, left=start, height=height, color=C.orange, zorder=2)
        ax.text(0.12, y + 0.17, "Saturday", color="white", va="center", fontsize=10)
        ax.text(start + 0.01, y - 0.17, "Sunday", color="white", va="center", fontsize=10)
        if end > 1:
            ax.barh(y - 0.17, end - 1, left=1, height=height, color=C.red, zorder=2)
            ax.text(end + 0.015, y - 0.17, "sticks out", color=C.red, va="center", fontsize=10)
        ax.plot([start, start], [y - 0.38, y + 0.38], color=C.ink, lw=1, ls=":", zorder=3)
        ax.plot([float(SATURDAY)] * 2, [y - 0.38, y + 0.38], color=C.ink, lw=1, ls=":", zorder=3)
        ax.text(-0.02, y, label, ha="right", va="center", color=C.red if end > 1 else C.ink)
    ax.set(xlim=(-0.34, 1.24), ylim=(-3.95, 0.5), title="Rain on Saturday 70%, on Sunday 60%, on both ...")
    ax.set_xticks(np.arange(0, 1.01, 0.1))
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_bounds(0, 1)
    ax.set_xlabel("probability")
    save(fig, __file__, "weekend")


def hats():
    sums = [float(s) for s in hat_sums(8)]
    k = np.arange(1, 9)
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    ax.axhline(sums[-1], color=C.gray, ls="--", lw=1.2)
    ax.plot(k, sums, color=C.light, lw=1.5, zorder=1)
    over = np.array(sums) > sums[-1]
    over[-1] = False
    for mask, color in [(over, C.orange), (~over, C.blue)]:
        ax.scatter(k[mask], np.array(sums)[mask], color=color, s=60, zorder=3)
    for i, text in enumerate(["1", "1 − 1/2", "1 − 1/2 + 1/6", "1 − 1/2 + 1/6 − 1/24"]):
        above = i % 2 == 0
        ax.text(i + 1.12, sums[i] + (0.018 if above else -0.04), text, color=C.orange if above else C.blue)
    ax.text(6.5, sums[-1] + 0.012, "0.632", color=C.gray, ha="center")
    ax.set(xlabel="size of the groups taken into account", ylabel="partial sum", ylim=(0.42, 1.06))
    ax.set_title("Eight hats: too much, too little, and so on")
    save(fig, __file__, "hats")


def growing():
    n = np.arange(1, 26)
    total = np.array([float(six_within(i)) for i in n])
    before = np.r_[0, total[:-1]]
    fig, ax = plt.subplots(figsize=(8.4, 4.2))
    ax.bar(n, before, color=C.light, width=0.8)
    ax.bar(n, total - before, bottom=before, color=C.blue, width=0.8)
    ax.axhline(1, color=C.gray, ls="--", lw=1.2)
    ax.annotate(
        "gray: a six came earlier", (9, 0.35), (9, 0.35), ha="center", va="center", color=C.gray,
        bbox={"fc": "white", "ec": "none", "pad": 3},
    )  # fmt: skip
    ax.annotate(
        "blue: the first six\ncomes with this throw", (3, 0.43), (0.6, 0.83), color=C.blue, va="center",
        arrowprops={"arrowstyle": "->", "color": C.blue},
    )  # fmt: skip
    ax.set(xlabel="number of throws $n$", ylabel="probability", ylim=(0, 1.1), xlim=(0.2, 25.8))
    ax.set_xticks([1, 5, 10, 15, 20, 25])
    ax.set_title("At least one six in the first $n$ throws")
    save(fig, __file__, "growing")


def main():
    use_style()
    print("union with 0.2 and 0.4:", *(float(SATURDAY + SUNDAY - b) for b in (CLAIMED, SOUND)))
    print("bounds for the overlap:", *map(float, overlap_bounds(SATURDAY, SUNDAY)))
    for both in (CLAIMED, SOUND):
        print(f"profit if both cost {float(both)}:", {k: float(v) for k, v in profits(both).items()})
    for n in (3, 4, 5, 8):
        print(f"hats {n}:", hat_sums(n)[-1], float(hat_sums(n)[-1]), hats_by_listing(n))
    print("1 - 1/e =", 1 - exp(-1))
    print("six within n throws:", {n: round(float(six_within(n)), 4) for n in (1, 2, 3, 4, 10, 25)})
    weekend()
    hats()
    growing()


if __name__ == "__main__":
    main()
