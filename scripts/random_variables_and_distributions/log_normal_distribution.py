"""Numbers and figures for notes/random_variables_and_distributions/continuous/log_normal_distribution.md.

python scripts/random_variables_and_distributions/log_normal_distribution.py

The incomes of 235 Belgian working-class households in 1857 (Engel) are shipped with statsmodels.
"""

import sys
from math import exp, log, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import binom, lognorm, norm
from statsmodels.datasets import engel

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up investment: every year it gains 50% or loses 40%, with equal probability.
GAIN, LOSS, YEARS = 1.5, 0.6, 20
MU = (log(GAIN) + log(LOSS)) / 2  # mean and standard deviation of the logarithm of one factor
SIGMA = (log(GAIN) - log(LOSS)) / 2


def outcomes(years):
    """Final value of one euro for 0, 1, ..., years good years, and the probabilities."""
    good = np.arange(years + 1)
    value = np.exp(good * log(GAIN) + (years - good) * log(LOSS))
    return value, binom.pmf(good, years, 0.5)


def summary(mu, sigma):
    """Median, mean and standard deviation of a log-normal variable."""
    mean = exp(mu + sigma**2 / 2)
    return exp(mu), mean, mean * sqrt(exp(sigma**2) - 1)


def incomes():
    return engel.load_pandas().data["income"].to_numpy()


def share_of_top(q, sigma):
    """Share of the total that belongs to the top q of a log-normal population."""
    return norm.sf(norm.isf(q) - sigma)


def paths_figure():
    rng = np.random.default_rng(21)
    good = rng.random((12, YEARS)) < 0.5
    steps = np.where(good, log(GAIN), log(LOSS))
    paths = np.exp(np.concatenate([np.zeros((12, 1)), steps.cumsum(axis=1)], axis=1))
    year = np.arange(YEARS + 1)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4))
    for ax in axes:
        ax.plot(year, paths.T, color=C.blue, lw=1, alpha=0.6)
        ax.plot(year, 1.05**year, color=C.orange, lw=2.4)
        ax.plot(year, 0.9 ** (year / 2), color=C.red, lw=2.4, ls="--")
        ax.set(xlabel="year", xlim=(0, YEARS), xticks=range(0, 21, 5))
    axes[0].set(title="Value of one euro", ylabel="euros", ylim=(0, 14))
    axes[1].set_yscale("log")
    axes[1].set(title="The same on a logarithmic scale", ylim=(0.004, 60))
    axes[1].set_yticks([0.01, 0.1, 1, 10], ["0.01", "0.1", "1", "10"])
    axes[1].minorticks_off()
    for ax in axes:
        ax.text(20.3, 1.05**20, "mean", color=C.orange, weight="bold", va="center")
        ax.text(20.3, 0.9**10, "median", color=C.red, weight="bold", va="center")
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "paths")
    return paths[:, -1]


def result_figure():
    value, probability = outcomes(YEARS)
    step = log(GAIN / LOSS)
    mu, sigma = YEARS * MU, sqrt(YEARS) * SIGMA
    y = np.linspace(-8.5, 7.5, 500)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3), sharey=True)
    colors = [C.red if v < 1 else C.blue for v in value]
    axes[0].bar(np.log(value), probability, width=0.85 * step, color=colors, alpha=0.75)
    axes[0].plot(y, norm.pdf(y, mu, sigma) * step, color=C.orange)
    axes[0].text(-7.9, 0.13, "75% have lost", color=C.red)
    axes[1].bar(np.log(value), probability * value / 1.05**YEARS, width=0.85 * step, color=colors, alpha=0.75)
    axes[1].text(-7.9, 0.13, "9% of the money", color=C.red)
    ticks = [0.001, 0.01, 0.1, 1, 10, 100, 1000]
    for ax, title in zip(axes, ("Where the savers are", "Where the money is"), strict=True):
        ax.set_xticks(np.log(ticks), ["0.001", "0.01", "0.1", "1", "10", "100", "1,000"])
        ax.set(title=title, xlabel="euros after 20 years", xlim=(-8.5, 8.6), ylim=(0, 0.21))
    axes[0].set_ylabel("share")
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "result")


def shapes_figure():
    x = np.linspace(0.001, 4, 1500)
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    for s, color, spot in [
        (0.25, C.aqua, (1.27, 1.35)),
        (0.5, C.blue, (1.52, 0.55)),
        (1, C.orange, (2.75, 0.115)),
    ]:
        ax.plot(x, lognorm.pdf(x, s), color=color)
        ax.text(*spot, rf"$\sigma={s}$", color=color, fontsize=12.5)
        mean = exp(s**2 / 2)
        ax.plot(mean, lognorm.pdf(mean, s), "o", color=color, ms=8)
    ax.axvline(1, color=C.gray, ls="--", lw=1.2)
    ax.text(1.03, 1.72, "median of all three", color=C.gray)
    ax.annotate(
        "dots: the means", (1.68, lognorm.pdf(exp(0.5), 1) + 0.01), (2.1, 0.42), va="center",
        arrowprops={"arrowstyle": "-", "color": C.gray, "shrinkB": 4},
    )  # fmt: skip
    ax.set(xlabel="$x$", ylabel="density", xlim=(0, 4), ylim=(0, 1.85))
    save(fig, __file__, "shapes")


