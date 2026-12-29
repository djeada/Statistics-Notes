"""Numbers and figures for notes/sampling_and_sampling_distributions/sampling_distributions.md.

python scripts/sampling_and_sampling_distributions/sampling_distributions.py
"""

import sys
from collections import Counter
from itertools import combinations, product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Travel times to work, in minutes, of the five people in a made-up office.
MINUTES = (10, 15, 20, 25, 80)
# A bus leaves every THETA minutes; a passenger arrives at random and notes WAITS waiting times.
THETA, WAITS = 15, 8


def without_replacement(statistic, n):
    """The statistic of every sample of n different people."""
    return np.array([statistic(sample) for sample in combinations(MINUTES, n)], dtype=float)


def with_replacement(statistic, n):
    """The statistic of every ordered sample when a person may be drawn again."""
    return np.array([statistic(sample) for sample in product(MINUTES, repeat=n)], dtype=float)


def simulated_means(rng, n, repetitions):
    """Means of n draws with replacement from the office."""
    return rng.choice(MINUTES, size=(repetitions, n)).mean(axis=1)


def coverage_of_two_tosses(p):
    """Probability that p-hat +- 1.96 SE contains p when a coin is tossed twice."""
    covered = 0.0
    for tosses in product((0, 1), repeat=2):
        share = np.mean(tosses)
        margin = 1.96 * np.sqrt(share * (1 - share) / 2)
        if abs(share - p) <= margin:
            covered += np.prod([p if toss else 1 - p for toss in tosses])
    return covered


def stack(ax, values, y, step, marker="o", **style):
    """Draw equal values on top of each other, starting at height y."""
    seen = Counter()
    for value in np.round(np.sort(values), 6):
        ax.plot(value, y + step * seen[value], marker, **style)
        seen[value] += 1


def figure_all_samples():
    samples = list(combinations(MINUTES, 2))
    fig, ax = plt.subplots(figsize=(8.2, 5.6))
    for row, sample in enumerate(reversed(samples)):
        y = row + 3.2
        ax.plot(MINUTES, [y] * 5, "o", color=C.light, ms=6)
        ax.plot(sample, [y, y], "o-", color=C.blue, ms=7, lw=1.2)
        ax.plot(np.mean(sample), y, "D", color=C.orange, ms=7)
        ax.text(86, y, f"{np.mean(sample):.1f}", va="center", color=C.orange)
    stack(ax, without_replacement(np.mean, 2), 0.4, 0.75, marker="D", color=C.orange, ms=7)
    ax.axhline(2.4, color=C.light, lw=1)
    ax.axvline(30, color=C.gray, lw=1.2, ls="--", zorder=0)
    ax.text(31, 1.5, "mean of all five: 30", color=C.gray, va="center")
    ax.text(86, 13.1, "mean", color=C.orange, va="center")
    ax.text(-2, 7.7, "the ten samples", color=C.blue, rotation=90, va="center", ha="center")
    ax.text(-2, 0.95, "their means", color=C.orange, rotation=90, va="center", ha="center")
    ax.set(xlim=(4, 93), ylim=(-0.2, 13.6), yticks=[], xlabel="travel time in minutes")
    ax.set_xticks([10, 15, 20, 25, 30, 40, 50, 60, 70, 80])
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    save(fig, __file__, "all_samples")


def figure_sample_size():
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    for row, n in enumerate((4, 3, 2, 1)):
        means = without_replacement(np.mean, n)
        stack(ax, means, row, 0.2, color=C.blue if n == 1 else C.orange, ms=7)
        ax.text(84, row + 0.13, f"SD {means.std():.1f}", va="center", color=C.gray)
        name = "one person" if n == 1 else f"mean of {n}"
        ax.text(5, row + 0.13, name, va="center", ha="right", color=C.gray)
        ax.axhline(row - 0.14, color=C.light, lw=0.8, zorder=0)
    ax.axvline(30, color=C.gray, lw=1.2, ls="--", zorder=0)
    ax.set(xlim=(6, 83), ylim=(-0.2, 3.7), yticks=[], xlabel="minutes")
    ax.set_xticks([10, 20, 30, 40, 50, 60, 70, 80])
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    save(fig, __file__, "sample_size")


