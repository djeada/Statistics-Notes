"""Numbers and figures for notes/spatial_statistics/point_processes.md.

python scripts/spatial_statistics/point_processes.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle
from scipy.optimize import brentq
from scipy.spatial.distance import cdist
from scipy.stats import poisson

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Five made-up trees in a plot of 10 by 10 m, for the calculation by hand.
FIVE = np.array([[1.2, 3.0], [2.5, 7.1], [4.8, 4.4], [6.3, 8.2], [8.1, 2.7]])
SIDE = 100.0  # the large plot is one hectare
N = 90
PARENTS, CHILDREN, SPREAD = 0.003, 3.3, 4.0  # seed trees per square meter, young trees per seed tree, SD in m
SLOPE = 2.5  # the intensity of the shaded plot falls like exp(-SLOPE x / 100)
RADII = np.arange(0.5, 25.01, 0.5)


def clustered(seed=1):
    """Thomas process: unseen seed trees, each with a Poisson number of normally scattered young trees."""
    rng = np.random.default_rng(seed)
    margin = 5 * SPREAD  # seed trees outside the plot have young trees inside
    count = rng.poisson(PARENTS * (SIDE + 2 * margin) ** 2)
    parents = rng.uniform(-margin, SIDE + margin, (count, 2))
    children = np.repeat(parents, rng.poisson(CHILDREN, count), axis=0)
    children = children + rng.normal(0, SPREAD, children.shape)
    return children[np.all((children >= 0) & (children <= SIDE), axis=1)]


def uniform(rng, n=N):
    return rng.uniform(0, SIDE, (n, 2))


def spaced(rng, n=N, gap=6.0):
    """Uniform proposals, kept only if no tree stands closer than ``gap``."""
    trees = np.empty((0, 2))
    while len(trees) < n:
        new = rng.uniform(0, SIDE, (1, 2))
        if len(trees) == 0 or cdist(trees, new).min() >= gap:
            trees = np.vstack([trees, new])
    return trees


def graded(rng, n=N, slope=SLOPE):
    """n independent trees whose density falls from west to east like exp(-slope x / 100)."""
    u, y = rng.uniform(size=(2, n))
    x = u if abs(slope) < 1e-9 else -np.log1p(-u * -np.expm1(-slope)) / slope
    return SIDE * np.column_stack([x, y])


def patterns():
    """Three maps with 90 trees each, and a fourth with a gradient."""
    return {
        "clustered": clustered(),
        "random": uniform(np.random.default_rng(6)),
        "spaced": spaced(np.random.default_rng(3)),
        "graded": graded(np.random.default_rng(8)),
    }


def nearest(points):
    d = cdist(points, points)
    np.fill_diagonal(d, np.inf)
    return d.min(axis=1)


def ripley_k(points, radii, side, corrected=True):
    """K with translation weights: |W| / (n (n - 1)) times the weighted number of ordered pairs."""
    n = len(points)
    i, j = np.triu_indices(n, 1)
    step = np.abs(points[i] - points[j])
    h = np.hypot(*step.T)
    weight = side**2 / np.prod(side - step, axis=1) if corrected else np.ones(len(h))
    order = np.argsort(h)
    total = np.concatenate([[0], np.cumsum(weight[order])])
    return 2 * side**2 / (n * (n - 1)) * total[np.searchsorted(h[order], radii, side="right")]


def excess(points, radii=RADII):
    """L(r) - r: zero on average for complete spatial randomness."""
    return np.sqrt(ripley_k(points, radii, SIDE) / np.pi) - radii


def simulate(draw, repeats=999, seed=1):
    rng = np.random.default_rng(seed)
    return np.array([excess(draw(rng)) for _ in range(repeats)])


def global_band(curves, level=0.95):
    """Half width of a band that ``level`` of the curves never leave, and the largest deviation of each."""
    deviation = np.abs(curves - curves.mean(axis=0)).max(axis=1)
    return np.quantile(deviation, level), deviation


def global_p(curve, curves):
    largest = np.abs(curve - curves.mean(axis=0)).max()
    return (1 + np.sum(global_band(curves)[1] >= largest)) / (len(curves) + 1)


def fit_slope(points):
    """Maximum likelihood for the density exp(-b x / 100): the model mean of x must equal the observed one."""

    def gap(b):
        return (1 / b - 1 / np.expm1(b)) - points[:, 0].mean() / SIDE

    return brentq(gap, 1e-6, 20) if points[:, 0].mean() < SIDE / 2 else brentq(gap, -20, -1e-6)


def squares(points, cell=10.0):
    """Number of trees in each square of the plot."""
    edges = np.arange(0, SIDE + cell / 2, cell)
    return np.histogram2d(*points.T, bins=[edges, edges])[0].astype(int).ravel()


def thomas_k(r):
    return np.pi * r**2 + (1 - np.exp(-(r**2) / (4 * SPREAD**2))) / PARENTS


def plot_map(ax, points, title, color=C.blue):
    ax.plot(*points.T, "o", color=color, ms=4.5)
    ax.set(
        title=title, xlim=(0, SIDE), ylim=(0, SIDE), aspect="equal", xticks=[0, 50, 100], yticks=[0, 50, 100]
    )
    ax.set_xlabel("m")
    ax.grid(False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(True)


def draw_patterns(maps):
    fig, axes = plt.subplots(1, 3, figsize=(11, 4))
    for ax, name, title in zip(axes, ("random", "clustered", "spaced"), ("Plot 1", "Plot 2", "Plot 3")):
        plot_map(ax, maps[name], title)
    axes[0].set_ylabel("m")
    fig.tight_layout()
    save(fig, __file__, "patterns")


def draw_nearest(maps):
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    r = np.linspace(0, 14, 300)
    sims = np.random.default_rng(4)
    curves = np.array([np.mean(nearest(uniform(sims))[:, None] <= r, axis=0) for _ in range(999)])
    ax.fill_between(r, *np.quantile(curves, [0.025, 0.975], axis=0), color=C.gray, alpha=0.18, lw=0)
    ax.plot(r, 1 - np.exp(-N / SIDE**2 * np.pi * r**2), color=C.gray, ls="--", lw=1.5)
    for name, color in (("clustered", C.blue), ("spaced", C.aqua)):
        d = np.sort(nearest(maps[name]))
        ax.step(np.concatenate([[0], d, [14]]), np.append(np.arange(N + 1), N) / N, where="post", color=color)
    ax.text(2.2, 0.47, "plot 2", color=C.blue, ha="right")
    ax.text(7.4, 0.42, "plot 3", color=C.aqua)
    ax.annotate(
        "pure chance: formula (dashed)\nand 95% of 999 simulated plots",
        (9.2, 0.87), (9.3, 0.64), color=C.gray, va="center", arrowprops={"arrowstyle": "-", "color": C.gray},
    )  # fmt: skip
    ax.set(
        title="Share of trees whose nearest neighbor is within $r$",
        xlabel="distance $r$ (m)",
        ylabel="$G(r)$",
        xlim=(0, 14),
        ylim=(0, 1.02),
    )
    save(fig, __file__, "nearest")


def draw_edges():
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 5))
    for ax in axes:
        ax.add_patch(Rectangle((0, 0), 10, 10, fill=False, ec=C.ink, lw=1.5, zorder=3))
        ax.plot(*FIVE.T, "o", color=C.blue, zorder=5)
        for k, (x, y) in enumerate(FIVE, 1):
            ax.annotate(
                str(k), (x, y), (6, 6), textcoords="offset points", color=C.ink, weight="bold", zorder=6
            )
        ax.set(aspect="equal", xlabel="m", ylabel="m")
        ax.grid(False)
    ax = axes[0]
    ax.add_patch(Circle(FIVE[0], 4, fc=C.red, alpha=0.22, lw=0))
    ax.add_patch(Rectangle((0, 0), 10, 10, fc="white", lw=0, zorder=1))
    ax.add_patch(Circle(FIVE[0], 4, fc=C.blue, alpha=0.12, lw=0, zorder=2, clip_on=True))
    ax.add_patch(Circle(FIVE[0], 4, fill=False, ec=C.blue, lw=1.5, zorder=4))
    ax.plot(*FIVE[[0, 2]].T, color=C.blue, lw=1.3, zorder=4)
    ax.text(-3.0, -1.9, "nobody looked here", color=C.red)
    ax.set(title="Trees within 4 m of tree 1", xlim=(-3.4, 11), ylim=(-2.6, 11))
    ax = axes[1]
    dx, dy = np.abs(FIVE[2] - FIVE[0])
    ax.add_patch(Rectangle((-dx, -dy), 10, 10, fill=False, ec=C.orange, lw=1.5, ls="--"))
    ax.add_patch(Rectangle((0, 0), 10 - dx, 10 - dy, fc=C.orange, alpha=0.16, lw=0))
    ax.annotate("", FIVE[2], FIVE[0], arrowprops={"arrowstyle": "->", "color": C.orange, "lw": 2}, zorder=4)
    ax.text(
        3.2,
        1.3,
        f"start here:\n{(10 - dx) * (10 - dy):.0f} of 100 m²",
        color=C.orange,
        ha="center",
        va="center",
    )
    ax.set(title="Where the step from 1 to 3 stays inside", xlim=(-4.2, 11), ylim=(-2.6, 11))
    fig.tight_layout()
    save(fig, __file__, "edges")


def draw_envelope(maps, chance):
    fig, ax = plt.subplots(figsize=(8, 4.8))
    low, high = np.quantile(chance, [0.025, 0.975], axis=0)
    half, _ = global_band(chance)
    ax.fill_between(RADII, low, high, color=C.gray, alpha=0.22, lw=0)
    for sign in (-1, 1):
        ax.plot(RADII, chance.mean(axis=0) + sign * half, color=C.gray, ls="--", lw=1.4)
    ax.plot(RADII, excess(maps["clustered"]), color=C.blue)
    ax.plot(RADII, excess(maps["random"]), color=C.violet)
    ax.plot(RADII, excess(maps["spaced"]), color=C.aqua)
    ax.plot(RADII, np.sqrt(thomas_k(RADII) / np.pi) - RADII, color=C.orange, lw=1.4, ls=":")
    ax.text(4.4, 2.6, "plot 2", color=C.blue, ha="right")
    ax.text(16.5, 3.05, "formula for the seed trees", color=C.orange)
    ax.text(3.3, -4.0, "plot 3", color=C.aqua, ha="right")
    ax.text(25.3, excess(maps["random"])[-1], "plot 1", color=C.violet, va="center")
    ax.text(13, -2.45, "dashed: 95% of simulated plots\nstay inside everywhere", color=C.gray, va="center")
    ax.text(25.3, high[-1] - 0.45, "95% at\neach $r$", color=C.gray, va="center")
    ax.set(title="Too many or too few neighbors within $r$", xlabel="distance $r$ (m)", ylabel="$L(r)-r$ (m)")
    ax.set(xlim=(0, 25), ylim=(-5, 4.5))
    save(fig, __file__, "envelope")


def draw_gradient(maps, chance, fitted):
    fig, axes = plt.subplots(2, 2, figsize=(10, 8.2), gridspec_kw={"width_ratios": [1, 1.5]})
    for row, name, title in ((0, "clustered", "Plot 2"), (1, "graded", "Plot 4")):
        points, sims = maps[name], fitted[name]
        ax = axes[row, 0]
        plot_map(ax, points, title)
        ax.set_ylabel("m")
        ax = axes[row, 1]
        for curves, color in ((chance, C.gray), (sims, C.orange)):
            middle, half = curves.mean(axis=0), global_band(curves)[0]
            ax.fill_between(RADII, middle - half, middle + half, color=color, alpha=0.2, lw=0)
        ax.plot(RADII, excess(points), color=C.blue)
        ax.set(title="$L(r)-r$ with two reference bands", xlabel="distance $r$ (m)", ylabel="m")
        ax.set(xlim=(0, 25), ylim=(-2.5, 8.6))
    axes[0, 1].text(24.5, -1.75, "bands: equal density everywhere (gray)\nand fitted gradient (orange)",
                    ha="right", va="center", color=C.gray, fontsize=10)  # fmt: skip
    axes[1, 1].text(16, 0.15, "equal density", color=C.gray, va="center")
    axes[1, 1].text(12.5, 7.2, "fitted gradient", color=C.orange, va="center", ha="right")
    fig.tight_layout()
    save(fig, __file__, "gradient")


def main():
    use_style()
    step = np.abs(FIVE[:, None] - FIVE[None])
    h = np.hypot(step[..., 0], step[..., 1])
    overlap = np.prod(10 - step, axis=2)
    for i, j in zip(*np.triu_indices(5, 1)):
        print(
            f"trees {i + 1}, {j + 1}: distance {h[i, j]:.3f}, overlap {overlap[i, j]:.2f}, weight {100 / overlap[i, j]:.4f}"
        )
    for r in (3.5, 4):
        raw, right = ripley_k(FIVE, [r], 10, False)[0], ripley_k(FIVE, [r], 10)[0]
        print(
            f"r = {r}: K raw {raw:.2f}, corrected {right:.2f}, chance {np.pi * r**2:.2f}; L {(right / np.pi) ** 0.5:.3f}"
        )
    maps = patterns()
    print("trees:", {k: len(p) for k, p in maps.items()})
    count = squares(maps["clustered"])
    expected = 100 * poisson.pmf(range(4), 0.9)
    print("squares with 0, 1, 2, 3, 4+ trees:", np.bincount(np.minimum(count, 4)), "expected", expected.round(1),
          round(100 - expected.sum(), 1), "max", count.max(), "variance", count.var(ddof=1).round(3))  # fmt: skip
    rate = N / SIDE**2
    print("mean nearest neighbor by formula", 0.5 / rate**0.5, "G(3) =", 1 - np.exp(-rate * np.pi * 9))
    for name in ("random", "clustered", "spaced"):
        d = nearest(maps[name])
        print(f"  {name}: mean {d.mean():.3f}, within 3 m: {np.sum(d <= 3)}, smallest {d.min():.2f}")
    rng = np.random.default_rng(2)
    mean = np.array([nearest(uniform(rng)).mean() for _ in range(9999)])
    print(
        "  simulated plots: mean",
        mean.mean(),
        "SD",
        mean.std(),
        "as small as plot 2:",
        np.sum(mean <= nearest(maps["clustered"]).mean()),
    )
    chance = simulate(uniform)
    print(
        "half width of the global band",
        global_band(chance)[0],
        "pointwise at 10 m",
        np.quantile(chance[:, 19], [0.025, 0.975]),
    )
    more = simulate(uniform, repeats=2000, seed=5)
    low, high = np.quantile(chance, [0.025, 0.975], axis=0)
    print(
        "chance to leave the pointwise band somewhere:", np.mean(np.any((more < low) | (more > high), axis=1))
    )
    for name in ("random", "clustered", "spaced"):
        e = excess(maps[name])
        print(
            f"  {name}: L - r at 5, 10, 20 m {e[[9, 19, 39]].round(2)}, largest {np.abs(e).max():.2f} at {RADII[np.abs(e).argmax()]}, p {global_p(e, chance):.3f}"
        )
    for r in (10.0, 20.0):
        g = np.exp(-(r**2) / 64) / (4 * np.pi * PARENTS * SPREAD**2)
        print(
            f"seed tree formula at {r}: g - 1 = {g:.4f}, K {thomas_k(r):.1f} against {np.pi * r**2:.1f}, L - r {(thomas_k(r) / np.pi) ** 0.5 - r:.2f}"
        )
    fitted = {}
    for name in ("clustered", "graded"):
        slope = fit_slope(maps[name])
        fitted[name] = simulate(lambda rng, b=slope: graded(rng, slope=b))
        e = excess(maps[name])
        print(
            f"{name}: fitted slope {slope:.2f}, west half {np.sum(maps[name][:, 0] < 50)}, p for equal density {global_p(e, chance):.3f}, p for the gradient {global_p(e, fitted[name]):.3f}"
        )
    draw_patterns(maps)
    draw_nearest(maps)
    draw_edges()
    draw_envelope(maps, chance)
    draw_gradient(maps, chance, fitted)


if __name__ == "__main__":
    main()
