"""Numbers and figures for notes/spatial_statistics/spatial_weights.md."""

import sys
from itertools import permutations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize
from scipy.spatial.distance import cdist

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from spatial_data_and_distance import (
    DISTRICTS,
    SITES,
    TEMPERATURE,
    TEMPERATURE_NORM,
    colour_legend,
    district_labels,
    draw_borders,
    draw_cells,
    empty_map,
    scale_bar,
    site_readings,
    zone_means,
)
from statviz import BLUES, DIVERGING, C, save, use_style

HEAT = zone_means(TEMPERATURE, 2, 2).ravel()  # the nine districts A to I
CENTRES = np.array([(c + 0.5, 2.5 - r) for r in range(3) for c in range(3)])  # km


# Weights --------------------------------------------------------------------------------------------------


def grid_weights(rows, columns, corners=False):
    """1 for cells that share a side; with corners=True also for cells that share only a corner."""
    cells = np.array([(r, c) for r in range(rows) for c in range(columns)])
    metric = "chebyshev" if corners else "cityblock"
    return (cdist(cells, cells, metric) == 1).astype(float)


def distance_band_weights(coordinates, threshold):
    """1 for different points at most `threshold` apart, also if they share their coordinates."""
    weights = (cdist(coordinates, coordinates) <= threshold).astype(float)
    np.fill_diagonal(weights, 0)
    return weights


def inverse_distance_weights(coordinates, power=1):
    distance = cdist(coordinates, coordinates)
    np.fill_diagonal(distance, np.inf)
    return distance**-power


def knn_weights(coordinates, k=4, symmetric=True):
    """1 from every point to its k nearest; symmetric=True links i and j if either chose the other."""
    distance = cdist(coordinates, coordinates)
    np.fill_diagonal(distance, np.inf)
    weights = np.zeros_like(distance)
    np.put_along_axis(weights, np.argsort(distance, axis=1, kind="stable")[:, :k], 1, axis=1)
    return np.maximum(weights, weights.T) if symmetric else weights


def row_standardize(weights):
    """Divide each row by its sum; the row of an island stays zero."""
    total = weights.sum(axis=1, keepdims=True)
    return np.divide(weights, total, out=np.zeros_like(weights, dtype=float), where=total > 0)


def moran(values, weights):
    """Moran's I of one map, or of many maps in the rows of `values`."""
    z = np.asarray(values, dtype=float)
    z = z - z.mean(axis=-1, keepdims=True)
    return z.shape[-1] / weights.sum() * np.sum((z @ weights) * z, axis=-1) / np.sum(z**2, axis=-1)


def all_arrangements(values):
    """All 9! = 362,880 ways to give the nine values to the nine districts."""
    return np.asarray(values)[np.array(list(permutations(range(len(values)))), dtype=np.int8)]


def town_rules():
    sides, corners = grid_weights(3, 3), grid_weights(3, 3, corners=True)
    return {
        "sides, sum": sides,
        "sides, mean": row_standardize(sides),
        "sides and corners, sum": corners,
        "sides and corners, mean": row_standardize(corners),
        "inverse distance, mean": row_standardize(inverse_distance_weights(CENTRES)),
    }


# A simulated region of 10 x 10 km with 100 stations -------------------------------------------------------


THRESHOLDS = np.arange(1.0, 8.01, 0.5)


def region(seed=5, n=100, patch=1.5):
    """Stations at random places and a field whose correlation falls as exp(-(d / patch)^2), plus noise."""
    rng = np.random.default_rng(seed)
    places = rng.uniform(0, 10, size=(n, 2))
    covariance = 0.9 * np.exp(-((cdist(places, places) / patch) ** 2)) + 0.1 * np.eye(n)
    return places, np.linalg.cholesky(covariance) @ rng.normal(size=n)


def scale_study(places, values, repetitions=4000, seed=6):
    """Moran's I for each threshold, the middle 95 percent under chance, and the price of choosing."""
    rng = np.random.default_rng(seed)
    noise = rng.normal(size=(2 * repetitions, len(values)))
    observed, limits, alarms = [], [], []
    for threshold in THRESHOLDS:
        weights = row_standardize(distance_band_weights(places, threshold))
        observed.append(moran(values, weights))
        chance = moran(noise, weights)
        limits.append(np.quantile(chance[:repetitions], [0.025, 0.975]))
        alarms.append(chance[repetitions:] > np.quantile(chance[:repetitions], 0.95))
    return np.array(observed), np.array(limits), np.array(alarms)


