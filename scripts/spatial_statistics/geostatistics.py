"""Numbers and figures for notes/spatial_statistics/geostatistics.md.

python scripts/spatial_statistics/geostatistics.py

The samples and the semivariogram model defined here are also used by kriging.py and spatial_validation.py.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.distance import cdist, pdist

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import BLUES, C, save, use_style

# The model behind the made-up field: nugget, partial sill and scale of an exponential semivariogram.
TRUTH = (0.2, 2.8, 1.5)
MEAN = 11.5
WIDTH, HEIGHT = 10, 8
# x and y in units of 100 m, phosphorus in mg/kg. The first five samples (A to E) were fixed by hand,
# the others drawn from the model given these five: draw_samples() repeats that.
# fmt: off
SAMPLES = np.array([
    (0, 0, 10), (1, 0, 12), (0, 1, 11), (1, 1, 14), (2, 0, 13), (8.5, 4, 12.2),
    (1.6, 0.2, 12), (5.6, 1.8, 9.7), (3.7, 0.7, 11.5), (2.1, 2, 14.4), (3.9, 0.1, 11.2), (4.3, 2.3, 13.1),
    (6.1, 3, 11.9), (7.4, 5.2, 11.3), (0.2, 6.7, 7), (2.5, 3.3, 12.9), (6, 5.1, 11.1), (0.8, 4.2, 8.7),
    (10, 1.8, 12.4), (8.3, 1.6, 11.6), (0.4, 3.6, 10.7), (5.7, 6.4, 10.3), (6.1, 4.7, 11.6), (0.1, 5.6, 8.3),
    (1.8, 5.8, 11.6), (1.6, 5, 10.8), (4.6, 2, 10.4), (5.7, 3.5, 12), (4.5, 4.1, 12), (9.2, 0.1, 11.3),
    (8.1, 2.4, 9.9), (4, 2.9, 14), (2, 0.1, 12.2), (3.6, 4.5, 14.3), (8.6, 4.4, 11.2), (3.5, 0.7, 11.7),
    (9.9, 2, 12.1), (5.7, 7.2, 11.1), (2.4, 3.5, 15.3), (6.6, 2.1, 10.1), (6.6, 6.9, 14), (5.1, 3.6, 12.9),
    (2.8, 5, 11.9), (6.3, 7.2, 13.9), (4.8, 4.4, 13.1), (6.5, 1.3, 11.7), (5.4, 5.7, 9.5), (1.2, 7.5, 10.7),
    (9.1, 3.3, 11), (0.2, 5.3, 8.7), (3.1, 7, 11.1), (1.7, 1.2, 13.5), (3.4, 6.3, 13.5), (6.2, 3.8, 12.2),
    (5.5, 4.4, 10), (7.2, 7.4, 14.8), (4.9, 6.5, 11), (8.4, 1.1, 11.7), (3.5, 3.3, 11.5), (5.5, 5.4, 10.7),
])
# fmt: on
SITES, VALUES = SAMPLES[:, :2], SAMPLES[:, 2]
EDGES = np.arange(0, 6.01, 0.75)  # bins of 75 m up to 600 m, about half the longest distance


def semivariogram(h, nugget, partial_sill, scale, family="exponential"):
    """gamma(h): zero at h = 0, the nugget plus the spatial part beyond it."""
    h = np.asarray(h, dtype=float)
    u = h / scale
    rise = {
        "exponential": 1 - np.exp(-u),
        "spherical": np.where(u < 1, 1.5 * u - 0.5 * u**3, 1),
        "Gaussian": 1 - np.exp(-(u**2)),
    }[family]
    return np.where(h > 0, nugget + partial_sill * rise, 0.0)


def practical_range(scale, family="exponential"):
    """Distance at which 95% of the partial sill is reached."""
    root = np.real(min(r for r in np.roots([-0.5, 0, 1.5, -0.95]) if 0 < r < 1))
    return scale * {"exponential": np.log(20), "spherical": root, "Gaussian": np.sqrt(np.log(20))}[family]


def draw_samples(seed=17):
    """Sites anywhere on the field, readings from the model given the five that were fixed by hand."""
    rng = np.random.default_rng(seed)
    others = np.round(np.column_stack([rng.uniform(0, WIDTH, 55), rng.uniform(0, HEIGHT, 55)]), 1)
    sites = np.vstack([SITES[:5], others])
    nugget, partial_sill, scale = TRUTH
    cov = partial_sill * np.exp(-cdist(sites, sites) / scale) + nugget * np.eye(60)
    link = np.linalg.solve(cov[:5, :5], cov[:5, 5:]).T
    mean = MEAN + link @ (VALUES[:5] - MEAN)
    rest = cov[5:, 5:] - link @ cov[:5, 5:]
    values = mean + np.linalg.cholesky(rest) @ rng.normal(size=55)
    return sites, np.concatenate([VALUES[:5], np.round(values, 1)])


def pairs(sites, values):
    """Distance and half the squared difference of every pair."""
    return pdist(sites), pdist(np.asarray(values, dtype=float)[:, None], "sqeuclidean") / 2


def empirical(sites, values, edges=EDGES):
    """Mean distance, semivariance and number of pairs in each bin."""
    h, half = pairs(sites, values)
    label = np.digitize(h, edges)
    bins = [label == b for b in range(1, len(edges))]
    return tuple(
        np.array([f(b) for b in bins]) for f in (lambda b: h[b].mean(), lambda b: half[b].mean(), np.sum)
    )


def fit(h, gamma, count, family="exponential"):
    """Weighted least squares: relative misfits, each counted once for every pair in its bin."""
    top = gamma.max()
    result = least_squares(
        lambda p: np.sqrt(count) * (gamma / semivariogram(h, *p, family) - 1),
        x0=(0.1 * top, 0.9 * top, 1.5 if family == "exponential" else 3),
        bounds=([0, 0, 0.05], [5, 20, 50]),
    )
    return result.x, 2 * result.cost


def simulated_variograms(repeats=1000, seed=1):
    """Empirical semivariograms of other fields from the same model, sampled at the same sites."""
    cov = TRUTH[1] * np.exp(-cdist(SITES, SITES) / TRUTH[2]) + TRUTH[0] * np.eye(len(SITES))
    noise = np.random.default_rng(seed).normal(size=(repeats, len(SITES)))
    fields = MEAN + noise @ np.linalg.cholesky(cov).T
    return np.array([empirical(SITES, z)[1] for z in fields])


def remove_plane(sites, values):
    """Residuals from the least squares plane b0 + b1 x + b2 y."""
    design = np.column_stack([np.ones(len(sites)), sites])
    return values - design @ np.linalg.lstsq(design, values, rcond=None)[0]


def draw_map():
    fig, ax = plt.subplots(figsize=(7.6, 5.2))
    dots = ax.scatter(*SITES.T, c=VALUES, cmap=BLUES, s=95, edgecolor=C.ink, lw=0.7, zorder=3)
    for name, site, shift in zip("ABCDE", SITES, [(-12, -4), (0, -17), (-12, -4), (-12, -4), (0, -17)]):
        ax.annotate(name, site, shift, textcoords="offset points", ha="center", color=C.ink, weight="bold")
    ax.set(
        title="Phosphorus in 60 soil samples",
        xlabel="west to east (100 m)",
        ylabel="south to north (100 m)",
        xlim=(-0.6, WIDTH + 0.4),
        ylim=(-0.6, HEIGHT + 0.3),
        aspect="equal",
    )
    fig.colorbar(dots, ax=ax, label="mg/kg", shrink=0.85)
    save(fig, __file__, "samples")


def draw_variogram():
    h, half = pairs(SITES, VALUES)
    x, gamma, count = empirical(SITES, VALUES)
    (nugget, partial_sill, scale), _ = fit(x, gamma, count)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    near = h < EDGES[-1]
    axes[0].plot(h[near], half[near], ".", color=C.blue, ms=4.5, alpha=0.4, mew=0)
    axes[0].plot(x, gamma, "o", color=C.orange, mec="white")
    axes[0].text(
        0.1,
        14.0,
        f"{near.sum()} pairs, {np.sum(half[near] > 15)} of them above 15",
        color=C.blue,
        bbox={"fc": "white", "lw": 0, "pad": 1},
    )
    axes[0].text(0.1, 12.9, "mean of each 75 m bin", color=C.orange)
    axes[0].set(title="Every pair of samples", ylabel="half squared difference", ylim=(0, 15))
    grid = np.linspace(1e-9, 6, 400)
    axes[1].plot(grid, semivariogram(grid, nugget, partial_sill, scale), color=C.orange)
    axes[1].plot(x, gamma, "o", color=C.blue)
    for a, m in zip(x, count):
        axes[1].text(a, 0.08, m, ha="center", fontsize=9.5, color=C.blue)
    sill, reach = nugget + partial_sill, practical_range(scale)
    axes[1].axhline(sill, color=C.gray, lw=1.2, ls="--")
    axes[1].text(0.05, sill + 0.07, f"sill {sill:.2f}", color=C.gray)
    axes[1].plot([reach, reach], [0.3, 0.95 * sill], color=C.gray, lw=1.2, ls="--")
    axes[1].text(reach + 0.08, 0.5, f"practical\nrange {reach:.2f}", color=C.gray)
    axes[1].set(title="Bin means, pairs per bin, fitted curve", ylabel="semivariance", ylim=(0, 3.5))
    for ax in axes:
        ax.set(xlabel="distance $h$ (100 m)", xlim=(0, 6))
    fig.tight_layout()
    save(fig, __file__, "variogram")


def draw_spread(curves):
    x, gamma, _ = empirical(SITES, VALUES)
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.plot(x, curves[:40].T, color=C.light, lw=1)
    low, high = np.quantile(curves, [0.05, 0.95], axis=0)
    ax.plot(x, low, color=C.gray, lw=1.3, ls="--")
    ax.plot(x, high, color=C.gray, lw=1.3, ls="--")
    grid = np.linspace(1e-9, 6, 400)
    ax.plot(grid, semivariogram(grid, *TRUTH), color=C.orange)
    ax.plot(x, gamma, "o", color=C.blue)
    ax.text(6.08, 3.0, "model", color=C.orange, va="center")
    ax.text(5.75, gamma[-1] - 0.33, "our samples", color=C.blue, va="center")
    ax.text(5.75, high[-1], "9 of 10 fields\nlie between", color=C.gray, va="center")
    ax.set(
        title="Sixty samples from 40 other fields with the same semivariogram",
        xlabel="distance $h$ (100 m)",
        ylabel="semivariance",
        xlim=(0, 7),
        ylim=(0, 6.5),
    )
    save(fig, __file__, "spread")


def draw_families():
    x, gamma, count = empirical(SITES, VALUES)
    grid = np.linspace(1e-9, 6, 600)
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    for family, color, y in [
        ("Gaussian", C.violet, 0.73),
        ("spherical", C.aqua, 0.37),
        ("exponential", C.orange, 0.0),
    ]:
        p, _ = fit(x, gamma, count, family)
        ax.plot(grid, semivariogram(grid, *p, family), color=color, label=f"{family}, nugget {p[0]:.2f}")
    ax.plot(x, gamma, "o", color=C.blue, zorder=4)
    ax.axvspan(0, x[0], color=C.gray, alpha=0.1, lw=0)
    ax.text(x[0] + 0.12, 0.25, "gray: closer than the first bin mean,\nhere the model decides", color=C.gray)
    ax.legend(loc="center right", bbox_to_anchor=(1, 0.42))
    ax.set(
        title="Three curves that fit equally well",
        xlabel="distance $h$ (100 m)",
        ylabel="semivariance",
        xlim=(0, 6),
        ylim=(0, 3.5),
    )
    save(fig, __file__, "families")


def draw_trend_and_direction(slope=0.8):
    x, gamma, _ = empirical(SITES, VALUES)
    tilted = VALUES + slope * SITES[:, 0]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    ax = axes[0]
    raw, flat = empirical(SITES, tilted)[1], empirical(SITES, remove_plane(SITES, tilted))[1]
    ax.plot(x, raw, "o-", color=C.red)
    ax.plot(x, flat, "o-", color=C.aqua)
    ax.plot(x, gamma, "o", mfc="none", mec=C.blue, ms=11)
    ax.text(3.3, 6.8, "with a slope of 0.8\nper 100 m", color=C.red, ha="right", va="center")
    ax.text(5.65, 3.45, "the original samples", color=C.blue, ha="right")
    ax.text(5.65, 1.6, "after removing the plane", color=C.aqua, ha="right")
    ax.set(
        title="A trend looks like dependence without end",
        xlabel="distance $h$ (100 m)",
        ylabel="semivariance",
    )
    ax.set(xlim=(0, 6), ylim=(0, 10.5))
    ax = axes[1]
    turn = np.linspace(0, 2 * np.pi, 300)
    for rho, shade in [(0.75, C.gray), (0.5, C.gray), (0.25, C.gray)]:
        r = -np.log(rho)
        ax.plot(3 * r * np.cos(turn), r * np.sin(turn), color=shade, lw=1.4)
        ax.text(0, r + 0.06, f"{rho}", ha="center", color=C.gray, fontsize=9.5)
    ax.plot([0, 1], [0, 0], color=C.blue, lw=2.5)
    ax.plot([0, 0], [0, -1], color=C.orange, lw=2.5)
    ax.plot(0, 0, "o", color=C.ink)
    ax.text(1.08, 0, f"{np.exp(-1 / 3):.2f}", color=C.blue, va="center")
    ax.text(0.12, -1.0, f"{np.exp(-1):.2f}", color=C.orange, va="center")
    ax.set(
        title="Correlation with a point, by direction",
        xlabel="along the flow (100 m)",
        ylabel="across the flow (100 m)",
        aspect="equal",
        xlim=(-4.6, 4.6),
        ylim=(-2, 2),
    )
    fig.tight_layout()
    save(fig, __file__, "trend_and_direction")
    return raw, flat


def main():
    use_style()
    print("samples reproduced:", np.array_equal(np.column_stack(draw_samples()), SAMPLES))
    print("mean, variance:", VALUES.mean(), VALUES.var(ddof=1), "of 60; min, max", VALUES.min(), VALUES.max())
    h, half = pairs(SITES[:5], VALUES[:5])
    for d in np.unique(h.round(9)):
        g = half[np.isclose(h, d)]
        print(f"A to E, distance {d:.4f}: {len(g)} pairs, squared differences {2 * g}, gamma {g.mean():.4f}")
    h, half = pairs(SITES, VALUES)
    print(
        "all pairs:",
        len(h),
        "closer than 0.5:",
        np.sum(h < 0.5),
        "longest",
        h.max(),
        "largest half square",
        half.max(),
    )
    x, gamma, count = empirical(SITES, VALUES)
    print("bins:", *(f"{a:.2f}: {g:.2f} ({m})" for a, g, m in zip(x, gamma, count)), sep="\n  ")
    for family in ("exponential", "spherical", "Gaussian"):
        p, loss = fit(x, gamma, count, family)
        print(
            f"{family}: {p.round(3)}, sill {p[0] + p[1]:.3f}, practical range {practical_range(p[2], family):.3f}, loss {loss:.2f}"
        )
    print("model at 1, sqrt 2, 4.5:", semivariogram([1, 2**0.5, 4.5], *TRUTH))
    typo = VALUES.copy()
    typo[3] = 41
    print("sample D typed as 41:", empirical(SITES, typo)[1].round(2))
    curves = simulated_variograms()
    print("simulated: relative SD of the bins", (curves.std(axis=0, ddof=1) / curves.mean(axis=0)).round(3))
    print("  if all pairs were independent    ", np.sqrt(2 / count).round(3))
    fits = np.array([fit(x, g, count)[0] for g in curves[:500]])
    print("no levelling off within 2 km in", np.mean(practical_range(fits[:, 2]) > 20))
    print("nugget 0 in", np.mean(fits[:, 0] < 0.005), "of 500 fits; quantiles of the practical range",
          np.quantile(practical_range(fits[:, 2]), [0.1, 0.5, 0.9]))  # fmt: skip
    draw_map()
    draw_variogram()
    draw_spread(curves)
    draw_families()
    raw, flat = draw_trend_and_direction()
    print("with slope 0.8:", raw.round(2), "residuals:", flat.round(2))


if __name__ == "__main__":
    main()
