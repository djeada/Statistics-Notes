"""Numbers and figures for notes/spatial_statistics/spatial_data_and_distance.md.

The made-up town of this note is also used by spatial_weights, spatial_autocorrelation and
spatial_regression, which import its data and the map helpers from here.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from matplotlib.patches import Rectangle

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import DIVERGING, C, save, use_style

# The town: 6 x 6 blocks of 500 m, first row in the north. Green area in percent, temperature in degrees C.
GREEN = np.array(
    [
        [70, 60, 20, 60, 40, 30],
        [50, 60, 30, 50, 50, 40],
        [80, 30, 10, 10, 10, 30],
        [20, 30, 10, 10, 10, 30],
        [0, 10, 0, 0, 50, 20],
        [20, 50, 40, 0, 50, 0],
    ]
)
TEMPERATURE = np.array(
    [
        [26, 23, 29, 25, 20, 24],
        [24, 23, 23, 23, 23, 25],
        [29, 25, 34, 31, 25, 25],
        [28, 30, 30, 29, 28, 26],
        [25, 33, 31, 31, 26, 28],
        [31, 31, 31, 31, 21, 25],
    ]
)
DISTRICTS = "ABCDEFGHI"
# Places of nine thermometers, km from the south-west corner.
SITES = np.array(
    [
        [0.4, 2.6],
        [1.7, 2.3],
        [2.6, 2.7],
        [0.7, 1.6],
        [1.45, 1.4],
        [2.3, 1.8],
        [0.9, 0.5],
        [1.6, 0.7],
        [2.7, 0.4],
    ]
)
EARTH_RADIUS = 6371.0  # km, mean radius
KM_PER_DEGREE = 2 * np.pi * EARTH_RADIUS / 360
BERLIN, WARSAW = (52.5, 13.4), (52.2, 21.0)  # rounded latitude and longitude
TEMPERATURE_NORM = TwoSlopeNorm(27, 20, 34)  # white = mean of the town
GREENS = LinearSegmentedColormap.from_list("greens", ["#f2faf3", "#8fd19a", C.green, "#004d0e"])


# Distance on the sphere -----------------------------------------------------------------------------------


def angle_by_arccos(a, b):
    """Central angle from the dot product of the two position vectors."""
    (lat1, lon1), (lat2, lon2) = np.radians(a), np.radians(b)
    cosine = np.sin(lat1) * np.sin(lat2) + np.cos(lat1) * np.cos(lat2) * np.cos(lon2 - lon1)
    return np.arccos(np.clip(cosine, -1, 1))


def angle_by_haversine(a, b):
    """Central angle from squared sines, exact also for close points."""
    (lat1, lon1), (lat2, lon2) = np.radians(a), np.radians(b)
    h = np.sin((lat2 - lat1) / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin((lon2 - lon1) / 2) ** 2
    return 2 * np.arcsin(np.sqrt(np.clip(h, 0, 1)))


def great_circle(a, b):
    return EARTH_RADIUS * angle_by_haversine(a, b)


def local_distance(a, b):
    """Pythagoras with the east-west degrees shrunk by the cosine of the middle latitude."""
    middle = np.radians((a[0] + b[0]) / 2)
    return KM_PER_DEGREE * np.hypot(b[0] - a[0], np.cos(middle) * (b[1] - a[1]))


# Support and borders --------------------------------------------------------------------------------------


def zone_means(grid, height, width):
    """Means over rectangles of height x width blocks."""
    rows, columns = grid.shape
    return grid.reshape(rows // height, height, columns // width, width).mean(axis=(1, 3))


def correlation_and_slope(x, y):
    """Correlation, and change of y per 10 units of x."""
    dx, dy = np.ravel(x) - np.mean(x), np.ravel(y) - np.mean(y)
    return dx @ dy / np.sqrt(dx @ dx * (dy @ dy)), 10 * (dx @ dy) / (dx @ dx)


def within_and_between(x, y):
    """Split the variation of x and the slope into a part inside and a part between the districts."""
    inside_x = x - np.kron(zone_means(x, 2, 2), np.ones((2, 2)))
    inside_y = y - np.kron(zone_means(y, 2, 2), np.ones((2, 2)))
    share_inside = np.mean(inside_x**2) / np.var(x)
    slope_inside = 10 * np.sum(inside_x * inside_y) / np.sum(inside_x**2)
    slope_between = correlation_and_slope(zone_means(x, 2, 2), zone_means(y, 2, 2))[1]
    return share_inside, slope_inside, slope_between


def tetromino_placements(size=6):
    """For each block: all connected zones of four blocks whose first block it is, as bit masks."""
    shapes = set()

    def grow(cells):
        if len(cells) == 4:
            top, left = min(r for r, _ in cells), min(c for _, c in cells)
            shapes.add(frozenset((r - top, c - left) for r, c in cells))
            return
        for r, c in cells:
            for step in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if step not in cells:
                    grow(cells | {step})

    grow(frozenset({(0, 0)}))
    by_first = [[] for _ in range(size * size)]
    for shape in sorted(map(sorted, shapes)):
        for r in range(size):
            for c in range(size):
                cells = [(r + a, c + b) for a, b in shape]
                if all(a < size and b < size for a, b in cells):
                    numbers = [a * size + b for a, b in cells]
                    by_first[min(numbers)].append(numbers)
    return by_first


def all_zonings(x, y):
    """Correlation for every division of the town into nine connected zones of four blocks.

    Every zone adds its sums to the totals, so nothing has to be recalculated at the end.
    Returns the correlations and the zonings with the smallest and the largest one.
    """
    x, y = [int(v) for v in np.ravel(x)], [int(v) for v in np.ravel(y)]
    zones, full, totals, chosen, extremes = [], (1 << 36) - 1, [], [], {}
    for placements in tetromino_placements():
        entries = []
        for cells in placements:
            sx, sy = sum(x[c] for c in cells), sum(y[c] for c in cells)
            entries.append((sum(1 << c for c in cells), sx * sx, sy * sy, sx * sy, cells))
        zones.append(entries)
    mean_term = (sum(x) ** 2 / 9, sum(y) ** 2 / 9, sum(x) * sum(y) / 9)

    def fill(mask, xx, yy, xy):
        if mask == full:
            r = (xy - mean_term[2]) / ((xx - mean_term[0]) * (yy - mean_term[1])) ** 0.5
            totals.append(r)
            if not extremes or r < extremes["low"][0]:
                extremes["low"] = (r, list(chosen))
            if "high" not in extremes or r > extremes["high"][0]:
                extremes["high"] = (r, list(chosen))
            return
        free = ~mask & full
        for zone, a, b, c, cells in zones[(free & -free).bit_length() - 1]:
            if not zone & mask:
                chosen.append(cells)
                fill(mask | zone, xx + a, yy + b, xy + c)
                chosen.pop()

    fill(0, 0, 0, 0)
    labels = {}
    for name, (r, zoning) in extremes.items():
        label = np.zeros(36, dtype=int)
        for k, cells in enumerate(zoning):
            label[cells] = k
        labels[name] = (r, label.reshape(6, 6))
    return np.array(totals), labels


def variance_of_mean(m, rho, variance=1.0):
    return variance * (1 + (m - 1) * rho) / m


def ring_variance(opposite):
    """Variance of Z1 - Z2 + Z3 - Z4 with covariance exp(-(d/2)^2), neighbours at distance 1."""
    distance = np.array([[0, 1, opposite, 1], [1, 0, 1, opposite], [opposite, 1, 0, 1], [1, opposite, 1, 0]])
    signs = np.array([1, -1, 1, -1])
    return signs @ np.exp(-((distance / 2) ** 2)) @ signs


def site_readings():
    """Each thermometer shows the temperature of its block."""
    return np.array([TEMPERATURE[int((3 - y) * 2), int(x * 2)] for x, y in SITES])


# Maps -----------------------------------------------------------------------------------------------------


def scale_bar(ax, x=2.0, y=-0.28, km=1.0, gap=0.07):
    ax.plot([x, x + km], [y, y], color=C.ink, linewidth=2.5, solid_capstyle="butt", clip_on=False)
    ax.text(x + km / 2, y - gap, f"{km:g} km", ha="center", va="top", fontsize=10)


def empty_map(ax, size=3.0, bar=True):
    ax.set(xlim=(0, size), ylim=(0, size), aspect="equal", xticks=[], yticks=[])
    ax.grid(False)
    for side in ax.spines.values():
        side.set_visible(False)
    if bar:
        scale_bar(ax, x=size - 1)


def draw_cells(ax, values, cmap, norm, labels=None, fontsize=12, size=3.0):
    """Coloured square cells, first row in the north, with a number in each."""
    rows, columns = values.shape
    side = size / columns
    for r in range(rows):
        for c in range(columns):
            corner = (c * side, size - (r + 1) * side)
            colour = cmap(norm(values[r, c]))
            ax.add_patch(Rectangle(corner, side, side, facecolor=colour, edgecolor="white", linewidth=1.2))
            if labels is not None:
                dark = np.dot(colour[:3], (0.299, 0.587, 0.114)) < 0.55
                ax.text(
                    corner[0] + side / 2,
                    corner[1] + side / 2,
                    labels[r][c],
                    ha="center",
                    va="center",
                    fontsize=fontsize,
                    color="white" if dark else C.ink,
                )


def draw_borders(ax, labels, size=3.0, **line):
    """Draw a line wherever two adjacent cells carry different labels, and around the map."""
    rows, columns = labels.shape
    side = size / columns
    style = {"color": C.ink, "linewidth": 1.8, "solid_capstyle": "round"} | line
    for r in range(rows):
        for c in range(columns):
            x, y = c * side, size - r * side
            if c + 1 < columns and labels[r, c] != labels[r, c + 1]:
                ax.plot([x + side] * 2, [y, y - side], **style)
            if r + 1 < rows and labels[r, c] != labels[r + 1, c]:
                ax.plot([x, x + side], [y - side] * 2, **style)
    ax.plot([0, size, size, 0, 0], [0, 0, size, size, 0], clip_on=False, **style)


def colour_legend(fig, axes, cmap, norm, label, **options):
    bar = fig.colorbar(ScalarMappable(norm, cmap), ax=axes, shrink=0.75, **options)
    bar.set_label(label, color=C.gray)
    bar.outline.set_visible(False)
    return bar


def district_labels(values, form="{:.0f}"):
    """Letter and value of each of the nine districts."""
    text = [f"{letter}\n{form.format(v)}" for letter, v in zip(DISTRICTS, np.ravel(values))]
    return np.array(text).reshape(3, 3)


# Figures --------------------------------------------------------------------------------------------------


def figure_objects():
    """Thermometers, ambulance calls and district means of the same evening."""
    rng = np.random.default_rng(4)
    readings = site_readings()
    weight = np.maximum(TEMPERATURE.ravel() - 22, 0) ** 2.0
    block = rng.choice(36, size=26, p=weight / weight.sum())
    calls = np.column_stack([block % 6, 5 - block // 6]) / 2 + rng.uniform(0.05, 0.45, size=(26, 2))

    fig, axes = plt.subplots(1, 3, figsize=(11.2, 4.1), layout="constrained")
    for ax in axes:
        empty_map(ax)
        draw_borders(ax, np.arange(9).reshape(3, 3), color=C.light, linewidth=1)
    axes[0].scatter(*SITES.T, c=readings, cmap=DIVERGING, norm=TEMPERATURE_NORM, s=70, edgecolor=C.ink)
    for (x, y), value in zip(SITES, readings):
        axes[0].text(x + 0.1, y, f"{value}", va="center")
    axes[1].plot(*calls.T, "x", color=C.ink, markersize=7, markeredgewidth=1.8)
    means = zone_means(TEMPERATURE, 2, 2)
    draw_cells(axes[2], means, DIVERGING, TEMPERATURE_NORM, district_labels(means))
    axes[0].set_title("Thermometers")
    axes[1].set_title("Ambulance calls (simulated)")
    axes[2].set_title("Means of nine districts")
    colour_legend(fig, axes, DIVERGING, TEMPERATURE_NORM, "temperature (°C)")
    save(fig, __file__, "objects")


def figure_degrees():
    """A degree of longitude shrinks towards the pole, so a circle of 200 km is no circle in degrees."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.4, 4.3), layout="constrained")
    latitude = np.linspace(0, 90, 200)
    left.plot(latitude, KM_PER_DEGREE * np.cos(np.radians(latitude)), color=C.blue)
    left.axhline(KM_PER_DEGREE, color=C.gray, linestyle="--", linewidth=1.3)
    left.text(89, KM_PER_DEGREE + 3, "one degree of latitude", ha="right")
    left.text(38, 97, "one degree of longitude")
    for phi, name in ((0, "equator"), (52.5, "Berlin"), (60, "Oslo")):
        km = KM_PER_DEGREE * np.cos(np.radians(phi))
        left.plot(phi, km, "o", color=C.blue, clip_on=False)
        if phi:
            shift = (-2.5, -4) if phi < 55 else (2.5, 0)
            align = "right" if phi < 55 else "left"
            left.text(phi + shift[0], km + shift[1], f"{name}\n{km:.1f} km", ha=align, va="center")
    left.set(title="Length of one degree", xlabel="latitude (degrees)", ylabel="km")
    left.set(xlim=(0, 90), ylim=(0, 125), xticks=range(0, 91, 15))

    lon, lat = np.meshgrid(np.linspace(9.5, 17.3, 400), np.linspace(50.2, 54.8, 300))
    km = great_circle(BERLIN, (lat, lon))
    right.contourf(lon, lat, km, levels=[0, 200], colors=[C.blue], alpha=0.18)
    right.contour(lon, lat, km, levels=[200], colors=[C.blue])
    turn = np.linspace(0, 2 * np.pi, 200)
    radius = 200 / KM_PER_DEGREE
    right.plot(BERLIN[1] + radius * np.cos(turn), BERLIN[0] + radius * np.sin(turn), "--", color=C.red)
    right.plot(BERLIN[1], BERLIN[0], "o", color=C.ink)
    right.text(BERLIN[1], BERLIN[0] + 0.15, "Berlin", ha="center")
    right.text(15.1, 54.05, "200 km\non the ground", color=C.ink)
    right.text(13.4, 51.15, "1.8 degrees\nin all directions", ha="center", va="bottom")
    right.set(title="Two ideas of “within 200 km”", xlabel="longitude (degrees)", ylabel="latitude (degrees)")
    right.set(aspect="equal", xlim=(9.7, 17.1), ylim=(50.4, 54.7))
    save(fig, __file__, "degrees")


