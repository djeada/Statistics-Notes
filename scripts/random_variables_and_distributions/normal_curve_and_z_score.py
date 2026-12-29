"""Numbers and figures for notes/random_variables_and_distributions/normal_curve_and_z_score.md.

python scripts/random_variables_and_distributions/normal_curve_and_z_score.py
"""

import sys
from math import factorial, pi, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Made-up heights of fathers in inches.
MU, SIGMA = 68.3, 1.8
NORMAL = stats.norm()
# Three distributions with mean 0 and standard deviation 1.
SHAPES = {
    "normal": stats.norm(),
    "uniform": stats.uniform(-sqrt(3), 2 * sqrt(3)),
    "exponential": stats.expon(-1),
}


def z_score(x):
    return (x - MU) / SIGMA


def height(share):
    """The height below which this share of the fathers lies."""
    return MU + NORMAL.ppf(share) * SIGMA


def area_from_zero(z, terms):
    """Integral of the density from 0 to z from its power series: a list of the terms."""
    return [(-1) ** k * z ** (2 * k + 1) / (2**k * factorial(k) * (2 * k + 1)) for k in range(terms)]


def within(distribution, k):
    return distribution.cdf(k) - distribution.cdf(-k)


def beyond_two_sd_of_a_sample(n):
    """P(a new value lies more than 2 s from the mean of n earlier normal values)."""
    return 2 * stats.t(n - 1).sf(2 / sqrt(1 + 1 / n))


def rulers_figure():
    z = np.linspace(-3.6, 3.6, 600)
    fig, ax = plt.subplots(figsize=(10, 5.6))
    for k, alpha in ((3, 0.16), (2, 0.24), (1, 0.36)):
        inside = z[abs(z) <= k]
        ax.fill_between(inside, NORMAL.pdf(inside), color=C.blue, alpha=alpha, lw=0)
    ax.plot(z, NORMAL.pdf(z), color=C.blue)
    white = {"facecolor": "white", "edgecolor": "none", "pad": 1.2}
    for k, y in ((1, 0.13), (2, 0.06), (3, 0.0145)):
        ax.annotate(
            "", (-k, y), (k, y), arrowprops={"arrowstyle": "<->", "color": C.ink, "shrinkA": 0, "shrinkB": 0}
        )
        ax.text(0, y + 0.005, f"{within(NORMAL, k):.2%}", ha="center", weight="bold")
    for row, name, label in (
        (-0.05, "height in inches", lambda k: f"{MU + k * SIGMA:.1f}"),
        (-0.115, "z-score", lambda k: f"{k}".replace("-", "−")),
        (-0.18, "share below", lambda k: f"{NORMAL.cdf(k):.2%}" if abs(k) == 3 else f"{NORMAL.cdf(k):.1%}"),
    ):
        ax.plot([-3.6, 3.6], [row, row], color=C.gray, lw=1.2, clip_on=False)
        for k in range(-3, 4):
            ax.plot([k, k], [row - 0.006, row + 0.006], color=C.gray, lw=1.4)
            ax.text(k, row - 0.014, label(k), ha="center", va="top", bbox=white)
        ax.text(-3.8, row, name, ha="right", va="center", color=C.gray)
    for k in range(-3, 4):
        ax.plot([k, k], [-0.18, NORMAL.pdf(k)], color=C.light, lw=0.9, zorder=0)
    ax.set(xlim=(-3.65, 3.65), ylim=(-0.21, 0.41))
    ax.set_axis_off()
    save(fig, __file__, "rulers")


