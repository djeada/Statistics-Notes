"""Numbers and figures for notes/random_variables_and_distributions/continuous/normal_distribution.md.

python scripts/random_variables_and_distributions/normal_distribution.py
"""

import sys
from math import erf, exp, log, pi, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up machine that fills bags of coffee labelled 500 g; standard deviations in grams.
LABEL, OLD_SD, NEW_SD = 500, 4, 2


def density(x, mu=0, sigma=1):
    return np.exp(-((x - mu) ** 2) / (2 * sigma**2)) / (sigma * sqrt(2 * pi))


def cdf(x, mu=0, sigma=1):
    return 0.5 * (1 + erf((x - mu) / (sigma * sqrt(2))))


def needed_mean(sd, share=0.01):
    """Mean weight at which only this share of the bags is lighter than the label."""
    return LABEL - stats.norm.ppf(share) * sd


def box_muller(rng, n):
    """Two independent standard normal samples from a random distance and a random direction."""
    distance = np.sqrt(-2 * np.log(1 - rng.random(n)))
    angle = 2 * pi * rng.random(n)
    return distance * np.cos(angle), distance * np.sin(angle)


def heavy_tail(k):
    """P(more than k standard deviations from the mean) for Student's t with 3 degrees of freedom."""
    return 2 * stats.t(3).sf(k * sqrt(3))


def target_figure():
    grid = np.linspace(-2.6, 2.6, 301)
    x, y = np.meshgrid(grid, grid)
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 4.1))
    for ax, power, scale, name, color in (
        (axes[0], 1, 1.0, r"$f(x)=c\thinspace e^{-|x|}$", C.gray),
        (axes[1], 2, 0.5, r"$f(x)=c\thinspace e^{-x^2/2}$", C.blue),
        (axes[2], 4, 0.25, r"$f(x)=c\thinspace e^{-x^4/4}$", C.gray),
    ):
        logarithm = -scale * (np.abs(x) ** power + np.abs(y) ** power)
        levels = sorted(-scale * r**power for r in (0.5, 1, 1.5, 2))
        ax.contour(x, y, logarithm, levels=levels, colors=color, linewidths=2, linestyles="solid")
        ax.plot(0, 0, "+", color=C.ink, ms=11)
        ax.set_title(name, fontsize=14, loc="center")
        ax.set(aspect="equal", xticks=[-2, 0, 2], yticks=[-2, 0, 2], xlabel="horizontal error")
    axes[0].set_ylabel("vertical error")
    fig.tight_layout()
    save(fig, __file__, "target")


def parameters_figure():
    x = np.linspace(-4.5, 8, 700)
    fig, ax = plt.subplots(figsize=(9, 4.6))
    for mu, sigma, color, spot, side in (
        (0, 1, C.blue, (-1.0, 0.34), "right"),
        (4, 1, C.orange, (5.0, 0.34), "left"),
        (0, 0.5, C.aqua, (0.42, 0.7), "left"),
        (0, 2, C.violet, (-2.6, 0.135), "right"),
    ):
        ax.plot(x, density(x, mu, sigma), color=color)
        ax.plot([mu - sigma, mu + sigma], [density(mu + sigma, mu, sigma)] * 2, "o", ms=6, color=color)
        ax.text(*spot, f"μ = {mu}, σ = {sigma}", color=color, weight="bold", ha=side)
    ax.set(
        xlabel="x",
        ylabel="density",
        ylim=(0, 0.85),
        xlim=(-4.5, 8),
        title="μ moves the curve, σ stretches it",
    )
    save(fig, __file__, "parameters")