def figure_blocks():
    """Green area and temperature of the 36 blocks with the borders of the nine districts."""
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.6), layout="constrained")
    maps = (
        (GREEN, GREENS, Normalize(0, 80), "Green area", "share of green area (%)"),
        (TEMPERATURE, DIVERGING, TEMPERATURE_NORM, "Evening temperature", "temperature (°C)"),
    )
    for ax, (values, cmap, norm, title, label) in zip(axes, maps):
        empty_map(ax)
        draw_cells(ax, values, cmap, norm, values.astype(str), fontsize=10)
        draw_borders(ax, np.kron(np.arange(9).reshape(3, 3), np.ones((2, 2), dtype=int)))
        ax.set_title(title)
        colour_legend(fig, ax, cmap, norm, label)
    save(fig, __file__, "blocks")


def figure_zonings(correlations, extremes):
    """All ways to join the blocks into nine connected zones, and the two extreme ones."""
    fig = plt.figure(figsize=(10.8, 4.4), layout="constrained")
    grid = fig.add_gridspec(1, 3, width_ratios=[1.9, 1, 1])
    ax = fig.add_subplot(grid[0])
    ax.hist(correlations, bins=np.arange(-0.93, -0.19, 0.02), color=C.blue, edgecolor="white", linewidth=0.6)
    top = ax.get_ylim()[1]
    marks = (
        (correlation_and_slope(GREEN, TEMPERATURE)[0], "36 blocks", C.gray, "left", 0.012),
        (
            correlation_and_slope(zone_means(GREEN, 2, 2), zone_means(TEMPERATURE, 2, 2))[0],
            "",
            C.orange,
            "right",
            0,
        ),
    )
    for r, text, colour, align, shift in marks:
        ax.axvline(r, color=colour, linewidth=2)
        ax.text(r + shift, top, text, ha=align, va="top")
    ax.text(marks[1][0] - 0.012, top, "nine square\ndistricts", ha="right", va="top")
    ax.set(title="178,939 ways to draw nine districts", ylabel="number of ways")
    ax.set(xlabel="correlation of green area and temperature", xlim=(-0.95, -0.18))
    ax.set_yticks(range(0, 20000, 5000), ["0", "5,000", "10,000", "15,000"])
    for cell, name in ((grid[1], "low"), (grid[2], "high")):
        r, labels = extremes[name]
        panel = fig.add_subplot(cell)
        empty_map(panel)
        means = np.zeros((6, 6))
        for k in range(9):
            means[labels == k] = TEMPERATURE[labels == k].mean()
        draw_cells(panel, means, DIVERGING, TEMPERATURE_NORM)
        draw_borders(panel, labels)
        panel.set_title(f"r = −{abs(r):.2f}")
    colour_legend(fig, fig.axes[1:], DIVERGING, TEMPERATURE_NORM, "zone mean (°C)", location="right")
    save(fig, __file__, "zonings")


