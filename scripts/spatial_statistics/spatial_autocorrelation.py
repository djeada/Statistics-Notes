"""Numbers and figures for notes/spatial_statistics/spatial_autocorrelation.md."""

import sys
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from spatial_data_and_distance import (
    DISTRICTS,
    TEMPERATURE_NORM,
    colour_legend,
    draw_cells,
    empty_map,
    scale_bar,
)
from spatial_weights import CENTRES, HEAT, all_arrangements, grid_weights, moran, row_standardize
from statviz import DIVERGING, C, save, use_style

LINKS = grid_weights(3, 3)  # ones for a common side
MEANS = row_standardize(LINKS)
QUADRANTS = {"warm among warm": C.red, "cool among cool": C.blue, "cool among warm": "#a9cdf6"}


# Statistics -----------------------------------------------------------------------------------------------


def geary(values, weights):
    """Geary's C of one map, or of many maps in the rows of `values`."""
    x = np.atleast_2d(np.asarray(values, dtype=float))
    n, i, j = x.shape[1], *np.nonzero(weights)
    squares = (x[:, i] - x[:, j]) ** 2 @ weights[i, j]
    result = (n - 1) * squares / (2 * weights.sum() * np.sum((x - x.mean(axis=1)[:, None]) ** 2, axis=1))
    return result if np.ndim(values) > 1 else result[0]


def local_moran(values, weights):
    z = values - np.mean(values)
    return z * (weights @ z) / np.mean(z**2)


def limits(weights):
    """Smallest and largest Moran's I that any map can have with these weights."""
    n = len(weights)
    basis = np.linalg.svd(np.ones((1, n)))[2][1:].T  # orthonormal vectors with mean zero
    eigenvalues = np.linalg.eigvalsh(basis.T @ (weights + weights.T) @ basis / 2)
    return n / weights.sum() * eigenvalues[[0, -1]]


def exact_local_p(values, weights):
    """Hold each value fixed and try every choice of neighbours among the other values.

    One-sided, in the direction of the observed sign of the local statistic.
    """
    z = values - np.mean(values)
    result = []
    for i in range(len(z)):
        others = np.delete(z, i)
        k = int(np.count_nonzero(weights[i]))
        observed = weights[i] @ z
        chance = np.array([np.mean(c) for c in combinations(others, k)])
        extreme = chance >= observed - 1e-9 if observed > 0 else chance <= observed + 1e-9
        result.append((np.mean(extreme), len(chance)))
    return np.array(result)


def random_local_p(values, weights, draws=9999, seed=0):
    """Two-sided Monte Carlo version for larger maps with row-standardised neighbour weights."""
    rng = np.random.default_rng(seed)
    z = values - np.mean(values)
    result = np.empty(len(z))
    for i in range(len(z)):
        others = np.delete(z, i)
        k = int(np.count_nonzero(weights[i]))
        picks = rng.integers(0, len(others), size=(draws, k))
        while True:
            ordered = np.sort(picks, axis=1)
            twice = (ordered[:, 1:] == ordered[:, :-1]).any(axis=1)
            if not twice.any():
                break
            picks[twice] = rng.integers(0, len(others), size=(int(twice.sum()), k))
        chance = others[picks].mean(axis=1)
        observed = weights[i] @ z
        above, below = np.sum(chance >= observed), np.sum(chance <= observed)
        result[i] = min(1, 2 * (min(above, below) + 1) / (draws + 1))
    return result


def benjamini_hochberg(p, level=0.05):
    """True where the hypothesis is rejected at this false discovery rate."""
    order = np.argsort(p)
    passed = np.nonzero(p[order] <= level * np.arange(1, len(p) + 1) / len(p))[0]
    reject = np.zeros(len(p), dtype=bool)
    if len(passed):
        reject[order[: passed[-1] + 1]] = True
    return reject


def residual_moran(X, y, weights, repetitions=20000, seed=8):
    """Moran's I of regression residuals, its expectation for independent errors, and a simulated p-value."""
    n, k = X.shape
    M = np.eye(n) - X @ np.linalg.pinv(X)  # turns any outcome into its residuals
    observed = moran_of_residuals(M @ y, weights)
    expected = n / weights.sum() * np.trace(M @ weights) / (n - k)
    simulated = np.random.default_rng(seed).normal(size=(repetitions, n)) @ M
    return observed, expected, np.mean(moran_of_residuals(simulated, weights) >= observed)


