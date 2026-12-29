"""Numbers and figures for notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md.

python scripts/hypothesis_testing_and_confidence_intervals/null_hypothesis.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up tasting: 16 glasses, each tap or bottled water by the toss of a coin, 12 named correctly.
GLASSES, RIGHT = 16, 12
# A thousand imagined people, of whom some can taste the difference and name 80% of the glasses correctly.
PEOPLE, TASTERS, SKILL = 1000, 100, 0.8


def upper_p(k, n=GLASSES, p0=0.5):
    """Chance of k or more correct answers when each is correct with probability p0."""
    return stats.binom.sf(np.asarray(k) - 1, n, p0)


def two_sided_p(k, n=GLASSES):
    """Chance under pure guessing of being at least as far from n / 2 as k is."""
    distance = abs(k - n / 2)
    counts = np.arange(n + 1)
    return stats.binom.pmf(counts, n, 0.5)[np.abs(counts - n / 2) >= distance - 1e-9].sum()


def simulate_guessers(people=10_000, seed=4):
    """Number of correct answers of people who toss a mental coin for every glass."""
    return np.random.default_rng(seed).integers(0, 2, (people, GLASSES)).sum(axis=1)


def chance_p_at_most(u, hit_rate):
    """P(p-value <= u) for the one-sided test of 16 glasses, given the true hit rate."""
    k = np.arange(GLASSES + 1)
    small = upper_p(k) <= np.atleast_1d(u)[:, None]
    return small @ stats.binom.pmf(k, GLASSES, hit_rate)


def among_significant(tasters, people=PEOPLE):
    """Expected numbers of guessers and of tasters with 12 or more correct glasses."""
    return (people - tasters) * upper_p(RIGHT), tasters * upper_p(RIGHT, p0=SKILL)


def among_exactly_twelve(tasters, people=PEOPLE):
    pmf = stats.binom.pmf(RIGHT, GLASSES, [0.5, SKILL])
    return (people - tasters) * pmf[0], tasters * pmf[1]


def draw_guessers():
    right = simulate_guessers()
    counts = np.bincount(right, minlength=GLASSES + 1)
    k = np.arange(GLASSES + 1)
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.bar(k, counts, width=0.85, color=[C.red if i >= RIGHT else C.light for i in k])
    ax.plot(k, len(right) * stats.binom.pmf(k, GLASSES, 0.5), "o", color=C.gray, ms=4.5)
    ax.text(3.3, 1450, "dots: exact\nexpected numbers", ha="center", color=C.gray)
    ax.annotate(
        f"12 or more right:\n{counts[RIGHT:].sum()} of 10,000 guessers", (12.4, 260), (14.1, 1050),
        color=C.red, ha="center", arrowprops={"arrowstyle": "->", "color": C.red},
    )  # fmt: skip
    ax.set(
        title="What 10,000 people achieve who only guess",
        xlabel="glasses named correctly, of 16",
        ylabel="number of guessers",
        xticks=k[::2],
    )
    ax.grid(axis="x", visible=False)
    save(fig, __file__, "guessers")
    return counts[RIGHT:].sum()


def draw_uniform():
    u = np.linspace(0, 1, 2001)
    fig, ax = plt.subplots(figsize=(7, 4.8))
    ax.plot(u, chance_p_at_most(u, SKILL), color=C.blue)
    ax.plot([0, 1], [0, 1], color=C.gray, lw=1.6, ls="--")
    ax.plot(u, chance_p_at_most(u, 0.5), color=C.red)
    ax.axvline(0.05, color=C.ink, lw=1, ls=":")
    ax.text(0.06, 0.45, "$u=0.05$", color=C.ink, fontsize=10)
    ax.text(0.24, 0.87, "person who is right\nin 80% of the glasses", color=C.blue, va="center")
    ax.text(0.60, 0.7, "continuous statistic,\n$H_0$ true", color=C.gray, ha="right", va="center")
    ax.text(0.62, 0.3, "16 glasses, pure guessing", color=C.red, va="center")
    ax.set(
        title="How often the p-value is small",
        xlabel="threshold $u$",
        ylabel="chance that the p-value is at most $u$",
        xlim=(0, 1),
        ylim=(0, 1.01),
    )
    save(fig, __file__, "uniform")


def draw_thousand():
    guessers, tasters = (round(x) for x in among_significant(TASTERS))
    columns, rows = 50, 20
    x, y = np.divmod(np.arange(PEOPLE), rows)
    # The tasters fill the last five columns; those with 12 or more right stand next to the border.
    taster = x >= columns - TASTERS // rows
    color = np.where(taster, "#bcd8f7", C.light).astype(object)
    color[np.flatnonzero(~taster)[-guessers:]] = C.red
    color[np.flatnonzero(taster)[:tasters]] = C.blue
    fig, ax = plt.subplots(figsize=(9.2, 4))
    ax.scatter(x + 0.8 * taster, y, s=42, c=color.tolist(), lw=0)
    ax.text(0, 20.4, "900 people who guess", color=C.gray, va="bottom")
    ax.text(49.8, 20.4, "100 who can taste it", color=C.blue, ha="right", va="bottom")
    ax.text(42.5, -1.4, f"{guessers} guessers with\n12 or more right", color=C.red, ha="right", va="top")
    ax.text(45.8, -1.4, f"{tasters} tasters with\n12 or more right", color=C.blue, ha="left", va="top")
    ax.set(xlim=(-1, 54), ylim=(-4, 22))
    ax.set_axis_off()
    save(fig, __file__, "thousand")


def draw_results():
    rows = [(12, 16), (11, 16), (8, 16), (5100, 10_000)]
    fig, ax = plt.subplots(figsize=(8.4, 3.4))
    for y, (k, n) in enumerate(reversed(rows)):
        low, high = stats.binomtest(k, n).proportion_ci()
        ax.plot([100 * low, 100 * high], [y, y], color=C.blue, lw=3, solid_capstyle="butt")
        ax.plot(100 * k / n, y, "o", color=C.blue, ms=8)
        ax.text(16, y, f"{k:,} of {n:,}", ha="right", va="center", color=C.ink)
        ax.text(101, y, f"{two_sided_p(k, n):.3f}", va="center", color=C.ink)
    ax.axvline(50, ymax=0.88, color=C.gray, ls="--", lw=1.2)
    ax.text(50, 3.6, "guessing", ha="center", va="center", color=C.gray)
    ax.text(101, 3.6, "two-sided p", va="center", color=C.gray)
    ax.set(xlabel="hit rate in percent, with exact 95% interval", xlim=(18, 100), ylim=(-0.5, 3.9), yticks=[])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    save(fig, __file__, "results")


def main():
    use_style()
    print("ways to have 12 or more right:", round(upper_p(RIGHT) * 2**GLASSES), "of", 2**GLASSES)
    print("one-sided p", upper_p(RIGHT), "two-sided", two_sided_p(RIGHT), "11 right", upper_p(11))
    print(
        "exactly 12 right",
        stats.binom.pmf(12, 16, 0.5),
        "5,000 of 10,000",
        stats.binom.pmf(5000, 10_000, 0.5),
    )
    print("simulated guessers with 12 or more:", draw_guessers())
    print("chance that a taster gets 12 or more", upper_p(RIGHT, p0=SKILL))
    for tasters in (100, 10):
        for name, split in [("12 or more", among_significant), ("exactly 12", among_exactly_twelve)]:
            g, t = split(tasters)
            print(f"{tasters} tasters, {name}: {g:.1f} guessers, {t:.1f} tasters, share {g / (g + t):.3f}")
    for k, n in [(12, 16), (11, 16), (8, 16), (5100, 10_000)]:
        test = stats.binomtest(k, n)
        print(k, n, "one-sided", upper_p(k, n), "two-sided", test.pvalue, "interval", test.proportion_ci())
    print("glasses for +-5 points:", (1.96 * 0.5 / 0.05) ** 2)
    print(
        "10 of 16 with p0=1/3: upper",
        upper_p(10, p0=1 / 3),
        "as unlikely",
        stats.binomtest(10, 16, 1 / 3).pvalue,
    )
    draw_uniform()
    draw_thousand()
    draw_results()


if __name__ == "__main__":
    main()
