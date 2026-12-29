"""Numbers and figures for notes/spatial_statistics/spatial_validation.md.

python scripts/spatial_statistics/spatial_validation.py

The samples, the semivariogram and the kriging come from geostatistics.py and kriging.py in the same folder.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Circle, Rectangle
from scipy.spatial.distance import cdist

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parents[2] / "tools")]
from geostatistics import HEIGHT, SITES, TRUTH, VALUES, WIDTH, empirical, fit, practical_range, semivariogram
from kriging import krige
from statviz import C, save, use_style

N = len(SITES)
ALL = np.arange(N)
APART = cdist(SITES, SITES)
RANGE = practical_range(TRUTH[2])
SILL = TRUTH[0] + TRUTH[1]
# Eleven made-up readings along a line, for the calculation by hand.
LINE = np.array([10.0, 11.1, 11.9, 11.9, 11.8, 11.8, 12.2, 13.1, 14.2, 15.2, 15.9])


def rms(x):
    return np.sqrt(np.mean(np.square(x)))


def random_folds(folds, seed=0):
    order = np.random.default_rng(seed).permutation(N)
    return [(np.setdiff1d(ALL, part), part) for part in np.array_split(order, folds)]


def leave_one_out(buffer=0.0):
    """One sample is predicted; all others within the buffer are removed from the training data."""
    return [(ALL[(APART[i] > buffer) & (ALL != i)], np.array([i])) for i in ALL]


def blocks(columns, rows):
    """Rectangles of equal size, left out one after the other."""
    x = np.minimum(SITES[:, 0] * columns // WIDTH, columns - 1)
    y = np.minimum(SITES[:, 1] * rows // HEIGHT, rows - 1)
    label = x + columns * y
    return [(ALL[label != b], ALL[label == b]) for b in np.unique(label)]


def score(splits):
    """RMSE of kriged readings for our samples, its expectation under the model, and the distances."""
    errors, variances, distances = [], [], []
    for train, test in splits:
        prediction, error, _ = krige(SITES[train], VALUES[train], SITES[test])
        errors.append(VALUES[test] - prediction)
        variances.append(np.diag(error) + TRUTH[0])
        distances.append(APART[np.ix_(test, train)].min(axis=1))
    errors, variances, distances = map(np.concatenate, (errors, variances, distances))
    size = np.mean([len(train) for train, _ in splits])
    return {
        "ours": rms(errors),
        "expected": np.sqrt(variances.mean()),
        "median": np.median(distances),
        "size": size,
    }


def field(shift=0.0, spacing=0.2):
    """Grid over the field, or over a field of the same size that begins ``shift`` farther east."""
    x = np.arange(spacing / 2, WIDTH, spacing) + shift
    y = np.arange(spacing / 2, HEIGHT, spacing)
    return np.array([(a, b) for a in x for b in y])


def true_rmse(targets, sites=SITES):
    """Expected RMSE for new readings at the targets."""
    parts = np.array_split(targets, 10)
    variance = np.concatenate([np.diag(krige(sites, np.zeros(len(sites)), t)[1]) for t in parts])
    return np.sqrt(variance.mean() + TRUTH[0])


def typical_distance(targets, sites=SITES):
    """Median distance to the nearest sample."""
    return np.median(cdist(targets, sites).min(axis=1))


def clustered_sites(seed=0):
    """Sixty samples in six groups of ten."""
    rng = np.random.default_rng(seed)
    centers = rng.uniform([1, 1], [WIDTH - 1, HEIGHT - 1], (6, 2))
    return np.repeat(centers, 10, axis=0) + rng.normal(0, 0.4, (N, 2))


def nearest_other(sites):
    d = cdist(sites, sites)
    np.fill_diagonal(d, np.inf)
    return d.min(axis=1)


def expected_leave_one_out(sites):
    variance = []
    for i in range(len(sites)):
        others = np.delete(sites, i, axis=0)
        variance.append(krige(others, np.zeros(len(others)), sites[[i]])[1][0, 0])
    return np.sqrt(np.mean(variance) + TRUTH[0])


def smaller_training_set(size=29, repeats=20, seed=1):
    """Expected RMSE of leave-one-out when only ``size`` random others may be used."""
    rng = np.random.default_rng(seed)
    variance = []
    for i in ALL:
        for _ in range(repeats):
            train = rng.choice(np.delete(ALL, i), size, replace=False)
            variance.append(krige(SITES[train], VALUES[train], SITES[[i]])[1][0, 0])
    return np.sqrt(np.mean(variance) + TRUTH[0])


def spread_of_scores(splits, repeats=2000, seed=2):
    """Standard deviation of the RMSE over simulated fields sampled at our sites."""
    cov = TRUTH[1] * np.exp(-APART / TRUTH[2]) + TRUTH[0] * np.eye(N)
    z = np.linalg.cholesky(cov) @ np.random.default_rng(seed).normal(size=(N, repeats))
    errors = np.empty_like(z)
    for train, test in splits:
        weights = krige(SITES[train], VALUES[train], SITES[test])[2]
        errors[test] = z[test] - weights.T @ z[train]
    return np.sqrt(np.mean(errors**2, axis=0)).std()


def neighbor_mean(rows, pool, k=3):
    """Mean reading of the k nearest samples of the pool, the sample itself excluded; ties go by number."""
    d = APART[np.ix_(rows, pool)].copy()
    d[rows[:, None] == pool[None]] = np.inf
    return VALUES[pool][np.argsort(d.round(9), axis=1, kind="stable")[:, :k]].mean(axis=1)


def leakage(splits):
    """RMSE of a straight line on the neighbor mean, calculated before and after the split."""
    before, after = [], []
    everything = neighbor_mean(ALL, ALL)
    for train, test in splits:
        line = np.polyfit(everything[train], VALUES[train], 1)
        before.append(VALUES[test] - np.polyval(line, everything[test]))
        line = np.polyfit(neighbor_mean(train, train), VALUES[train], 1)
        after.append(VALUES[test] - np.polyval(line, neighbor_mean(test, train)))
    return rms(np.concatenate(before)), rms(np.concatenate(after))


def useless_maps(repeats=1000, maps=6, k=5, seed=1):
    """R squared from random smooth maps: predict by the k samples with the most similar map values."""
    rng = np.random.default_rng(seed)
    root = np.linalg.cholesky(np.exp(-((APART / 3) ** 2)) + 1e-6 * np.eye(N))
    result = np.empty((repeats, 2))
    for r in range(repeats):
        x = root @ rng.normal(size=(N, maps))
        for column, buffer in enumerate((0.0, RANGE)):
            unlike = np.where(APART <= buffer, np.inf, cdist(x, x))
            np.fill_diagonal(unlike, np.inf)
            allowed = np.isfinite(unlike)
            chosen = np.argpartition(unlike, k, axis=1)[:, :k]
            mean = allowed @ VALUES / allowed.sum(axis=1)
            errors = VALUES - VALUES[chosen].mean(axis=1)
            result[r, column] = 1 - np.sum(errors**2) / np.sum((VALUES - mean) ** 2)
    return result


def line_example(train, test=(4, 5, 6)):
    """RMSE of the nearest reading (ties averaged) and of a straight line."""
    train, test = np.array(train), np.array(test)
    d = np.abs(test[:, None] - train[None])
    nearest = np.array([LINE[train][row == row.min()].mean() for row in d])
    line = np.polyfit(train, LINE[train], 1)
    return nearest, rms(LINE[test] - nearest), line, rms(LINE[test] - np.polyval(line, test))


def draw_distance():
    d = np.linspace(1e-6, 6, 400)
    r = TRUTH[1] * np.exp(-d / TRUTH[2]) / SILL
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.plot(d, np.sqrt(2 * semivariogram(d, *TRUTH)), color=C.violet)
    ax.plot(d, np.sqrt(SILL * (1 - r**2)), color=C.orange)
    ax.axhline(np.sqrt(SILL), color=C.gray, lw=1.4, ls="--")
    ax.axvline(RANGE, color=C.gray, lw=1.2, ls=":")
    ax.text(RANGE + 0.08, 0.12, "practical range", color=C.gray)
    ax.text(2.9, 2.36, "copy the nearest sample", color=C.violet, ha="right")
    ax.text(4.4, 1.8, "ignore it and use the known mean", color=C.gray, ha="right")
    ax.text(1.35, 1.36, "best use of sample and mean", color=C.orange)
    ax.set(
        title="What a single sample at the distance $d$ is worth",
        xlabel="distance $d$ (100 m)",
        ylabel="expected RMSE (mg/kg)",
        xlim=(0, 6),
        ylim=(0, 2.6),
    )
    save(fig, __file__, "distance")


def draw_splits():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    center = 31  # the sample at (4, 2.9)
    cases = [
        ("One of ten random folds", random_folds(10)[1]),
        ("One of four blocks", blocks(2, 2)[0]),
        ("One sample with a 450 m buffer", leave_one_out(RANGE)[center]),
    ]
    for ax, (title, (train, test)) in zip(axes, cases):
        removed = np.setdiff1d(ALL, np.concatenate([train, test]))
        ax.plot(*SITES[train].T, "o", color=C.blue, ms=6)
        ax.plot(*SITES[removed].T, "o", mfc="none", mec=C.gray, ms=5, mew=0.9)
        ax.plot(*SITES[test].T, "D", color=C.orange, ms=7, mec="white", mew=0.6, zorder=4)
        ax.set(title=title, xlim=(-0.3, 10.3), ylim=(-0.3, 8.3), aspect="equal", xlabel="100 m")
        ax.grid(False)
    axes[1].add_patch(Rectangle((-0.2, -0.2), 5.2, 4.2, fc=C.orange, alpha=0.12, lw=0))
    axes[2].add_patch(Circle(SITES[center], RANGE, fc=C.gray, alpha=0.1, lw=0))
    axes[0].set_ylabel("100 m")
    fig.text(
        0.5, -0.02, "blue: used for fitting    orange: predicted    open: removed", ha="center", color=C.ink
    )
    fig.tight_layout()
    save(fig, __file__, "splits")


def draw_buffer(here, far):
    buffers = np.arange(0, 6.01, 0.25)
    scores = [score(leave_one_out(b)) for b in buffers]
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    ax.axhline(here, color=C.aqua, lw=1.4, ls="--")
    ax.axhline(far, color=C.violet, lw=1.4, ls="--")
    ax.axvline(RANGE, color=C.gray, lw=1.2, ls=":")
    ax.plot(buffers, [s["expected"] for s in scores], color=C.orange)
    ax.plot(buffers, [s["ours"] for s in scores], "o", color=C.blue, ms=5)
    ax.text(5.95, here - 0.045, "truth for this field", color=C.aqua, ha="right", va="center")
    ax.text(0.05, far + 0.045, "truth for a field 500 m away", color=C.violet, va="center")
    ax.text(RANGE + 0.07, 1.33, "practical range", color=C.gray)
    ax.text(1.45, 1.42, "expected from the model", color=C.orange)
    ax.text(3.05, 1.93, "our 60 samples", color=C.blue, ha="center")
    ax.set(
        title="Error of kriging when near samples are removed",
        xlabel="buffer (100 m)",
        ylabel="RMSE (mg/kg)",
        xlim=(-0.1, 6.1),
        ylim=(1.1, 2.0),
    )
    save(fig, __file__, "buffer")


def draw_clusters():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
    targets = field()
    for ax, sites, title in (
        (axes[0], SITES, "60 samples spread out"),
        (axes[1], clustered_sites(), "60 samples in groups"),
    ):
        left_out, wanted = np.sort(nearest_other(sites)), np.sort(cdist(targets, sites).min(axis=1))
        ax.step(np.append(left_out, 4), np.append(np.arange(1, N + 1) / N, 1), where="post", color=C.blue)
        ax.plot(wanted, np.arange(1, len(wanted) + 1) / len(wanted), color=C.orange)
        inset = ax.inset_axes([0.56, 0.1, 0.42, 0.42])
        inset.plot(*sites.T, "o", color=C.blue, ms=2.5)
        inset.set(xlim=(-0.3, 10.3), ylim=(-0.3, 8.3), aspect="equal", xticks=[], yticks=[])
        inset.grid(False)
        for side in ("top", "right"):
            inset.spines[side].set_visible(True)
        claim, truth = expected_leave_one_out(sites), true_rmse(targets, sites)
        ax.text(1.72, 0.66, f"leaving one out: RMSE {claim:.2f}", color=C.blue)
        ax.text(1.72, 0.58, f"whole field: RMSE {truth:.2f}", color=C.orange)
        ax.set(
            title=title, xlabel="distance to the nearest usable sample (100 m)", xlim=(0, 4), ylim=(0, 1.02)
        )
    axes[0].set_ylabel("share within this distance")
    fig.tight_layout()
    save(fig, __file__, "clusters")


def draw_useless(result):
    fig, ax = plt.subplots(figsize=(7.8, 4.2))
    edges = np.arange(-1.5, 0.61, 0.05)
    ax.hist(np.clip(result[:, 1], -1.499, None), edges, color=C.orange, alpha=0.75, edgecolor="white", lw=0.6)
    ax.hist(result[:, 0], edges, color=C.blue, alpha=0.75, edgecolor="white", lw=0.6)
    ax.axvline(0, color=C.ink, lw=1.3)
    ax.text(0.3, 199, "one left out", color=C.blue, ha="center")
    ax.text(-0.75, 80, "with a 450 m buffer", color=C.orange, ha="center")
    ax.text(-0.02, 180, "no better than\nthe plain mean", color=C.ink, ha="right", va="center")
    ax.set(
        title="Phosphorus “explained” by six random maps",
        xlabel="$R^2$ from validation",
        ylabel="sets of maps (of 1000)",
        xlim=(-1.5, 0.6),
        ylim=(0, 212),
    )
    ax.grid(axis="x", visible=False)
    save(fig, __file__, "useless")


def main():
    use_style()
    print(
        "practical range",
        RANGE,
        "nearest beats the mean up to",
        -TRUTH[2] * np.log(1 - (SILL / 2 - TRUTH[0]) / TRUTH[1]),
    )
    for d in (0.5, 5):
        r = TRUTH[1] * np.exp(-d / TRUTH[2]) / SILL
        print(f"distance {d}: gamma {float(semivariogram(d, *TRUTH)):.4f}, nearest {np.sqrt(2 * semivariogram(d, *TRUTH)):.3f}, "
              f"correlation {r:.3f}, best {np.sqrt(SILL * (1 - r**2)):.3f}")  # fmt: skip
    many = [score(random_folds(10, seed)) for seed in range(50)]
    print(
        "ten random folds, mean of 50:", {k: round(float(np.mean([s[k] for s in many])), 3) for k in many[0]}
    )
    for name, splits in [
        ("leave one out", leave_one_out()),
        ("blocks 200 x 200 m", blocks(5, 4)),
        ("blocks 500 x 400 m", blocks(2, 2)),
        ("buffer 200 m", leave_one_out(2)),
        ("buffer 450 m", leave_one_out(RANGE)),
    ]:
        result = {k: round(float(v), 3) for k, v in score(splits).items()}
        print(f"{name}: {result}, SD of the RMSE {spread_of_scores(splits):.3f}")
    here, far = true_rmse(field()), true_rmse(field(15))
    print("truth: this field", here, "500 m farther east", far)
    print("median distances:", typical_distance(field(0, 0.07)), typical_distance(field(15, 0.07)))
    print("29 random others:", smaller_training_set())
    print(
        "RMSE by block:",
        *(
            f"{len(t)}: {rms(VALUES[t] - krige(SITES[s], VALUES[s], SITES[t])[0]):.3f}"
            for s, t in blocks(2, 2)
        ),
    )
    refitted = []
    for train, test in leave_one_out():
        model, _ = fit(*empirical(SITES[train], VALUES[train]))
        refitted.append(VALUES[test] - krige(SITES[train], VALUES[train], SITES[test], model=model)[0])
    print("semivariogram fitted again each time:", rms(refitted))
    print("neighbor mean before and after splitting, large blocks:", leakage(blocks(2, 2)))
    clusters = clustered_sites()
    print("groups: left out", expected_leave_one_out(clusters), "whole field", true_rmse(field(), clusters),
          "median distance", np.median(nearest_other(clusters)))  # fmt: skip
    result = useless_maps()
    print("useless maps: mean", result.mean(axis=0), "positive in", np.mean(result > 0, axis=0))
    for train in ([0, 1, 2, 3, 7, 8, 9, 10], [0, 1, 9, 10]):
        nearest, a, line, b = line_example(train)
        print(f"line, trained on {train}: nearest {nearest}, RMSE {a:.4f}; line {line}, RMSE {b:.4f}")
    draw_distance()
    draw_splits()
    draw_buffer(here, far)
    draw_clusters()
    draw_useless(result)


if __name__ == "__main__":
    main()