def moran_of_residuals(e, weights):
    return e.shape[-1] / weights.sum() * np.sum((e @ weights) * e, axis=-1) / np.sum(e**2, axis=-1)


def noise_and_patch(side=15, seed=3):
    """Two simulated maps: pure noise, and the same noise plus a warm patch of 5 x 5 cells."""
    noise = np.random.default_rng(seed).normal(size=(side, side))
    patch = np.zeros((side, side))
    patch[8:13, 2:7] = 2.5
    return noise, noise + patch


# Figures --------------------------------------------------------------------------------------------------


def figure_links(z):
    """The deviations from the mean and the product on each link."""
    fig, ax = plt.subplots(figsize=(5.6, 5.4), layout="constrained")
    empty_map(ax)
    draw_cells(ax, HEAT.reshape(3, 3), DIVERGING, TEMPERATURE_NORM)
    for i in range(9):
        for j in range(i + 1, 9):
            if LINKS[i, j]:
                product = z[i] * z[j]
                colour = C.ink if product > 0 else C.gray
                ax.plot(
                    *CENTRES[[i, j]].T, color=colour, linewidth=2.2, linestyle="-" if product > 0 else ":"
                )
                ax.text(
                    *CENTRES[[i, j]].mean(axis=0),
                    f"{product:+.0f}".replace("-", "−"),
                    ha="center",
                    va="center",
                    bbox={"boxstyle": "round,pad=0.25", "facecolor": "white", "edgecolor": colour},
                )
    ax.plot(*CENTRES.T, "o", markersize=33, color="white", markeredgecolor=C.ink)
    for (x, y), letter, value in zip(CENTRES, DISTRICTS, z):
        label = f"{letter}\n{value:+.0f}".replace("-", "−")
        ax.text(x, y, label, ha="center", va="center", zorder=5, linespacing=1.05)
    ax.set_title("Deviations from 27 °C and products of neighbours")
    colour_legend(fig, ax, DIVERGING, TEMPERATURE_NORM, "temperature (°C)")
    save(fig, __file__, "links")


def figure_permutations(maps, chance, observed):
    """Moran's I for all arrangements of the nine temperatures, with the two extreme maps."""
    fig = plt.figure(figsize=(10.8, 4.3), layout="constrained")
    grid = fig.add_gridspec(1, 3, width_ratios=[1.9, 1, 1])
    ax = fig.add_subplot(grid[0])
    edges = observed - 0.001 + 0.04 * np.arange(-33, 6)
    _, _, bars = ax.hist(chance, bins=edges, color=C.light, edgecolor="white", linewidth=0.5)
    for bar, left in zip(bars, edges):
        if left > observed - 0.01:
            bar.set_facecolor(C.red)
    top = ax.get_ylim()[1]
    ax.axvline(-1 / 8, color=C.gray, linestyle="--", linewidth=1.4)
    ax.text(-0.145, top, "expected −0.125", ha="right", va="top")
    ax.annotate(
        "our town 0.32\nor more: 3.4 %",
        (0.36, 6500),
        (0.24, 0.62 * top),
        ha="left",
        va="bottom",
        arrowprops={"arrowstyle": "-", "color": C.gray},
    )
    ax.set(title="All 362,880 arrangements", xlabel="Moran's I", ylabel="number of arrangements")
    ax.set_yticks(range(0, 25001, 5000), ["0"] + [f"{k},000" for k in range(5, 26, 5)])
    ax.set(xlim=(-1.02, 0.56), ylim=(0, top))
    for cell, k in ((grid[1], chance.argmin()), (grid[2], chance.argmax())):
        panel = fig.add_subplot(cell)
        empty_map(panel)
        values = maps[k].reshape(3, 3)
        draw_cells(panel, values, DIVERGING, TEMPERATURE_NORM, [[f"{v:.0f}" for v in row] for row in values])
        panel.set_title(f"I = {chance[k]:.2f}".replace("-", "−"))
    colour_legend(fig, fig.axes[1:], DIVERGING, TEMPERATURE_NORM, "temperature (°C)")
    save(fig, __file__, "permutations")


