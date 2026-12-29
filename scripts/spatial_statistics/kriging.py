"""Numbers and figures for notes/spatial_statistics/kriging.md.

python scripts/spatial_statistics/kriging.py

The samples and the semivariogram come from geostatistics.py in the same folder.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import norm

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2] / "tools")]
from geostatistics import HEIGHT, MEAN, SITES, TRUTH, VALUES, WIDTH, empirical, fit, semivariogram
from statviz import BLUES, C, save, use_style

TARGET = np.array([[0.5, 0.5]])
# Two arrangements around a target at the origin: twins on one side, and one sample hidden behind another.
TWINS = np.array([[1, 0.1], [1, -0.1], [-1, 0]])
HIDDEN = np.array([[0.5, 0], [1, 0], [-1, 0]])


def ordinary_system(sites, target, model=TRUTH, family="exponential"):
    """Weights and multiplier from the semivariogram system, and the variance for a new reading."""
    n = len(sites)
    left = np.ones((n + 1, n + 1))
    left[:n, :n] = semivariogram(cdist(sites, sites), *model, family)
    left[n, n] = 0
    right = np.append(semivariogram(cdist(sites, target)[:, 0], *model, family), 1)
    solution = np.linalg.solve(left, right)
    return solution[:n], solution[n], solution @ right


def trend(sites, kind):
    """The functions whose unknown coefficients make up the mean: none, a constant, or a plane."""
    ones = np.ones((len(sites), 1))
    return {"simple": ones[:, :0], "ordinary": ones, "universal": np.hstack([ones, sites])}[kind]


def krige(sites, values, targets, kind="ordinary", model=TRUTH, mean=MEAN):
    """Predict the soil itself, without the laboratory error: prediction, error covariance, weights."""
    nugget, partial_sill, scale = model
    k = len(sites)
    between = partial_sill * np.exp(-cdist(sites, targets) / scale)
    F, f = trend(sites, kind), trend(targets, kind)
    p = F.shape[1]
    left = np.zeros((k + p, k + p))
    left[:k, :k] = partial_sill * np.exp(-cdist(sites, sites) / scale) + nugget * np.eye(k)
    left[:k, k:], left[k:, :k] = F, F.T
    right = np.vstack([between, f.T])
    solution = np.linalg.solve(left, right)  # one factorization serves all targets
    weights = solution[:k]
    known = mean if kind == "simple" else 0
    errors = partial_sill * np.exp(-cdist(targets, targets) / scale) - right.T @ solution
    return known + weights.T @ (values - known), errors, weights


def sd(errors):
    return np.sqrt(np.clip(np.diag(errors), 0, None))


def leave_one_out(model=TRUTH):
    """Errors of the readings predicted from the 59 others, and their standard deviations."""
    result = []
    for i in range(len(SITES)):
        keep = np.arange(len(SITES)) != i
        prediction, errors, _ = krige(SITES[keep], VALUES[keep], SITES[[i]], model=model)
        result.append((VALUES[i] - prediction[0], np.sqrt(errors[0, 0] + model[0])))
    return np.array(result).T


def simple_rivals():
    """Leave-one-out errors of three rules without a model: the mean, the nearest sample, inverse squares."""
    d = cdist(SITES, SITES)
    np.fill_diagonal(d, np.inf)
    inverse = d**-2.0
    mean = (VALUES - VALUES.mean()) * 60 / 59
    return mean, VALUES - VALUES[d.argmin(axis=1)], VALUES - inverse @ VALUES / inverse.sum(axis=1)


def rms(x):
    return np.sqrt(np.mean(np.square(x)))


def square(corner, size=1.0, cells=20):
    """Centers of a fine grid on a square, to average over it."""
    ticks = (np.arange(cells) + 0.5) * size / cells
    return np.array([(corner[0] + a, corner[1] + b) for a in ticks for b in ticks])


def draw_weights():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.3))
    cases = [
        ("A, B and C", SITES[:3] - TARGET, [(0, -20), (0, -20), (0, 13)]),
        ("Twins share their weight", TWINS, [(20, 6), (20, -6), (0, 13)]),
        ("One sample hides another", HIDDEN, [(0, 13), (0, 13), (0, 13)]),
    ]
    for ax, (title, sites, shifts) in zip(axes, cases):
        weights = ordinary_system(sites, np.zeros((1, 2)))[0]
        d = np.hypot(*sites.T)
        inverse = d**-2 / np.sum(d**-2)
        for site in sites:
            ax.plot([0, site[0]], [0, site[1]], color=C.light, lw=1.2, zorder=1)
        ax.plot(0, 0, "+", color=C.orange, ms=14, mew=2.5)
        ax.plot(*sites.T, "o", color=C.blue, ms=10, mec="white")
        for site, w, v, shift in zip(sites, weights, inverse, shifts):
            ax.annotate(
                f"{w:.2f}", site, shift, textcoords="offset points", ha="center", va="center", weight="bold"
            )
            shift = (
                shift[0] + (30 if shift[0] else 0),
                shift[1] + (0 if shift[0] else np.sign(shift[1]) * 14),
            )
            ax.annotate(
                f"({v:.2f})",
                site,
                shift,
                textcoords="offset points",
                ha="center",
                va="center",
                color=C.gray,
                fontsize=9.5,
            )
        ax.set(title=title, xlim=(-1.6, 1.9), ylim=(-1.3, 1.3), aspect="equal", xlabel="100 m")
        ax.set_xticks([-1, 0, 1])
        ax.set_yticks([-1, 0, 1])
    axes[0].text(0.12, 0.0, "target", color=C.orange, va="center")
    axes[0].text(
        0.1,
        0.8,
        "in brackets: weights\nby inverse squared\ndistance",
        color=C.gray,
        fontsize=9.5,
        va="center",
    )
    axes[0].set_ylabel("100 m")
    fig.tight_layout()
    save(fig, __file__, "weights")


def draw_maps():
    x, y = np.linspace(0, WIDTH, 81), np.linspace(0, HEIGHT, 65)
    targets = np.column_stack([a.ravel() for a in np.meshgrid(x, y)])
    parts = [krige(SITES, VALUES, t) for t in np.array_split(targets, 20)]
    prediction = np.concatenate([p for p, _, _ in parts]).reshape(65, 81)
    spread = np.concatenate([sd(e) for _, e, _ in parts]).reshape(65, 81)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6), sharey=True)
    grays = plt.get_cmap("Greys")
    low, high = VALUES.min(), VALUES.max()
    first = axes[0].contourf(
        x, y, prediction, levels=np.arange(7, 15.6, 0.5), cmap=BLUES, vmin=low, vmax=high
    )
    axes[0].scatter(*SITES.T, c=VALUES, cmap=BLUES, vmin=low, vmax=high, s=36, edgecolor=C.ink, lw=0.8)
    second = axes[1].contourf(x, y, spread, levels=np.arange(0.3, 1.81, 0.1), cmap=grays, vmin=0.2, vmax=2.1)
    axes[1].plot(*SITES.T, "o", color=C.blue, ms=5, mec="white")
    fig.colorbar(first, ax=axes[0], label="mg/kg", ticks=range(7, 16))
    fig.colorbar(second, ax=axes[1], label="mg/kg", ticks=np.arange(0.4, 1.9, 0.2))
    axes[0].set(title="Predicted phosphorus", ylabel="south to north (100 m)")
    axes[1].set(title="Kriging standard deviation")
    for ax in axes:
        ax.set(xlabel="west to east (100 m)", aspect="equal", xlim=(0, WIDTH), ylim=(0, HEIGHT))
        ax.grid(False)
    fig.tight_layout()
    save(fig, __file__, "maps")
    return prediction, spread


def draw_transect(y=3.5):
    x = np.linspace(0, WIDTH, 251)
    targets = np.column_stack([x, np.full_like(x, y)])
    prediction, errors, _ = krige(SITES, VALUES, targets)
    root = np.linalg.cholesky(errors + 1e-9 * np.eye(len(x)))
    fields = prediction[:, None] + root @ np.random.default_rng(3).normal(size=(len(x), 2))
    fig, ax = plt.subplots(figsize=(9, 4.4))
    band = 1.96 * sd(errors)
    ax.fill_between(x, prediction - band, prediction + band, color=C.orange, alpha=0.16, lw=0)
    ax.plot(x, fields[:, 0], color=C.gray, lw=0.9)
    ax.plot(x, fields[:, 1], color=C.violet, lw=0.9)
    ax.plot(x, prediction, color=C.orange, lw=2.6)
    near = np.abs(SITES[:, 1] - y) < 0.05
    ax.plot(SITES[near, 0], VALUES[near], "o", color=C.blue, ms=9, mec="white", zorder=5)
    line = {"arrowstyle": "-", "color": C.blue, "lw": 1}
    ax.annotate(
        "sample 15.3", (2.4, 15.3), (2.4, 16.5), color=C.blue, ha="center", va="center", arrowprops=line
    )
    ax.annotate("sample 12.0", (5.7, 12), (5.7, 9.2), color=C.blue, ha="center", va="center", arrowprops=line)
    ax.text(10.1, prediction[-1], "kriging", color=C.orange, va="center")
    ax.text(10.1, prediction[-1] - 1.6, "95% band", color=C.orange, va="center", alpha=0.8)
    ax.text(
        10.1, prediction[-1] + 2.0, "two fields that could\nhave given all samples", color=C.gray, va="center"
    )
    ax.set(
        title="Through the field from west to east, 350 m from the southern edge",
        xlabel="west to east (100 m)",
        ylabel="phosphorus (mg/kg)",
        xlim=(0, 10),
        ylim=(7.5, 17),
    )
    save(fig, __file__, "transect")


def draw_means():
    """Predictions from A to E alone, along the line y = 0 and far beyond the samples."""
    x = np.linspace(-0.5, 7, 301)
    targets = np.column_stack([x, np.zeros_like(x)])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4))
    for kind, color in [("simple", C.aqua), ("ordinary", C.orange), ("universal", C.violet)]:
        prediction, errors, _ = krige(SITES[:5], VALUES[:5], targets, kind)
        axes[0].plot(x, prediction, color=color)
        axes[1].plot(x, sd(errors), color=color)
    on_line = SITES[:5, 1] == 0
    axes[0].plot(SITES[:5][on_line, 0], VALUES[:5][on_line], "o", color=C.blue, zorder=4)
    for name, px, z, shift in [("A", 0, 10, (10, -8)), ("B", 1, 12, (0, 10)), ("E", 2, 13, (0, 10))]:
        axes[0].annotate(name, (px, z), shift, textcoords="offset points", ha="center", color=C.blue)
    axes[0].text(6.9, 19.4, "universal", color=C.violet, ha="right", va="center")
    axes[0].text(6.9, 12.5, "ordinary", color=C.orange, ha="right", va="center")
    axes[0].text(6.9, 11.0, "simple, known mean 11.5", color=C.aqua, ha="right", va="center")
    axes[1].text(5.0, 5.0, "universal", color=C.violet, ha="right", va="center")
    axes[1].text(6.9, 2.45, "ordinary", color=C.orange, ha="right", va="center")
    axes[1].text(6.9, 1.25, "simple", color=C.aqua, ha="right", va="center")
    axes[0].set(title="Prediction from A to E", ylabel="phosphorus (mg/kg)")
    axes[1].set(title="Kriging standard deviation", ylabel="mg/kg", ylim=(0, 6.8))
    for ax in axes:
        ax.set(xlabel="west to east (100 m), southern edge", xlim=(-0.5, 7))
    fig.tight_layout()
    save(fig, __file__, "means")


def main():
    use_style()
    three, z = SITES[:3], VALUES[:3]
    print("semivariances:", semivariogram([1, 2**0.5, 0.5**0.5], *TRUTH))
    weights, multiplier, variance = ordinary_system(three, TARGET)
    print(
        f"weights {weights}, multiplier {multiplier:.4f}, prediction {weights @ z:.4f}, variance {variance:.4f}"
    )
    for v in (variance, variance - TRUTH[0]):
        print(
            f"  SD {v**0.5:.4f}, 95%: {weights @ z - 1.96 * v**0.5:.3f} to {weights @ z + 1.96 * v**0.5:.3f}"
        )
    prediction, errors, _ = krige(SITES, VALUES, TARGET)
    print(
        "from all 60:",
        prediction,
        errors[0, 0] + 0.2,
        "from A to E:",
        krige(SITES[:5], VALUES[:5], TARGET)[:2],
    )
    for name, sites in [("twins", TWINS), ("hidden", HIDDEN)]:
        w, _, v = ordinary_system(sites, np.zeros((1, 2)))
        print(name, w.round(3), "variance", round(v, 3))
    print(
        "  hidden, Gaussian model:",
        ordinary_system(HIDDEN, np.zeros((1, 2)), (0, 3, 1.5), "Gaussian")[0].round(3),
    )
    print("  nugget only:", ordinary_system(TWINS, np.zeros((1, 2)), (3, 0, 1))[0::2])
    for kind in ("simple", "ordinary", "universal"):
        p, e, w = krige(three, z, TARGET, kind)
        far = krige(SITES[:5], VALUES[:5], np.array([[7.0, 0.0]]), kind)
        print(f"{kind}: weights {w.ravel().round(4)}, {p[0]:.3f}, {e[0, 0] + 0.2:.3f}; "
              f"at (7, 0): {far[0][0]:.2f}, SD {sd(far[1])[0]:.2f}")  # fmt: skip
    top = VALUES.argmax()
    p, e, _ = krige(SITES, VALUES, SITES[[top]])
    print("at the highest reading", VALUES[top], "->", p[0], "SD", sd(e)[0])
    p, e, _ = krige(SITES, VALUES, square((0, 0)))
    print(
        "hectare at A to D: mean",
        p.mean(),
        "SD of points",
        np.sqrt(np.diag(e).mean()),
        "of the mean",
        np.sqrt(e.mean()),
    )
    h, gamma, count = empirical(SITES, VALUES)
    for family in ("exponential", "spherical", "Gaussian"):
        model, _ = fit(h, gamma, count, family)
        w, _, v = ordinary_system(three, TARGET, model, family)
        print(f"fitted {family}: prediction {w @ z:.3f}, variance {v:.3f}")
    for name, model in [("true model", TRUTH), ("fitted model", fit(h, gamma, count)[0])]:
        error, spread = leave_one_out(model)
        inside = np.sum(np.abs(error) < 1.96 * spread)
        print(f"leave one out, {name}: mean {error.mean():.3f}, RMSE {rms(error):.3f}, "
              f"standardized {rms(error / spread):.3f}, {inside} of 60 inside")  # fmt: skip
    print("  mean, nearest, inverse squares:", *(round(rms(e), 3) for e in simple_rivals()))
    draw_weights()
    prediction, spread = draw_maps()
    print("above 14 mg/kg: share of the map", np.mean(prediction > 14), "expected share of the soil",
          norm.sf((14 - prediction) / spread).mean())  # fmt: skip
    print("map:", prediction.min(), prediction.max(), "SD", spread.min(), spread.max())
    draw_transect()
    draw_means()


if __name__ == "__main__":
    main()