def figure_three_statistics():
    fig, ax = plt.subplots(figsize=(8.2, 3.9))
    rows = [
        ("largest", max, 80, C.violet),
        ("median", np.median, 20, C.aqua),
        ("mean", np.mean, 30, C.orange),
    ]
    for row, (name, statistic, target, color) in enumerate(rows):
        y = 1.35 * row
        stack(ax, without_replacement(statistic, 3), y, 0.2, color=color, ms=7)
        ax.plot([target, target], [y - 0.14, y + 1.08], color=color, lw=1.3, ls="--", zorder=0)
        ax.text(5, y + 0.3, name, ha="right", va="center", color=color)
        ax.axhline(y - 0.14, color=C.light, lw=0.8, zorder=0)
    ax.text(31, 3.55, "all five: 30", color=C.orange, va="center")
    ax.text(26, 2.2, "all five: 20", color=C.aqua, va="center")
    ax.text(79, 0.72, "all five: 80", color=C.violet, va="center", ha="right")
    ax.set(xlim=(6, 83), ylim=(-0.2, 3.95), yticks=[], xlabel="minutes")
    ax.set_xticks([10, 20, 30, 40, 50, 60, 70, 80])
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    save(fig, __file__, "three_statistics")


def figure_longest_wait(rng):
    waits = rng.uniform(0, THETA, size=(20_000, WAITS))
    means, longest = waits.mean(axis=1), waits.max(axis=1)
    x = np.linspace(0, THETA, 400)
    fig, ax = plt.subplots(figsize=(8.2, 4))
    bins = np.arange(0, THETA + 0.01, 0.25)
    ax.hist(means, bins, density=True, color=C.blue, alpha=0.4)
    ax.hist(longest, bins, density=True, color=C.orange, alpha=0.45)
    ax.plot(x, WAITS * x ** (WAITS - 1) / THETA**WAITS, color=C.orange)
    ax.text(7.5, 0.3, "mean of 8 waits", ha="center", color=C.blue)
    ax.text(11.6, 0.42, "longest of 8 waits,\nwith its formula", ha="right", color=C.orange)
    ax.set(xlabel="minutes", ylabel="density", xlim=(0, THETA), ylim=(0, 0.56))
    save(fig, __file__, "longest_wait")
    print(f"simulated longest wait: mean {longest.mean():.2f}, mean of the means {means.mean():.2f}")


def figure_repetitions(rng):
    fig, axes = plt.subplots(2, 3, figsize=(9.6, 5.2), sharex=True)
    values, counts = np.unique(with_replacement(np.mean, 2), return_counts=True)
    for ax, repetitions in zip(axes[0], (50, 1000, 50_000), strict=True):
        means = simulated_means(rng, 2, repetitions)
        shares = [np.mean(np.isclose(means, value)) for value in values]
        ax.bar(values, shares, width=1.7, color=C.blue, alpha=0.55)
        ax.plot(values, counts / 25, "_", color=C.ink, ms=9, mew=1.6)
        ax.set_title(f"n = 2, {repetitions:,} samples", fontsize=11)
        ax.set_ylim(0, 0.2)
    for ax, n in zip(axes[1], (5, 20, 80), strict=True):
        means = simulated_means(rng, n, 50_000)
        ax.hist(
            means, np.arange(10, 81, 2) - 0.01, color=C.orange, alpha=0.6, weights=np.full(50_000, 1 / 50_000)
        )
        ax.set_title(f"n = {n}, 50,000 samples", fontsize=11)
        ax.set_xlabel("mean in minutes")
        ax.set_ylim(0, 0.32)
    for ax in axes[:, 0]:
        ax.set_ylabel("share of samples")
    fig.tight_layout()
    save(fig, __file__, "repetitions")


def main():
    use_style()
    population = np.array(MINUTES, dtype=float)
    print(f"population: mean {population.mean()}, variance {population.var()}, SD {population.std():.2f}")
    for n in range(1, 6):
        means = without_replacement(np.mean, n)
        print(f"n = {n}: {len(means)} samples, average {means.mean():.2f}, SD {means.std():.2f}")
    print("pairs:", sorted(without_replacement(np.mean, 2).tolist()))
    means = with_replacement(np.mean, 2)
    print(f"with replacement, n = 2: average {means.mean():.2f}, SD {means.std():.2f}")
    for name, statistic in (("mean", np.mean), ("median", np.median), ("largest", max)):
        values = without_replacement(statistic, 3)
        print(
            f"{name} of three: average {values.mean():.2f}, SD {values.std():.2f}", Counter(values.tolist())
        )
    print(f"longest of {WAITS} waits: average {WAITS * THETA / (WAITS + 1):.2f}")
    print(f"P(longest > 14) = {1 - (14 / THETA) ** WAITS:.3f}")
    print(f"coverage after two tosses of a fair coin: {coverage_of_two_tosses(0.5)}")
    figure_all_samples()
    figure_sample_size()
    figure_three_statistics()
    figure_longest_wait(np.random.default_rng(1))
    figure_repetitions(np.random.default_rng(2))


if __name__ == "__main__":
    main()