# Figures --------------------------------------------------------------------------------------------------


def draw_links(ax, points, weights, arrows=False, **style):
    style = {"color": C.ink, "linewidth": 1.8, "zorder": 2} | style
    for i, j in zip(*np.nonzero(weights)):
        if arrows:
            ax.annotate(
                "",
                points[j],
                points[i],
                arrowprops={
                    "arrowstyle": "-|>",
                    "color": C.ink,
                    "shrinkA": 9,
                    "shrinkB": 9,
                    "linewidth": 1.3,
                },
            )
        elif i < j or not weights[j, i]:
            ax.plot(*points[[i, j]].T, **style)


def figure_graph():
    """The two neighbour rules on the nine districts and the matrix that belongs to the first."""
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 4.1), layout="constrained", width_ratios=[1, 1, 1.25])
    for ax, corners, title in ((axes[0], False, "A common side"), (axes[1], True, "A side or a corner")):
        empty_map(ax)
        draw_borders(ax, np.arange(9).reshape(3, 3), color=C.light, linewidth=1.2)
        draw_links(ax, CENTRES, grid_weights(3, 3, corners))
        ax.plot(*CENTRES.T, "o", markersize=21, color="white", markeredgecolor=C.ink)
        for (x, y), letter in zip(CENTRES, DISTRICTS):
            ax.text(x, y - 0.01, letter, ha="center", va="center", zorder=5)
        ax.set_title(title)
    weights = row_standardize(grid_weights(3, 3))
    names = {0: "", 0.25: "¼", 0.5: "½"}
    ax = axes[2]
    norm = Normalize(0, 0.8)
    labels = [[names.get(round(w, 2), "⅓") for w in row] for row in weights]
    draw_cells(ax, weights, BLUES, norm, labels, fontsize=12, size=9)
    ax.set(xlim=(0, 9), ylim=(0, 9), aspect="equal", title="The matrix for common sides")
    ax.set_xticks(np.arange(9) + 0.5, DISTRICTS)
    ax.set_yticks(np.arange(9) + 0.5, DISTRICTS[::-1])
    ax.xaxis.tick_top()
    ax.tick_params(length=0)
    ax.grid(False)
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.set_ylabel("row: whose neighbourhood")
    ax.set_xlabel("column: who contributes")
    save(fig, __file__, "graph")


def figure_lag():
    """The temperatures, the sums and the means over the neighbours."""
    sides = grid_weights(3, 3)
    fig, axes = plt.subplots(1, 3, figsize=(11.4, 4.0), layout="constrained")
    total, mean = sides @ HEAT, row_standardize(sides) @ HEAT
    panels = (
        (HEAT, "{:.0f}", "Temperature", DIVERGING, TEMPERATURE_NORM, "°C"),
        (total, "{:.0f}", "Sum over the neighbours", BLUES, Normalize(40, 130), "sum of °C"),
        (mean, "{:.1f}", "Mean of the neighbours", DIVERGING, TEMPERATURE_NORM, "°C"),
    )
    for ax, (values, form, title, cmap, norm, label) in zip(axes, panels):
        empty_map(ax)
        draw_cells(ax, values.reshape(3, 3), cmap, norm, district_labels(values, form))
        ax.set_title(title)
        colour_legend(fig, ax, cmap, norm, label, pad=0.03)
    save(fig, __file__, "lag")


def figure_points():
    """The nine thermometers with two distance bands and with their two nearest neighbours."""
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 4.2), layout="constrained")
    readings = site_readings()
    rules = (
        ("At most 1 km apart", distance_band_weights(SITES, 1.0), False),
        ("At most 1.5 km apart", distance_band_weights(SITES, 1.5), False),
        ("The two nearest", knn_weights(SITES, 2, symmetric=False), True),
    )
    for ax, (title, weights, arrows) in zip(axes, rules):
        empty_map(ax)
        draw_borders(ax, np.zeros((3, 3), dtype=int), color=C.light, linewidth=1.2)
        draw_links(ax, SITES, weights, arrows)
        ax.scatter(
            *SITES.T, c=readings, cmap=DIVERGING, norm=TEMPERATURE_NORM, s=240, edgecolor=C.ink, zorder=4
        )
        for k, (x, y) in enumerate(SITES):
            ax.text(x, y - 0.005, k + 1, ha="center", va="center", zorder=5, fontsize=10)
            if not weights[k].any():
                ax.text(x, y - 0.17, "island", ha="center", va="top", color=C.ink, fontsize=10)
        ax.set_title(title)
    colour_legend(fig, axes, DIVERGING, TEMPERATURE_NORM, "temperature (°C)")
    save(fig, __file__, "points")


