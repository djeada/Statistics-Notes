"""Numbers and figures for notes/joint_distributions_and_covariance/covariance.md."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Takings of a made-up kiosk on five days, in tens of euros.
ICE = np.array([2, 5, 6, 8, 9])
UMBRELLAS = np.array([9, 4, 7, 3, 2])


def covariance(x, y):
    """Sample covariance: sum of the products of the deviations, divided by n - 1."""
    return np.sum((x - x.mean()) * (y - y.mean())) / (len(x) - 1)


def mixture_variance(w, var_x, var_y, cov):
    """Variance of w X + (1 - w) Y."""
    return w**2 * var_x + (1 - w) ** 2 * var_y + 2 * w * (1 - w) * cov


def best_share(var_x, var_y, cov):
    """The w for which w X + (1 - w) Y varies least."""
    return (var_y - cov) / (var_x + var_y - 2 * cov)


def variance_of_mean(n, rho):
    """Variance of the mean of n measurements with variance 1 and pairwise correlation rho."""
    return (1 + (n - 1) * rho) / n


def with_extra_day(x, y, extra=(30, 30)):
    """Covariance after one more day."""
    return covariance(np.append(x, extra[0]), np.append(y, extra[1]))


def draw_rectangles(ax, x, y, offsets, digits=0):
    """One rectangle per point, from the point to the centre; blue counts plus, red minus."""
    mx, my = np.mean(x), np.mean(y)
    for a, b, (dx, dy) in zip(x, y, offsets):
        area = (a - mx) * (b - my)
        colour = C.blue if area > 0 else C.red
        ax.fill([mx, a, a, mx], [my, my, b, b], color=colour, alpha=0.28, linewidth=0)
        label = f"{area:+.{digits}f}".replace("-", "−") if area else "0"
        ax.text(a + dx, b + dy, label, ha="center", va="center")
    ax.axvline(mx, color=C.gray, linewidth=1, linestyle="--")
    ax.axhline(my, color=C.gray, linewidth=1, linestyle="--")
    ax.plot(x, y, "o", color=C.ink)


def figure_rectangles():
    fig, ax = plt.subplots(figsize=(6.4, 5.4), layout="constrained")
    offsets = [(0, 0.45), (0, -0.45), (0.25, 0.35), (0, -0.45), (0.1, -0.45)]
    draw_rectangles(ax, ICE, UMBRELLAS, offsets)
    ax.text(6.08, 9.5, "mean 6", color=C.gray)
    ax.text(10, 5.12, "mean 5", color=C.gray, ha="right")
    ax.set(xlabel="ice cream (tens of euros)", ylabel="umbrellas (tens of euros)")
    ax.set(xlim=(1, 10), ylim=(1, 10), aspect="equal", title="Five days, five signed areas")
    save(fig, __file__, "rectangles")


def figure_zero():
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.3), layout="constrained")
    x = np.arange(-2, 3)
    draw_rectangles(left, x, x**2, [(0.25, 0.1), (-0.25, -0.2), (0.17, 0.25), (0.25, -0.2), (-0.25, 0.1)])
    left.set(
        title="$y=x^2$: the areas cancel", xlabel="$x$", ylabel="$y$", xlim=(-2.4, 2.4), ylim=(-0.5, 4.5)
    )
    rng = np.random.default_rng(3)
    u = np.tile(np.linspace(0.05, 1, 120), 2)
    noise = rng.normal(size=120)
    right.plot(u, u * np.r_[noise, -noise], "o", markersize=4, color=C.blue, alpha=0.7, markeredgewidth=0)
    right.axhline(0, color=C.gray, linewidth=1, linestyle="--")
    right.set(title="Only the spread depends on $x$ (simulated)", xlabel="$x$", ylabel="$y$")
    save(fig, __file__, "zero")


def figure_sums():
    var_x, var_y, cov = ICE.var(ddof=1), UMBRELLAS.var(ddof=1), covariance(ICE, UMBRELLAS)
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.3), layout="constrained")
    w = np.linspace(0, 1, 200)
    cases = [
        (-cov, C.gray, "covariance +7", 7.95),
        (0, C.blue, "covariance 0", 4.65),
        (cov, C.orange, "covariance −7", 1.45),
    ]
    for c, colour, label, height in cases:
        left.plot(w, mixture_variance(w, var_x, var_y, c), color=colour)
        best = best_share(var_x, var_y, c)
        left.plot(best, mixture_variance(best, var_x, var_y, c), "o", color=colour)
        left.text(0.5, height, label, ha="center")
    left.set(title="Variance of a mixture", xlabel="share $w$ of ice cream", ylabel="variance", ylim=(0, 9))
    n = np.arange(1, 51)
    for rho, colour in ((0.5, C.gray), (0.2, C.blue), (0, C.orange)):
        right.plot(n, variance_of_mean(n, rho), color=colour)
        right.text(50, variance_of_mean(50, rho) + 0.025, f"correlation {rho}", ha="right")
    right.set(
        title="Variance of a mean",
        xlabel="number of measurements $n$",
        ylabel="variance (one measurement = 1)",
    )
    right.set(ylim=(0, 1.02), xlim=(0, 51))
    save(fig, __file__, "sums")


def main():
    use_style()
    dx, dy = ICE - ICE.mean(), UMBRELLAS - UMBRELLAS.mean()
    print("products of the deviations:", dx * dy, "sum", np.sum(dx * dy))
    print("numpy:\n", np.cov(ICE, UMBRELLAS))
    total = ICE + UMBRELLAS
    print("sums:", total, "variance", total.var(ddof=1))
    cov, var_x, var_y = covariance(ICE, UMBRELLAS), ICE.var(ddof=1), UMBRELLAS.var(ddof=1)
    for c in (cov, 0, -cov):
        w = best_share(var_x, var_y, c)
        print(f"cov {c:+.0f}: best share {w:.3f}, variance {mixture_variance(w, var_x, var_y, c):.3f}")
    print(f"bound {np.sqrt(var_x * var_y):.2f}, correlation {cov / np.sqrt(var_x * var_y):.3f}")
    print(f"with np.var, which divides by n: {cov / np.sqrt(np.var(ICE) * np.var(UMBRELLAS)):.3f}")
    print(f"slope {cov / var_x:.3f}, variance left over {var_y - cov**2 / var_x:.3f}")
    print("variance of a mean of 10 with correlation 0.2:", variance_of_mean(10, 0.2))
    print(f"with a sixth day (30, 30): {with_extra_day(ICE, UMBRELLAS):.1f}")
    figure_rectangles()
    figure_zero()
    figure_sums()


if __name__ == "__main__":
    main()
