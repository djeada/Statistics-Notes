"""Numbers and figures for notes/joint_distributions_and_covariance/joint_distributions.md."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import BLUES, C, save, use_style

# The cafe: rows x = 0, 1 (coffee), columns y = 0, 1 (cake).
CAFE = np.array([[0.4, 0.1], [0.2, 0.3]])
PRICES = (3, 4)  # euros for a coffee and for a cake

# Two exam marks, jointly normal: mean, standard deviation, correlation.
MEAN, SD, RHO = 60, 10, 0.6


def marginals(p):
    """Distribution of X (row sums) and of Y (column sums)."""
    return p.sum(axis=1), p.sum(axis=0)


def table_with_overlap(q, px=0.5, py=0.4):
    """The only 2x2 table with P(X=1) = px, P(Y=1) = py and P(X=1, Y=1) = q."""
    return np.array([[1 - px - py + q, py - q], [px - q, q]])


def expectation(p, g):
    """E[g(X, Y)] for a table whose rows and columns are the values 0, 1, 2, ..."""
    x, y = np.indices(p.shape)
    return float(np.sum(g(x, y) * p))


def arrival_cdf(x, y):
    """F(x, y) = P(second arrival <= x, first arrival <= y) for 0 <= y <= x <= 1."""
    return 2 * x * y - y**2


def rectangle(cdf, a, b, c, d):
    """P(a < X <= b, c < Y <= d) from the joint distribution function."""
    return cdf(b, d) - cdf(a, d) - cdf(b, c) + cdf(a, c)


def conditional_normal(x, mean=MEAN, sd=SD, rho=RHO):
    """Mean and standard deviation of Y given X = x for two marks with equal mean and spread."""
    return mean + rho * (x - mean), sd * np.sqrt(1 - rho**2)


def figure_overlaps():
    """Column widths are P(X = x), heights inside a column are P(Y = y | X = x)."""
    cases = [
        (0.0, "never both"),
        (0.2, "independent"),
        (0.3, "the café"),
        (0.4, "as often as possible"),
    ]
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.7), sharey=True, layout="constrained")
    for ax, (q, title) in zip(axes, cases):
        p = table_with_overlap(q)
        px = p.sum(axis=1)
        left = 0
        for x in (0, 1):
            share = p[x, 1] / px[x]
            ax.bar(left, share, px[x], align="edge", color=C.orange, edgecolor="white", linewidth=2)
            ax.bar(
                left, 1 - share, px[x], bottom=share, align="edge", color="#cfe2f9", edgecolor="white", lw=2
            )
            for y, middle in ((1, share / 2), (0, (1 + share) / 2)):
                if p[x, y] > 0:
                    ax.text(left + px[x] / 2, middle, f"{p[x, y]:.1f}", ha="center", va="center", color=C.ink)
            left += px[x]
        ax.set(title=title, xlim=(0, 1), ylim=(0, 1), xticks=(0.25, 0.75))
        ax.set_xticklabels(["no coffee", "coffee"])
        ax.grid(False)
        ax.tick_params(length=0)
        ax.spines[:].set_visible(False)
    axes[0].set(ylabel="share of the column", yticks=(0, 0.5, 1))
    fig.supxlabel("orange: buys a cake     blue: buys no cake", color=C.gray, fontsize=11)
    save(fig, __file__, "same_marginals")


def figure_arrivals():
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.6), layout="constrained")
    left.fill([0, 1, 1], [0, 0, 1], color="#cfe2f9")
    left.fill([0, 1 / 4, 1, 1], [0, 0, 3 / 4, 1], color=C.orange, alpha=0.45, linewidth=0)
    left.text(0.70, 0.60, "less than 15 minutes\napart: 0.4375", ha="center", va="center", rotation=42)
    left.text(0.30, 0.72, "impossible:\nthe first cannot be\nafter the second", ha="center", color=C.gray)
    left.plot([0.5, 0.5], [0, 0.5], color=C.violet, linewidth=3)
    left.text(0.53, 0.05, "given $x=1/2$, the first\nis uniform on (0, 1/2)", fontsize=9.5)
    left.set(
        title="Joint density: 2 on the triangle",
        xlabel="second arrival $x$ (hours)",
        ylabel="first arrival $y$ (hours)",
    )
    left.set(xlim=(0, 1), ylim=(0, 1), aspect="equal")
    t = np.array([0, 1])
    right.plot(t, 2 * t, color=C.blue)
    right.plot(t, 2 * (1 - t), color=C.orange)
    right.text(0.82, 1.78, "second arrival\n$2x$", ha="right")
    right.text(0.18, 1.78, "first arrival\n$2(1-y)$")
    right.plot([2 / 3, 1 / 3], [4 / 3, 4 / 3], "o", color=C.ink)
    right.text(2 / 3 + 0.03, 4 / 3 - 0.06, "mean 2/3")
    right.text(1 / 3 - 0.03, 4 / 3 - 0.06, "mean 1/3", ha="right")
    right.set(title="Marginal densities", xlabel="hours after opening", ylabel="density")
    right.set(xlim=(0, 1), ylim=(0, 2.1))
    save(fig, __file__, "arrivals")


def figure_normal():
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.6), layout="constrained")
    grid = np.linspace(28, 98, 300)
    x, y = np.meshgrid(grid, grid)
    centre, spread = conditional_normal(x)
    density = norm.pdf(x, MEAN, SD) * norm.pdf(y, centre, spread)
    peak = density.max()
    left.contourf(
        x, y, density, levels=peak * np.array([0.01, 0.05, 0.15, 0.35, 0.6, 0.85, 1.01]), cmap=BLUES
    )
    left.plot(grid, conditional_normal(grid)[0], color=C.orange)
    left.text(35, 40.5, "$E[Y|X=x]$", color=C.ink, ha="center", va="top")
    for mark, colour, side in ((60, C.ink, "right"), (80, C.red, "left")):
        m, s = conditional_normal(mark)
        left.plot([mark, mark], [m - 2 * s, m + 2 * s], color=colour, linewidth=2.5)
        left.plot(mark, m, "o", color=colour)
        heights = norm.pdf(grid, m, s)
        right.plot(grid, heights, color=colour)
        right.text(m + (3 if side == "left" else -3), 0.0495, f"mathematics {mark}", ha=side)
    right.plot(grid, norm.pdf(grid, MEAN, SD), color=C.gray, linestyle="--")
    right.text(43, 0.0165, "all students", ha="right", color=C.gray)
    left.set(title="Joint density", xlabel="mark in mathematics", ylabel="mark in physics", aspect="equal")
    left.set(xlim=(28, 92), ylim=(28, 92), xticks=range(30, 91, 10), yticks=range(30, 91, 10))
    right.set(
        title="Physics marks", xlabel="mark in physics", ylabel="density", xlim=(28, 98), ylim=(0, 0.056)
    )
    save(fig, __file__, "normal")


def main():
    use_style()
    px, py = marginals(CAFE)
    print("P(X=x):", px, " P(Y=y):", py)
    print("Y given X, row by row:\n", CAFE / px[:, None])
    print("X given Y, column by column:\n", CAFE / py)
    print("E[XY] =", expectation(CAFE, lambda x, y: x * y))
    coffee, cake = PRICES
    for name, p in (("cafe", CAFE), ("independent", np.outer(px, py))):
        mean = expectation(p, lambda x, y: coffee * x + cake * y)
        square = expectation(p, lambda x, y: (coffee * x + cake * y) ** 2)
        print(f"receipt, {name}: mean {mean:.2f}, variance {square - mean**2:.2f}")
    print("P(1/2 < X <= 3/4, 1/4 < Y <= 1/2) =", rectangle(arrival_cdf, 0.5, 0.75, 0.25, 0.5))
    m, s = conditional_normal(80)
    print(f"physics given mathematics 80: mean {m:.0f}, sd {s:.0f}, P(> 80) = {norm.sf(80, m, s):.4f}")
    print(f"P(physics > 80) for everybody: {norm.sf(80, MEAN, SD):.4f}")
    figure_overlaps()
    figure_arrivals()
    figure_normal()


if __name__ == "__main__":
    main()
