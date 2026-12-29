"""Numbers and figures for notes/random_variables_and_distributions/continuous/beta_distribution.md.

python scripts/random_variables_and_distributions/beta_distribution.py
"""

import sys
from math import comb, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import beta, betabinom, binom

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up packet of seeds: 6 of 8 come up, the packet promises 90%.
SEEDS, UP, PROMISE = 8, 6, 0.9
# What an experienced gardener believes before the test.
EXPERIENCE = (18, 2)


def after(up, seeds, a=1, b=1):
    """Parameters of the rate after the test, starting from Beta(a, b)."""
    return a + up, b + seeds - up


def order_density(x, k, n):
    """Density of the k-th smallest of n uniform numbers."""
    return n * comb(n - 1, k - 1) * x ** (k - 1) * (1 - x) ** (n - k)


def order_tail(x, k, n):
    """P(k-th smallest > x): at most k - 1 of the n numbers are below x."""
    return sum(comb(n, j) * x**j * (1 - x) ** (n - j) for j in range(k))


def mean_and_sd(a, b):
    mean = a / (a + b)
    return mean, sqrt(mean * (1 - mean) / (a + b + 1))


def by_moments(mean, variance):
    total = mean * (1 - mean) / variance - 1
    return mean * total, (1 - mean) * total


def nine_figure():
    x = np.linspace(0, 1, 600)
    rng = np.random.default_rng(12)
    numbers = np.sort(rng.random((7, 9)), axis=1)
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.2))
    for row, values in enumerate(numbers):
        ax.plot([0, 1], [-row, -row], color=C.light, lw=1.2, zorder=1)
        ax.plot(values, np.full(9, -row), "o", color=C.light, ms=8, mec=C.gray, mew=0.8)
        ax.plot(values[6], -row, "o", color=C.blue, ms=9)
    ax.set(
        title="The seventh smallest of nine numbers", yticks=[], xlabel="uniform numbers", xlim=(-0.02, 1.02)
    )
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    for k in range(1, 10):
        color, width = (C.blue, 2.6) if k == 7 else (C.gray, 1)
        right.plot(x, order_density(x, k, 9), color=color, lw=width)
    right.text(0.075, 8.0, "smallest", color=C.gray)
    right.text(0.925, 8.0, "largest", color=C.gray, ha="right")
    right.text(0.735, 3.35, "seventh", color=C.blue, ha="center", weight="bold")
    right.set(title="Densities of all nine ranks", xlabel="$x$", ylabel="density", ylim=(0, 9.3), xlim=(0, 1))
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "nine")
    return numbers


def packet_figure():
    x = np.linspace(0, 1, 800)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2), sharey=True)
    for ax, prior, title in [
        (axes[0], (1, 1), "Without experience"),
        (axes[1], EXPERIENCE, "With experience"),
    ]:
        posterior = after(UP, SEEDS, *prior)
        ax.plot(x, beta.pdf(x, *prior), color=C.gray, lw=1.5, ls="--")
        y = beta.pdf(x, *posterior)
        ax.plot(x, y, color=C.blue)
        ax.fill_between(x, y, where=x >= PROMISE, color=C.orange, alpha=0.5, lw=0)
        ax.set(title=title, xlabel="germination rate", xlim=(0, 1), ylim=(0, 8))
    axes[0].text(0.03, 1.2, "before", color=C.gray)
    axes[0].text(0.52, 2.65, "after 6 of 8", color=C.blue, ha="right")
    axes[0].text(0.975, 1.35, f"{beta.sf(0.9, 7, 3):.2f}", color=C.orange, weight="bold", ha="center")
    axes[1].text(0.86, 7.0, "before", color=C.gray, ha="right")
    axes[1].text(0.745, 4.0, "after 6 of 8", color=C.blue, ha="right")
    axes[1].annotate(
        f"{beta.sf(0.9, 24, 4):.2f}", (0.92, 1.4), (0.6, 1.4), color=C.orange, weight="bold", va="center",
        arrowprops={"arrowstyle": "-", "color": C.orange},
    )  # fmt: skip
    axes[0].set_ylabel("density")
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "packet")