def areas_figure():
    x = np.linspace(MU - 3.6 * SIGMA, MU + 3.6 * SIGMA, 600)
    curve = stats.norm(MU, SIGMA).pdf(x)
    low, high = 67.4, 71.9
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.3), sharey=True)
    for ax, mask, color, title in (
        (axes[0], x <= high, C.blue, f"below 71.9: {NORMAL.cdf(2):.4f}"),
        (axes[1], x <= low, C.red, f"below 67.4: {NORMAL.cdf(-0.5):.4f}"),
        (axes[2], (x >= low) & (x <= high), C.violet, f"between: {NORMAL.cdf(2) - NORMAL.cdf(-0.5):.4f}"),
    ):
        ax.plot(x, curve, color=C.gray, lw=1.5)
        ax.fill_between(x[mask], curve[mask], color=color, alpha=0.55, lw=0)
        ax.set_title(title, color=color)
        ax.set(xticks=[low, high], yticks=[], ylim=(0, 0.24), xlabel="height in inches")
        ax.spines["left"].set_visible(False)
        ax.grid(False)
    fig.tight_layout(w_pad=4)
    for left, right, sign in ((axes[0], axes[1], "−"), (axes[1], axes[2], "=")):
        gap = (left.get_position().x1 + right.get_position().x0) / 2
        fig.text(gap, 0.52, sign, fontsize=24, ha="center", va="center", color=C.ink)
    save(fig, __file__, "areas")


def shapes_figure():
    fig, axes = plt.subplots(3, 1, figsize=(8.4, 6), sharex=True)
    z = np.linspace(-3.2, 5, 1641)
    for ax, (name, x), color in zip(axes, SHAPES.items(), (C.blue, C.aqua, C.orange), strict=True):
        density = x.pdf(z)
        ax.plot(z, density, color=color)
        tail = z >= 2
        ax.fill_between(z[tail], density[tail], color=C.red, alpha=0.75, lw=0)
        ax.axvline(2, color=C.ink, lw=1.1, ls="--")
        ax.set(ylim=(0, 1.12 * density.max()), yticks=[], xlim=(-3.2, 5))
        ax.spines["left"].set_visible(False)
        ax.text(-3.15, 0.78 * density.max(), name, color=color, weight="bold", fontsize=13)
        ax.text(2.12, 0.55 * density.max(), f"above z = 2: {x.sf(2):.1%}", color=C.red, weight="bold")
    axes[-1].set_xlabel("z-score")
    axes[0].set_title("The same z-score in three distributions")
    fig.tight_layout()
    save(fig, __file__, "shapes")


def main():
    use_style()
    for x in (71.9, 67.4):
        print(f"{x} in: z = {z_score(x):.2f}, share below {NORMAL.cdf(z_score(x)):.4f}")
    print(f"between: {NORMAL.cdf(2) - NORMAL.cdf(-0.5):.4f}")
    print(
        f"30th percentile: z = {NORMAL.ppf(0.3):.4f}, {height(0.3):.3f} in, with z = -0.52 {MU - 0.52 * SIGMA:.3f}"
    )
    print(f"central 90%: {height(0.05):.2f} to {height(0.95):.2f}")
    print("quantiles:", {q: round(float(NORMAL.ppf(q)), 3) for q in (0.9, 0.95, 0.975, 0.99, 0.995)})
    terms = area_from_zero(0.5, 4)
    print("series for z = 0.5:", np.round(terms, 5), sum(terms), sum(terms) / sqrt(2 * pi))
    print("within 1, 2, 3 standard deviations:")
    for name, x in SHAPES.items():
        print(f"  {name:12}", [round(float(within(x, k)), 4) for k in (1, 2, 3)], f"above 2: {x.sf(2):.4f}")
    print(
        f"new value beyond 2 s after 10 values: {beyond_two_sd_of_a_sample(10):.3f}, normal {2 * NORMAL.sf(2):.3f}"
    )
    print("two groups half a standard deviation apart:")
    for cut in (0, 2, 3):
        print(f"  above {cut}: ratio {NORMAL.sf(cut - 0.5) / NORMAL.sf(cut):.2f}")
    rulers_figure()
    areas_figure()
    shapes_figure()


if __name__ == "__main__":
    main()
