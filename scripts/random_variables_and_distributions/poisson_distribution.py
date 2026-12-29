"""Numbers and figures for notes/random_variables_and_distributions/discrete/poisson_distribution.md.

python scripts/random_variables_and_distributions/poisson_distribution.py
"""

import sys
from math import exp, factorial, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import binom, chi2, norm, poisson

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up emergency room: 5 patients per hour on average, the staff can treat 7.
RATE, CAPACITY = 5, 7
QUIET, BUSY = 2, 8  # rates of the hours in the section about changing rates
COUNTS = (2, 9, 1, 6, 12, 3, 4, 8, 0, 5)  # made-up numbers of patients in ten hours
HOME, AWAY = 1.5, 1.0  # expected goals in question 2


def pmf(k, lam):
    return exp(-lam) * lam**k / factorial(k)


def tail(k, lam):
    """P(X > k)."""
    return 1 - sum(pmf(i, lam) for i in range(k + 1))


def arrivals(rng, hours):
    """Arrival times of a Poisson process, built from exponential gaps."""
    times, now = [], 0.0
    while True:
        now += rng.exponential(1 / RATE)
        if now > hours:
            return np.array(times)
        times.append(now)


def dispersion(counts):
    """Sum of squared deviations divided by the mean, and its approximate p-value."""
    x = np.asarray(counts)
    statistic = np.sum((x - x.mean()) ** 2) / x.mean()
    return statistic, chi2(len(x) - 1).sf(statistic)


def limit_figure():
    k = np.arange(15)
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 3.9), sharey=True)
    for ax, (n, name) in zip(
        axes, [(10, "10 pieces of 6 minutes"), (60, "60 minutes"), (3600, "3,600 seconds")], strict=True
    ):
        ax.bar(k, binom.pmf(k, n, RATE / n), color=C.blue, alpha=0.6, width=0.85)
        ax.plot(k, poisson.pmf(k, RATE), "o", color=C.orange, ms=5)
        ax.set(title=name, xlabel="patients", xticks=range(0, 15, 2), ylim=(0, 0.27))
    axes[0].text(6.7, 0.19, "binomial", color=C.blue)
    axes[0].text(7.6, 0.095, "Poisson", color=C.orange)
    axes[0].set_ylabel("probability")
    fig.tight_layout()
    save(fig, __file__, "limit")


def shapes_figure():
    fig, ax = plt.subplots(figsize=(9, 4.4))
    k = np.arange(36)
    x = np.linspace(-0.5, 35, 500)
    for lam, color, spot in [
        (1, C.aqua, (1.9, 0.33)),
        (5, C.blue, (6.2, 0.168)),
        (20, C.orange, (22.5, 0.082)),
    ]:
        ax.bar(k, poisson.pmf(k, lam), color=color, alpha=0.65, width=0.8)
        ax.plot(x, norm.pdf(x, lam, sqrt(lam)), color=color, lw=1.4)
        ax.text(*spot, rf"$\lambda={lam}$", color=color, fontsize=13)
    ax.set(xlabel="number of events", ylabel="probability", ylim=(0, 0.42), xlim=(-0.7, 35))
    save(fig, __file__, "shapes")


def process_figure():
    hours = 8
    times = arrivals(np.random.default_rng(8), hours)
    fig, ax = plt.subplots(figsize=(9, 4.4))
    for h in range(hours):
        inside = times[(times >= h) & (times < h + 1)] - h
        ax.plot([0, 60], [-h, -h], color=C.light, lw=1.2, zorder=1)
        ax.plot(inside * 60, np.full(len(inside), -h), "o", color=C.blue, ms=7, alpha=0.8)
        ax.text(
            62.5,
            -h,
            str(len(inside)),
            va="center",
            weight="bold",
            color=C.red if len(inside) > CAPACITY else C.ink,
        )
    ax.text(62.5, 0.8, "count", color=C.gray, ha="center")
    ax.set(xlabel="minute of the hour", xlim=(-1, 65), ylim=(-hours + 0.4, 1.2), xticks=range(0, 61, 10))
    ax.set_yticks([-h for h in range(hours)], [f"hour {h + 1}" for h in range(hours)])
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    save(fig, __file__, "process")
    return times


def mixture_figure():
    k = np.arange(21)
    mixed = (poisson.pmf(k, QUIET) + poisson.pmf(k, BUSY)) / 2
    fig, ax = plt.subplots(figsize=(8.6, 4.3))
    ax.bar(k, mixed, color=[C.red if i > CAPACITY else C.blue for i in k], alpha=0.7, width=0.85)
    ax.plot(k, poisson.pmf(k, RATE), "o-", color=C.gray, ms=5, lw=1.4)
    ax.text(5.6, 0.168, "Poisson with rate 5,\nvariance 5", color=C.gray)
    ax.text(12, 0.075, "half the hours with rate 2,\nhalf with rate 8, variance 14", color=C.blue)
    ax.text(
        12,
        0.045,
        f"more than 7: {mixed[8:].sum() + poisson.sf(20, BUSY) / 2:.2f} instead of 0.13",
        color=C.red,
    )
    ax.set(xlabel="patients in an hour", ylabel="probability", xticks=range(0, 21, 2), ylim=(0, 0.2))
    save(fig, __file__, "mixture")


def main():
    use_style()
    print("pieces, P(X = 0), P(X = 3), P(X > 7)")
    for n in (10, 60, 3600):
        model = binom(n, RATE / n)
        print(f"  {n}: {model.pmf(0):.4f} {model.pmf(3):.4f} {model.sf(CAPACITY):.4f}")
    print(f"  limit: {pmf(0, RATE):.4f} {pmf(3, RATE):.4f} {tail(CAPACITY, RATE):.4f}")
    print("P(X = 4), P(X = 5), P(X <= 2):", pmf(4, RATE), pmf(5, RATE), 1 - tail(2, RATE))
    print("largest error of the normal approximation with continuity correction:")
    for lam in (5, 20, 100):
        k = np.arange(5 * lam)
        error = np.abs(norm.cdf((k + 0.5 - lam) / sqrt(lam)) - poisson.cdf(k, lam)).max()
        print(f"  mean {lam}: {error:.4f}, 1/(15 sqrt) {1 / (15 * sqrt(lam)):.4f}")
    print("no patient in 30 minutes:", exp(-2.5), " next within 2 minutes:", 1 - exp(-1 / 6))
    k = np.arange(80)
    mixed = (poisson.pmf(k, QUIET) + poisson.pmf(k, BUSY)) / 2
    print(
        "changing rate: mean, variance, P(X > 7):",
        np.sum(k * mixed),
        np.sum((k - 5) ** 2 * mixed),
        mixed[8:].sum(),
    )
    print("ten hours: mean", np.mean(COUNTS), "variance", np.var(COUNTS, ddof=1), "test", dispersion(COUNTS))
    goals = np.outer(poisson.pmf(k, HOME), poisson.pmf(k, AWAY))
    print("win, draw, defeat:", np.tril(goals, -1).sum(), np.trace(goals), np.triu(goals, 1).sum())
    town = 90_000 * 3e-5 + 10_000 * 2.3e-4, 90_000 * 3e-5**2 + 10_000 * 2.3e-4**2
    print("town: mean, sum of squares", town)
    limit_figure()
    shapes_figure()
    times = process_figure()
    print("simulated hours:", np.histogram(times, bins=np.arange(9))[0], "total", len(times))
    mixture_figure()


if __name__ == "__main__":
    main()