def incomes_figure():
    x = incomes()
    mu, sigma = np.log(x).mean(), np.log(x).std(ddof=1)
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.3))
    edges = np.arange(200, 5201, 200)
    grid = np.linspace(1, 5200, 1000)
    ax.hist(x, edges, color=C.blue, alpha=0.6, rwidth=0.92)
    ax.plot(grid, len(x) * 200 * lognorm.pdf(grid, sigma, scale=exp(mu)), color=C.orange)
    ax.annotate(
        "4,958 francs", (4900, 1.5), (4900, 14), color=C.blue, ha="center",
        arrowprops={"arrowstyle": "->", "color": C.blue},
    )  # fmt: skip
    ax.set(title="Incomes", xlabel="francs per year", ylabel="households", xlim=(0, 5200))
    ax.set_xticks([0, 1000, 2000, 3000, 4000, 5000], ["0", "1,000", "2,000", "3,000", "4,000", "5,000"])
    edges = np.arange(5.6, 8.81, 0.2)
    grid = np.linspace(5.4, 8.8, 500)
    right.hist(np.log(x), edges, color=C.blue, alpha=0.6, rwidth=0.92)
    right.plot(grid, len(x) * 0.2 * norm.pdf(grid, mu, sigma), color=C.orange)
    right.text(7.35, 27, "normal curve", color=C.orange)
    right.set(title="Their logarithms", xlabel="ln(income)", ylabel="households", xlim=(5.4, 8.8))
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "incomes")


def main():
    use_style()
    print(f"one year: mean of the logarithm {MU:.4f}, sd {SIGMA:.4f}")
    for years in (YEARS, 100):
        value, p = outcomes(years)
        mean = 1.05**years
        print(
            f"{years} years: mean {mean:.2f}, median {0.9 ** (years / 2):.4f}, lost {p[value < 1].sum():.3f},",
            end=" ",
        )
        print(
            f"above the mean {p[value > mean].sum():.3f}, log-normal mean {summary(years * MU, sqrt(years) * SIGMA)[1]:.2f}"
        )
    value, p = outcomes(YEARS)
    mu, sigma = YEARS * MU, sqrt(YEARS) * SIGMA
    print(
        f"after 20 years: mu {mu:.3f}, sigma {sigma:.3f}, normal curve for a loss {norm.cdf(1.5 / sqrt(5)):.3f}"
    )
    print(
        f"  14 or more good years: {p[14:].sum():.3f} of the savers, {(p * value)[14:].sum() / 1.05**20:.2f} of the money"
    )
    print(f"  money of the losers: {(p * value)[value < 1].sum() / 1.05**20:.3f}")
    rng = np.random.default_rng(7)
    groups = value[rng.binomial(YEARS, 0.5, size=(100_000, 100))].mean(axis=1)
    print(
        f"  average of 100 savers: below 2.65 in {np.mean(groups < 1.05**20):.3f}, median {np.median(groups):.2f}"
    )
    print(
        "sigma 0.1:",
        summary(0, 0.1),
        summary(0, 0.1)[2] ** 2,
        norm.cdf(log(0.9) / 0.1),
        norm.sf(log(1.1) / 0.1),
    )
    x = incomes()
    logs = np.log(x)
    m, s = logs.mean(), logs.std(ddof=1)
    print(
        f"incomes: n {len(x)}, mean {x.mean():.1f}, median {np.median(x):.1f}, below the mean {np.mean(x < x.mean()):.2f}"
    )
    print(f"  logs {m:.3f}, {s:.3f}; model median, mean, sd: {summary(m, s)}")
    print(
        f"  factor {exp(s):.3f}: {exp(m - s):.0f} to {exp(m + s):.0f}, inside {np.mean(np.abs(logs - m) < s):.2f}"
    )
    for q in (0.05, 0.25, 0.5, 0.75, 0.95):
        print(f"  {q:.0%} point: {np.quantile(x, q):.0f}, model {exp(m + s * norm.ppf(q)):.0f}")
    z = (log(x.max()) - m) / s
    print(f"  largest {x.max():.0f}: z {z:.2f}, expected households above it {len(x) * norm.sf(z):.3f}")
    print(f"  normal model: below zero {norm.cdf(-x.mean() / x.std(ddof=1)):.3f}")
    top = np.sort(x)[::-1][: round(0.1 * len(x))].sum() / x.sum()
    print(
        f"  top tenth: {top:.3f} of all income, model {share_of_top(0.1, s):.3f}; savers {share_of_top(0.1, sigma):.2f}"
    )
    print("price model:", summary(5, 0.8))
    paths_figure()
    result_figure()
    shapes_figure()
    incomes_figure()


if __name__ == "__main__":
    main()
