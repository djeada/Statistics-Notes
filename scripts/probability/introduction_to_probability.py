"""Numbers and figures for notes/probability/introduction_to_probability.md.

python scripts/probability/introduction_to_probability.py
"""

import sys
from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, permutations, product
from math import comb, factorial, perm
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import binom

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import BLUES, C, save, use_style

FACES = range(1, 7)
THROWS = 100_000


def sum_counts(dice):
    """How many of the 6^dice equally likely results give each sum."""
    return Counter(sum(roll) for roll in product(FACES, repeat=dice))


def ways(total):
    """The combinations of three faces with this total, and the number of orders of each."""
    return {
        roll: len(set(permutations(roll)))
        for roll in combinations_with_replacement(FACES, 3)
        if sum(roll) == total
    }


def chance_ten_leads(n):
    """Exact probability that n throws of three dice show more 10s than 9s."""
    either, ten = Fraction(52, 216), Fraction(27, 52)
    k = np.arange(n + 1)
    return float(np.sum(binom.pmf(k, n, float(either)) * binom.sf(k // 2, k, float(ten))))


def ball_arrangements():
    """Three labelled balls in three cells: orders behind each unlabelled arrangement."""
    return Counter(tuple(cells.count(c) for c in (1, 2, 3)) for cells in product((1, 2, 3), repeat=3))


def dice_grid():
    fig, (ax, bars) = plt.subplots(1, 2, figsize=(10.5, 4.6), width_ratios=[1, 1.35])
    grid = np.add.outer(np.arange(1, 7), np.arange(1, 7))
    shade = 1 - np.abs(grid - 7) / 5
    ax.imshow(shade, cmap=BLUES, vmin=-0.15, vmax=1.6, origin="lower", extent=(0.5, 6.5, 0.5, 6.5))
    for i, j in product(FACES, repeat=2):
        seven = i + j == 7
        ax.text(
            j, i, i + j, ha="center", va="center", color="white" if seven else C.ink,
            weight="bold" if seven else "normal",
        )  # fmt: skip
    ax.set(xlabel="second die", ylabel="first die", title="36 equally likely pairs, 11 sums")
    ax.grid(False)
    ax.set_xticks(range(1, 7))
    ax.set_yticks(range(1, 7))
    counts = sum_counts(2)
    sums = sorted(counts)
    colors = BLUES((1 - np.abs(np.array(sums) - 7) / 5 + 0.15) / 1.75)
    bars.bar(sums, [counts[s] for s in sums], color=colors, width=0.86)
    for s in sums:
        bars.text(s, counts[s] + 0.1, f"{counts[s]}/36", ha="center", color=C.gray, fontsize=10)
    bars.set(xlabel="sum of the two dice", ylabel="number of pairs", title="Probability of each sum")
    bars.set_xticks(sums)
    bars.grid(axis="x", visible=False)
    fig.tight_layout(w_pad=2.5)
    save(fig, __file__, "dice_grid")


def nine_and_ten():
    fig, ax = plt.subplots(figsize=(10.5, 2.9))
    for y, total, color in [(1, 9, C.blue), (0, 10, C.orange)]:
        left = 0
        for roll, orders in ways(total).items():
            ax.barh(y, orders, left=left, height=0.62, color=color, alpha=0.85, edgecolor="white", lw=2.5)
            text = "+".join(map(str, roll))
            narrow = orders == 1
            ax.text(
                left + orders / 2, y, text, ha="center", va="center", color="white",
                fontsize=9 if narrow else 11.5, rotation=90 if narrow else 0, weight="bold",
            )  # fmt: skip
            left += orders
        ax.text(left + 0.3, y, f"{left} of 216", va="center", color=color, weight="bold")
    ax.set_yticks([1, 0], ["sum 9", "sum 10"], fontsize=12)
    ax.set(
        xlim=(0, 30.5),
        xlabel="number of ordered results",
        title="Six combinations each, but not the same width",
    )
    ax.set_xticks(range(0, 28, 3))
    ax.grid(axis="y", visible=False)
    save(fig, __file__, "nine_and_ten")


def simulate(runs=6):
    """Sums of three simulated dice, one row per run."""
    return np.random.default_rng(7).integers(1, 7, size=(runs, THROWS, 3)).sum(axis=2)


def long_run():
    sums = simulate()
    n = np.arange(1, THROWS + 1)
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.4))
    for total, color, exact in [(9, C.blue, 25 / 216), (10, C.orange, 27 / 216)]:
        share = np.cumsum(sums[0] == total) / n
        left.axhline(exact, color=color, lw=1, ls="--")
        left.semilogx(n[29:], share[29:], color=color, lw=1.6)
        print(
            f"run 1, share of {total}s:",
            {m: round(float(share[m - 1]), 4) for m in (100, 1000, 10_000, THROWS)},
        )
    left.text(1.15e5, 27 / 216 + 0.002, "10", color=C.orange, va="center", weight="bold")
    left.text(1.15e5, 25 / 216 - 0.002, "9", color=C.blue, va="center", weight="bold")
    left.set(ylim=(0.06, 0.25), xlim=(25, 1e5), xlabel="throws of three dice", title="The share settles down")
    left.set_ylabel("share of throws with this sum")
    left.set_xticks([100, 1000, 10_000, 100_000], ["100", "1,000", "10,000", "100,000"])
    grid = np.unique(np.linspace(1, THROWS, 1500).astype(int))
    for row in sums:
        excess = np.cumsum(row == 10) - n * 27 / 216
        right.plot(grid, excess[grid - 1], color=C.orange, lw=1.1, alpha=0.75)
    print("excess of 10s after all throws:", [(int(np.sum(r == 10)) - THROWS // 8) for r in sums])
    sd = np.sqrt(grid * 27 / 216 * 189 / 216)
    for sign in (-1, 1):
        right.plot(grid, sign * sd, color=C.gray, lw=1.2, ls="--")
    right.text(0, -180, "dashed: one standard deviation", color=C.gray, fontsize=10)
    right.axhline(0, color=C.ink, lw=0.8)
    right.set(
        xlabel="throws of three dice",
        ylabel="10s seen minus 10s expected",
        title="The count does not",
        ylim=(-195, 225),
    )
    right.set_xticks([0, 50_000, 100_000], ["0", "50,000", "100,000"])
    fig.tight_layout(w_pad=2.5)
    save(fig, __file__, "long_run")


def main():
    use_style()
    print("two dice:", dict(sorted(sum_counts(2).items())))
    print("three dice, 9 and 10:", ways(9), ways(10))
    print("P(9), P(10):", sum(ways(9).values()) / 216, sum(ways(10).values()) / 216)
    print("10 leads 9 after n throws:", {n: round(chance_ten_leads(n), 3) for n in (100, 1000, 10_000)})
    print("expected sum:", sum(Fraction(s * c, 36) for s, c in sum_counts(2).items()))
    print("orders of 4 seats for 2 people:", perm(4, 2), "| 3 books:", factorial(3))
    print("poker hands:", comb(52, 5), "| two aces:", comb(4, 2) * comb(48, 3) / comb(52, 5))
    print("balls:", dict(ball_arrangements()))
    dice_grid()
    nine_and_ten()
    long_run()


if __name__ == "__main__":
    main()