def main():
    use_style()
    print(f"one degree: {KM_PER_DEGREE:.1f} km; of longitude at 45, 52.5, 60 degrees:", end=" ")
    print((KM_PER_DEGREE * np.cos(np.radians([45, 52.5, 60]))).round(1))
    degrees = np.hypot(WARSAW[0] - BERLIN[0], WARSAW[1] - BERLIN[1])
    print(f"Berlin-Warsaw: {degrees:.3f} degrees x 111.2 = {degrees * KM_PER_DEGREE:.0f} km", end="; ")
    print(f"great circle {great_circle(BERLIN, WARSAW):.1f}, local {local_distance(BERLIN, WARSAW):.1f}")
    print(f"stretching of the web Mercator map at Berlin: {1 / np.cos(np.radians(52.5)):.2f}")
    for metres in (100, 1, 0.1):
        north = (BERLIN[0] + metres / 1000 / KM_PER_DEGREE, BERLIN[1])
        by_arccos, by_sines = angle_by_arccos(BERLIN, north), angle_by_haversine(BERLIN, north)
        print(f"{metres} m: arccos {by_arccos * EARTH_RADIUS * 1000:.4f}", end=", ")
        print(f"haversine {by_sines * EARTH_RADIUS * 1000:.4f}")
    print(f"around the pond: variance {ring_variance(2):.2f}; straight lines {ring_variance(2**0.5):.2f}")
    print("four sensors:", variance_of_mean(4, 0.75, 16), "worth", round(1 / variance_of_mean(4, 0.75), 2))

    print("\nzones  number  correlation  degrees per 10 points of green")
    for height, width in ((1, 1), (1, 3), (3, 1), (2, 2), (1, 6), (6, 1), (3, 3)):
        x, y = zone_means(GREEN, height, width), zone_means(TEMPERATURE, height, width)
        r, slope = correlation_and_slope(x, y)
        print(f"{height} x {width}  {x.size:>4}  {r:.3f}  {slope:.2f}   variance {np.var(y):.2f}")
    print("district means\n", zone_means(GREEN, 2, 2), "\n", zone_means(TEMPERATURE, 2, 2))
    inside, slope_inside, slope_between = within_and_between(GREEN, TEMPERATURE)
    total = inside * slope_inside + (1 - inside) * slope_between
    print(f"share of the variation of green inside districts {inside:.3f}", end=", ")
    print(f"slopes inside {slope_inside:.3f}, between {slope_between:.3f}, together {total:.3f}")
    correlations, extremes = all_zonings(GREEN, TEMPERATURE)
    print(f"{len(correlations)} zonings: {correlations.min():.3f} to {correlations.max():.3f}", end=", ")
    print(f"middle 90 %: {np.quantile(correlations, [0.05, 0.95]).round(2)}")

    figure_objects()
    figure_degrees()
    figure_blocks()
    figure_zonings(correlations, extremes)


if __name__ == "__main__":
    main()