def figure_scale(places, values, observed, limits):
    """One simulated field, and Moran's I as a function of the distance that makes a neighbour."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4.4), layout="constrained", width_ratios=[1, 1.35])
    norm = Normalize(-2.5, 2.5)
    empty_map(left, size=10, bar=False)
    draw_borders(left, np.zeros((2, 2), dtype=int), size=10, color=C.light, linewidth=1.2)
    left.scatter(*places.T, c=values, cmap=DIVERGING, norm=norm, s=48, edgecolor=C.ink, linewidth=0.6)
    scale_bar(left, x=7, y=-0.6, km=3, gap=0.25)
    left.set_title("100 stations (simulated)")
    colour_legend(fig, left, DIVERGING, norm, "measured value")
    right.fill_between(THRESHOLDS, *limits.T, color=C.light, alpha=0.8, linewidth=0)
    right.plot(THRESHOLDS, observed, "o-", color=C.blue)
    right.text(3.1, 0.33, "this field")
    right.text(3.1, -0.13, "95 percent of patternless maps", va="center")
    right.set(title="Moran's I depends on who is a neighbour", ylabel="Moran's I")
    right.set(xlabel="neighbours are at most this far apart (km)", ylim=(-0.25, 0.85), xlim=(0.8, 8.2))
    save(fig, __file__, "scale")


def main():
    use_style()
    sides, corners = grid_weights(3, 3), grid_weights(3, 3, corners=True)
    mean = row_standardize(sides)
    print("temperatures", dict(zip(DISTRICTS, HEAT)))
    print("sums over the neighbours ", sides @ HEAT)
    print("means over the neighbours", (mean @ HEAT).round(2), "mean of these", (mean @ HEAT).mean().round(2))
    print("with corners             ", (row_standardize(corners) @ HEAT).round(2))
    print("column sums", mean.sum(axis=0).round(2))
    print("largest difference W - W^T", np.abs(mean - mean.T).max().round(3))
    print("table sorted by value: I =", moran(np.sort(HEAT), mean).round(3))

    maps = all_arrangements(HEAT)
    print("\nrule, value for E, Moran's I, p-value")
    for name, weights in town_rules().items():
        observed = moran(HEAT, weights)
        p = np.mean(moran(maps, weights) >= observed - 1e-9)
        print(f"{name:25} {(weights @ HEAT)[4]:7.2f} {observed:7.3f} {p:.3f}")

    print("\nthermometers: neighbours within 1 km", distance_band_weights(SITES, 1).sum(axis=1))
    print(
        "two nearest:",
        [tuple(int(j) + 1 for j in np.nonzero(row)[0]) for row in knn_weights(SITES, 2, False)],
    )
    chosen = knn_weights(SITES, 2, False).sum(axis=0)
    print("how often chosen:", chosen, "symmetrised by either:", knn_weights(SITES, 2).sum(axis=1))
    distance = cdist(SITES, SITES)[8]
    print("station 9 to 8 and 6:", distance[[7, 5]].round(2))

    impulse = (np.arange(9) == 4).astype(float)
    for step in range(1, 5):
        impulse = mean @ impulse
        print(f"after {step} steps", impulse.round(3))

    places, values = region()
    observed, limits, alarms = scale_study(places, values)
    print("\nthresholds", THRESHOLDS)
    print("Moran's I ", observed.round(2))
    print("limits    ", limits.round(2).tolist())
    islands = [int((distance_band_weights(places, t).sum(axis=1) == 0).sum()) for t in THRESHOLDS]
    print(
        "islands",
        islands,
        "neighbours",
        [round(distance_band_weights(places, t).sum() / 100, 1) for t in THRESHOLDS],
    )
    print(
        f"false alarms: one threshold {alarms.mean():.3f}, best of {len(alarms)}: {alarms.any(axis=0).mean():.3f}"
    )

    figure_graph()
    figure_lag()
    figure_points()
    figure_scale(places, values, observed, limits)


if __name__ == "__main__":
    main()