def bags_figure():
    fig, axes = plt.subplots(2, 1, figsize=(8.6, 5.2), sharex=True, sharey=True)
    x = np.linspace(490, 524, 600)
    for ax, sd, color in ((axes[0], OLD_SD, C.blue), (axes[1], NEW_SD, C.orange)):
        mean = needed_mean(sd)
        ax.plot(x, density(x, mean, sd), color=color)
        low = x[x <= LABEL]
        ax.fill_between(low, density(low, mean, sd), color=C.red, alpha=0.8, lw=0)
        ax.axvline(LABEL, color=C.ink, lw=1.2)
        ax.plot([mean, mean], [0, density(mean, mean, sd)], color=color, ls="--", lw=1.3)
        ax.annotate(
            "", (mean, 0.012), (LABEL, 0.012), arrowprops={"arrowstyle": "<->", "color": C.ink, "shrinkA": 0, "shrinkB": 0}
        )  # fmt: skip
        ax.text(mean, density(mean, mean, sd) + 0.007, f"mean {mean:.1f} g", color=color, ha="center")
        ax.text(524, 0.13, f"standard deviation {sd} g", color=color, weight="bold", ha="right")
        ax.set(ylabel="density", ylim=(0, 0.235), xlim=(490, 524.5))
        ax.text(499.6, 0.13, "1% of the bags\nbelow 500 g", color=C.red, ha="right", weight="bold")
    axes[1].set_xlabel("weight in grams")
    axes[0].set_title("What the scatter costs")
    fig.tight_layout()
    save(fig, __file__, "bags")


def qq_figure():
    rng = np.random.default_rng(21)
    n = 200
    z = stats.norm.ppf((np.arange(1, n + 1) - 0.5) / n)
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 4))
    for ax, data, name, color in (
        (axes[0], rng.normal(size=n), "normal data", C.blue),
        (axes[1], rng.exponential(size=n), "skewed to the right", C.orange),
        (axes[2], rng.standard_t(3, size=n), "heavy tails", C.violet),
    ):
        ax.plot([-3, 3], data.mean() + data.std(ddof=1) * np.array([-3, 3]), color=C.gray, lw=1.3)
        ax.plot(z, np.sort(data), "o", ms=4, color=color, alpha=0.7)
        ax.set(title=name, xlabel="normal quantile")
    axes[0].set_ylabel("sorted data")
    fig.tight_layout()
    save(fig, __file__, "qq")


def main():
    use_style()
    grid = np.linspace(-12, 12, 200_001)
    print("area under exp(-x^2/2):", np.trapezoid(np.exp(-(grid**2) / 2), grid), "=", sqrt(2 * pi))
    print("peak:", density(0), "relative height at 1 and 2 sd:", exp(-0.5), exp(-2))
    print(f"mean 505 g: P(X < 500) = {cdf(500, 505, OLD_SD):.4f}")
    for sd in (OLD_SD, NEW_SD):
        print(f"sd {sd} g: mean needed {needed_mean(sd):.2f} g")
    print(
        f"ten bags: sd {OLD_SD * sqrt(10):.2f} g, mean needed {needed_mean(OLD_SD / sqrt(10)):.2f} g per bag"
    )
    print("inside a circle of radius 1, sqrt(2):", 1 - exp(-0.5), 1 - exp(-1), " |x| < 1:", 2 * cdf(1) - 1)
    print("k   normal     t with 3 df, same variance")
    for k in (1, 2, 3, 4, 5):
        normal = 2 * stats.norm.sf(k)
        print(
            f"{k}   {normal:.2g}   {heavy_tail(k):.2g}   one in {1 / normal:,.0f} and {1 / heavy_tail(k):,.0f}"
        )
    x, y = box_muller(np.random.default_rng(2), 200_000)
    print(f"mean {x.mean():.3f}  sd {x.std():.3f}  correlation {np.corrcoef(x, y)[0, 1]:.3f}")
    print(f"|x| < 1: {np.mean(abs(x) < 1):.3f}  distance < 1: {np.mean(np.hypot(x, y) < 1):.3f}")
    print("half-width of the circle with 50%:", sqrt(2 * log(2)))
    target_figure()
    parameters_figure()
    bags_figure()
    qq_figure()


if __name__ == "__main__":
    main()