def shapes_figure():
    x = np.linspace(0.002, 0.998, 800)
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.3))
    for a, b, color, spot in [
        (0.5, 0.5, C.violet, (0.03, 3.45)),
        (1, 1, C.gray, (0.55, 1.08)),
        (2, 5, C.blue, (0.255, 2.45)),
        (5, 5, C.aqua, (0.56, 2.4)),
        (5, 1, C.orange, (0.79, 3.2)),
    ]:
        ax.plot(x, beta.pdf(x, a, b), color=color)
        ax.text(*spot, f"{a}, {b}", color=color, fontsize=12)
    ax.set(
        title=r"Five choices of $\alpha$ and $\beta$",
        xlabel="$x$",
        ylabel="density",
        ylim=(0, 4),
        xlim=(0, 1),
    )
    x = np.linspace(0, 1, 2000)
    for n, color, spot in [(8, C.aqua, (0.36, 1.6)), (80, C.blue, (0.62, 5.2)), (800, C.orange, (0.705, 17))]:
        up = n * 3 // 4
        right.plot(x, beta.pdf(x, *after(up, n)), color=color)
        right.text(*spot, f"{up} of {n}", color=color, ha="right", fontsize=12)
    right.set(
        title="The same share, more seeds",
        xlabel="germination rate",
        ylabel="density",
        ylim=(0, 28),
        xlim=(0, 1),
    )
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "shapes")


def forecast_figure():
    k = np.arange(9)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.bar(k, betabinom.pmf(k, 8, *after(UP, SEEDS)), color=C.blue, alpha=0.65, width=0.85)
    ax.plot(k, binom.pmf(k, 8, 0.7), "o-", color=C.gray, ms=5, lw=1.4)
    ax.text(0.2, 0.12, "rate unknown,\nafter 6 of 8", color=C.blue)
    ax.text(5.35, 0.297, "rate known: 0.7", color=C.gray, ha="right")
    ax.set(xlabel="seeds that come up among the next eight", ylabel="probability", ylim=(0, 0.33), xticks=k)
    save(fig, __file__, "forecast")


def main():
    use_style()
    a, b = after(UP, SEEDS)
    print("after the test: Beta", (a, b), "mean, sd:", mean_and_sd(a, b), " constant:", 9 * comb(8, 6))
    print("rate at least 0.9:", order_tail(0.9, 7, 9), " 95% interval:", beta.ppf([0.025, 0.975], a, b))
    a, b = after(UP, SEEDS, *EXPERIENCE)
    print("with experience: Beta", (a, b), "mean, sd:", mean_and_sd(a, b), mean_and_sd(*EXPERIENCE))
    print("  rate at least 0.9 before and after:", beta.sf(0.9, *EXPERIENCE), beta.sf(0.9, a, b))
    for n in (80, 800):
        print(f"{3 * n // 4} of {n}: mean, sd", mean_and_sd(*after(3 * n // 4, n)))
    print("next eight all come up:", betabinom.pmf(8, 8, 7, 3), 0.7**8)
    print("  variances:", betabinom.var(8, 7, 3), binom.var(8, 0.7))
    fresh, old = binom.pmf(UP, SEEDS, 0.9), binom.pmf(UP, SEEDS, 0.4)
    print("fresh or old packet:", fresh / (fresh + old))
    print("batches:", by_moments(2 / 7, 10 / 392), mean_and_sd(2, 5), beta.sf(0.5, 2, 5))
    print("0 of 8: mean", mean_and_sd(1, 9)[0], "95% below", 1 - 0.05 ** (1 / 9))
    rng = np.random.default_rng(9)
    p = rng.random(1_000_000)
    kept = p[rng.binomial(8, p) == 6]
    print(
        f"simulated: {len(kept) / 1e6:.3f} kept, mean {kept.mean():.3f}, above 0.9 {np.mean(kept > 0.9):.3f}"
    )
    first, second = beta(9, 1).rvs(1_000_000, random_state=rng), beta(76, 6).rvs(1_000_000, random_state=rng)
    print("8 of 8 better than 75 of 80:", np.mean(first > second), mean_and_sd(9, 1), mean_and_sd(76, 6))
    nine_figure()
    packet_figure()
    shapes_figure()
    forecast_figure()


if __name__ == "__main__":
    main()