def quadrant(value, lag):
    own, around = ("warm" if value > 0 else "cool"), ("warm" if lag > 0 else "cool")
    return f"{own} among {around}"


def figure_scatter(z):
    """Moran scatterplot, and the local statistics on the map."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.2, 4.7), layout="constrained", width_ratios=[1.2, 1])
    lag = MEANS @ z
    left.axhline(0, color=C.gray, linewidth=1)
    left.axvline(0, color=C.gray, linewidth=1)
    slope = z @ lag / (z @ z)
    left.plot([-5, 5], [-5 * slope, 5 * slope], color=C.orange)
    left.text(-4.9, -0.85, "slope 0.32")
    for value, around, letter in zip(z, lag, DISTRICTS):
        left.plot(
            value, around, "o", color=QUADRANTS[quadrant(value, around)], markeredgecolor=C.ink, markersize=9
        )
        left.text(value + 0.18, around + 0.1, letter)
    for x, y, text in (
        (4.9, 2.85, "warm among warm"),
        (-4.9, 2.85, "cool among warm"),
        (-4.9, -1.9, "cool among cool"),
        (4.9, -1.9, "warm among cool"),
    ):
        left.text(x, y, text, color=C.gray, ha="right" if x > 0 else "left", va="center")
    left.set(xlim=(-5, 5), ylim=(-2.1, 3.1), title="Each district and its neighbours")
    left.set(xlabel="own deviation $z_i$ (°C)", ylabel="mean deviation of the neighbours (°C)")
    empty_map(right)
    local = local_moran(HEAT, MEANS)
    for k, ((x, y), letter) in enumerate(zip(CENTRES, DISTRICTS)):
        colour = QUADRANTS[quadrant(z[k], lag[k])]
        right.add_patch(
            Rectangle((x - 0.5, y - 0.5), 1, 1, facecolor=colour, edgecolor="white", linewidth=1.5)
        )
        text = f"{letter}\n{local[k]:.2f}".replace("-", "−")
        ink = C.ink if quadrant(z[k], lag[k]) == "cool among warm" else "white"
        right.text(x, y, text, ha="center", va="center", color=ink)
    right.set_title("Local Moran statistics")
    handles = [Rectangle((0, 0), 1, 1, color=colour) for colour in QUADRANTS.values()]
    right.legend(handles, QUADRANTS, loc="upper left", bbox_to_anchor=(1.0, 0.75), fontsize=10)
    save(fig, __file__, "scatter")


def figure_local(maps, tests):
    """Local tests on a map of pure noise and on one with a real warm patch."""
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 5.0), layout="constrained")
    for ax, values, (raw, kept), title in zip(
        axes, maps, tests, ("Only noise", "The same noise and a warm patch")
    ):
        side = len(values)
        empty_map(ax, size=side, bar=False)
        norm = plt.Normalize(-3, 3)
        draw_cells(ax, values, DIVERGING, norm, size=side)
        for r, c in zip(*np.nonzero(raw.reshape(side, side))):
            ax.add_patch(
                Rectangle((c, side - r - 1), 1, 1, fill=False, edgecolor=C.ink, linewidth=2, zorder=4)
            )
        for r, c in zip(*np.nonzero(kept.reshape(side, side))):
            ax.plot(c + 0.5, side - r - 0.5, "o", color=C.ink, markersize=6, zorder=5)
        scale_bar(ax, x=side - 5, y=-0.6, km=5, gap=0.35)
        ax.set_title(title)
    axes[1].add_patch(Rectangle((1.9, 1.9), 5.2, 5.2, fill=False, edgecolor=C.orange, linewidth=3, zorder=5))
    axes[1].text(
        7.3, 6.6, "patch", va="top", bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5}, zorder=6
    )
    axes[0].plot(
        [],
        [],
        "s",
        markerfacecolor="none",
        markeredgecolor=C.ink,
        markeredgewidth=2,
        label="p-value below 0.05",
    )
    axes[0].plot([], [], "o", color=C.ink, markersize=6, label="after Benjamini-Hochberg")
    axes[0].legend(loc="upper left", bbox_to_anchor=(0, -0.01), fontsize=10)
    colour_legend(fig, axes, DIVERGING, norm, "simulated value")
    save(fig, __file__, "local")


def main():
    use_style()
    z = HEAT - HEAT.mean()
    pairs = [(i, j) for i in range(9) for j in range(i + 1, 9) if LINKS[i, j]]
    products = {DISTRICTS[i] + DISTRICTS[j]: int(z[i] * z[j]) for i, j in pairs}
    print("products", products, "sum", sum(products.values()), "sum of squares", z @ z)
    print("squared differences", sum((z[i] - z[j]) ** 2 for i, j in pairs))
    maps = all_arrangements(HEAT)
    for name, weights in (("links", LINKS), ("means", MEANS)):
        observed, chance = moran(HEAT, weights), moran(maps, weights)
        count = int(np.sum(chance >= observed - 1e-9))
        two_sided = np.mean(np.abs(chance + 1 / 8) >= abs(observed + 1 / 8) - 1e-9)
        print(
            f"\n{name}: I = {observed:.4f}, limits {limits(weights).round(2)}, {count} arrangements", end=", "
        )
        print(f"p = {count / len(maps):.4f}, two-sided {two_sided:.3f}")
        print(f"mean {chance.mean():.4f}, SD {chance.std():.3f}, {chance.min():.2f} to {chance.max():.2f}")
        c = geary(HEAT, weights)
        c_chance = geary(maps, weights)
        print(f"Geary {c:.3f}, p = {np.mean(c_chance <= c + 1e-9):.3f}", end=", ")
        print(f"correlation with I over all arrangements {np.corrcoef(chance, c_chance)[0, 1]:.2f}")
    rng = np.random.default_rng(1)
    draws = moran(np.array([rng.permutation(HEAT) for _ in range(999)]), LINKS)
    above = int(np.sum(draws >= moran(HEAT, LINKS) - 1e-9))
    print(f"999 random arrangements: {above} at least as large, p = {(above + 1) / 1000}")

    print("\nlags", (MEANS @ z).round(2))
    print("local", local_moran(HEAT, MEANS).round(2), "mean", local_moran(HEAT, MEANS).mean().round(4))
    print("correlation of value and lag", np.corrcoef(z, MEANS @ z)[0, 1].round(2))
    print("exact local p-values and number of choices\n", exact_local_p(HEAT, MEANS).round(3))
    slope = np.repeat([1.0, 2.0, 3.0], 3)
    print("steady rise from north to south:", moran(slope, LINKS).round(2), moran(slope, MEANS).round(2))
    with_self = LINKS + np.eye(9)
    print("own value counted too:", moran(HEAT, with_self).round(3), moran(maps, with_self).mean().round(3))

    row, column = np.divmod(np.arange(9), 3)
    plane = np.column_stack([np.ones(9), row, column])
    observed, expected, p = residual_moran(plane, HEAT, LINKS)
    print(f"after removing a plane: I = {observed:.3f}, expected {expected:.3f}, p = {p:.3f}")

    weights = row_standardize(grid_weights(15, 15))
    noise_only = moran(np.random.default_rng(2).normal(size=(4000, 225)), weights)
    print("15 x 15 maps of noise: SD of I", noise_only.std().round(3))
    simulated = noise_and_patch()
    tests = []
    for values in simulated:
        p = random_local_p(values.ravel(), weights)
        tests.append((p < 0.05, benjamini_hochberg(p)))
        inside = np.zeros((15, 15), dtype=bool)
        inside[8:13, 2:7] = True
        print(
            "15 x 15 map: I =",
            moran(values.ravel(), weights).round(2),
            "raw",
            int(tests[-1][0].sum()),
            end=", ",
        )
        print(
            "kept",
            int(tests[-1][1].sum()),
            "in the patch (raw, kept)",
            [int(t[inside.ravel()].sum()) for t in tests[-1]],
        )
    figure_links(z)
    figure_permutations(maps, moran(maps, LINKS), moran(HEAT, LINKS))
    figure_scatter(z)
    figure_local(simulated, tests)


if __name__ == "__main__":
    main()
