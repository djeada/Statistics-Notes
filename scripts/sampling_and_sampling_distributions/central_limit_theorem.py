"""Numbers and figures for notes/sampling_and_sampling_distributions/central_limit_theorem.md.

python scripts/sampling_and_sampling_distributions/central_limit_theorem.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up help desk: exponential call lengths with this mean (and SD) in minutes.
MEAN_CALL, CALLS, SHIFT = 6, 50, 360


def dice_sum(n):
    """Possible sums of n dice and their exact probabilities."""
    probabilities = np.ones(1)
    for _ in range(n):
        probabilities = np.convolve(probabilities, np.ones(6) / 6)
    return np.arange(n, 6 * n + 1), probabilities


def tail(n, z, shape=1.0):
    """P(standardized sum > z), exactly, for n gamma variables (shape 1 is the exponential)."""
    total = n * shape
    return stats.gamma(total).sf(total + z * np.sqrt(total))


def largest_error(n):
    """Largest distance between the exact and the normal distribution function for n calls."""
    z = np.linspace(-6, 8, 20_001)
    return np.abs(tail(n, z) - stats.norm.sf(z)).max()


def lamp(rng, size):
    """Where the beams of a lamp hit a wall one metre away: tan of a uniform angle (Cauchy)."""
    return np.tan(rng.uniform(-np.pi / 2, np.pi / 2, size))


def figure_sums():
    fig, axes = plt.subplots(2, 4, figsize=(11, 5))
    for ax, n in zip(axes[0], (1, 2, 3, 10), strict=True):
        values, probabilities = dice_sum(n)
        ax.bar(values, probabilities, width=0.8, color=C.blue, alpha=0.55)
        x = np.linspace(n - 1, 6 * n + 1, 300)
        ax.plot(x, stats.norm(3.5 * n, np.sqrt(35 / 12 * n)).pdf(x), color=C.orange, lw=1.6)
        ax.set_title("one die" if n == 1 else f"sum of {n} dice", fontsize=11)
    for ax, n in zip(axes[1], (1, 2, 5, 50), strict=True):
        mean, sd = MEAN_CALL * n, MEAN_CALL * np.sqrt(n)
        x = np.linspace(max(0, mean - 4 * sd), mean + 4 * sd, 400)
        ax.fill_between(x, stats.gamma(n, scale=MEAN_CALL).pdf(x), color=C.blue, alpha=0.45, lw=0)
        full = np.linspace(mean - 3 * sd, mean + 4 * sd, 400)
        ax.plot(full, stats.norm(mean, sd).pdf(full), color=C.orange, lw=1.6)
        ax.set_title("one call" if n == 1 else f"{n} calls", fontsize=11)
        ax.set_xlabel("minutes")
        ax.set_ylim(bottom=0)
    axes[0, 3].set_xlim(15, 55)
    for ax in axes.flat:
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.grid(False)
    fig.tight_layout()
    save(fig, __file__, "sums")


def figure_tails():
    n = np.unique(np.geomspace(1, 2000, 80).astype(int))
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for shape, color, label, place in (
        (1.0, C.blue, "calls\n(skewness 2)", (5, 0.032)),
        (0.1, C.violet, "skewness 6.3", (65, 0.0085)),
    ):
        ax.semilogx(n, tail(n, 1.6449, shape), color=color)
        ax.semilogx(n, 1 - tail(n, -1.6449, shape), color=color, ls="--")
        ax.text(*place, label, color=color, ha="right" if shape == 1 else "left")
    ax.axhline(0.05, color=C.gray, lw=1.2)
    ax.text(4, 0.0515, "normal: 0.05", color=C.gray)
    ax.text(1950, 0.066, "solid: far above the mean", ha="right", color=C.ink)
    ax.text(1950, 0.021, "dashed: far below the mean", ha="right", color=C.ink)
    ax.set(xlabel="number of values in the sum", ylabel="probability", xlim=(1, 2000), ylim=(-0.002, 0.08))
    ax.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1,000"])
    save(fig, __file__, "tails")


def figure_lamp(rng):
    n = 10_000
    show = np.unique(np.geomspace(1, n, 500).astype(int))
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2))
    for ax, draws in ((left, rng.exponential(MEAN_CALL, (4, n))), (right, lamp(rng, (4, n)))):
        running = draws.cumsum(axis=1)[:, show - 1] / show
        for row, color in zip(running, (C.blue, C.orange, C.aqua, C.violet), strict=True):
            ax.semilogx(show, row, color=color, lw=1.4)
        ax.set_xticks([1, 10, 100, 1000, 10_000], ["1", "10", "100", "1,000", "10,000"])
        ax.set_xlim(1, n)
    left.set(title="Average call length", xlabel="number of calls", ylabel="minutes")
    right.set(
        title="Average position of the beams", xlabel="number of beams", ylabel="metres", ylim=(-10, 10)
    )
    fig.tight_layout()
    save(fig, __file__, "lamp")


def main():
    use_style()
    sd = MEAN_CALL * np.sqrt(CALLS)
    z = (SHIFT - MEAN_CALL * CALLS) / sd
    print(f"total: mean {MEAN_CALL * CALLS}, SD {sd:.2f}, z {z:.3f}, normal {stats.norm.sf(z):.4f}")
    print(f"exact {stats.gamma(CALLS, scale=MEAN_CALL).sf(SHIFT):.4f}")
    print("largest error for the sum of 3 dice:")
    values, probabilities = dice_sum(3)
    half = stats.norm(10.5, np.sqrt(35 / 4)).cdf(values + 0.5)
    print(f"  {np.abs(np.cumsum(probabilities) - half).max():.4f}")
    print("  n  skewness  P(Z>0)  P(Z>1.645)  P(Z<-1.645)  P(Z>4)  largest error")
    for n in (5, 20, 50, 100, 400):
        row = [tail(n, 0), tail(n, 1.644854), 1 - tail(n, -1.644854), tail(n, 4), largest_error(n)]
        print(f"{n:4d}  {2 / np.sqrt(n):.2f}", " ".join(f"{p:.5f}" for p in row))
    print(f"normal P(Z>4) = {stats.norm.sf(4):.2e}")
    third = 12 / np.e - 2
    print(f"E|W|^3 = {third:.3f}, Berry-Esseen for n = 50: {0.4748 * third / np.sqrt(50):.3f}")
    print(
        f"95% of mornings: normal {300 + 1.644854 * sd:.0f}, exact {stats.gamma(50, scale=6).ppf(0.95):.0f}"
    )
    print(f"P(|beam| > 10 m) = {2 * stats.cauchy.sf(10):.3f}")
    rng = np.random.default_rng(6)
    figure_sums()
    figure_tails()
    figure_lamp(rng)
    means = lamp(rng, (20_000, 1000)).mean(axis=1)
    print(f"mean of 1,000 beams, simulated: P(> 10 m) = {np.mean(np.abs(means) > 10):.3f}")


if __name__ == "__main__":
    main()
