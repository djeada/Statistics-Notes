"""Numbers and figures for notes/resampling_and_model_assessment/validation_and_model_selection.md.

Twenty made-up trips by car: speed in km/h and fuel in litres per 100 km. The curve behind
them is known, so the error on new trips can be calculated exactly (about 12 seconds).
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from numpy.polynomial import legendre

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

SPEED = np.array([37, 42, 50, 54, 54, 64, 66, 69, 81, 85, 86, 103, 108, 112, 115, 117, 119, 125, 136, 156])
FUEL = np.array(
    [6.5, 5.9, 5.8, 5.8, 5.0, 6.1, 6.8, 4.7, 4.8, 5.1, 6.5, 6.7, 7.5, 7.5, 7.3, 7.4, 7.3, 8.2, 7.7, 9.5]
)
NOISE = 0.6
DEGREES = range(10)
GRID = np.linspace(30, 160, 1301)


def curve(v):
    """The true mean consumption, unknown to the models."""
    return 3 + 100 / v + 0.00025 * v**2


def design(v, degree):
    """Columns 1, v, v^2, ... in a numerically harmless form."""
    return legendre.legvander((v - 95) / 65, degree)


MIDPOINTS = 30.05 + 0.1 * np.arange(1300)
ON_GRID = design(MIDPOINTS, max(DEGREES))
TRUTH = curve(MIDPOINTS)


def coefficients(v, y, degree):
    return np.linalg.lstsq(design(v, degree), y, rcond=None)[0]


def rmse_on_new_trips(b, degree):
    """Exact for speeds spread evenly from 30 to 160 km/h, noise included."""
    return np.sqrt(NOISE**2 + np.mean((ON_GRID[:, : degree + 1] @ b - TRUTH) ** 2))


def cross_validation(v, y, degree, folds):
    """RMSE of the predictions for the trips that were left out."""
    squares = 0
    for test in folds:
        train = np.setdiff1d(np.arange(len(y)), test)
        b = coefficients(v[train], y[train], degree)
        squares += np.sum((y[test] - design(v[test], degree) @ b) ** 2)
    return np.sqrt(squares / sum(map(len, folds)))


def leave_one_out(v, y, degree):
    """The same with one trip per fold, from a single fit: e / (1 - leverage)."""
    x = design(v, degree)
    hat = x @ np.linalg.pinv(x)
    return np.sqrt(np.mean(((y - hat @ y) / (1 - np.diag(hat))) ** 2))


def criteria(v, y, degree):
    """AIC, corrected AIC and BIC up to a constant; the noise variance is a parameter too."""
    n, k = len(y), degree + 2
    fit = n * np.log(np.mean((y - design(v, degree) @ coefficients(v, y, degree)) ** 2))
    return fit + 2 * k, fit + 2 * k * n / (n - k - 1), fit + np.log(n) * k


def make_folds(n, k, rng):
    return np.array_split(rng.permutation(n), k)


def compare_rules(rng, repetitions=500, n=20):
    """Error on new trips of the degree chosen by each rule, over many simulated data sets."""
    names = [
        "training error",
        "half and half",
        "5 folds",
        "leave one out",
        "AIC",
        "AICc",
        "BIC",
        "best possible",
    ]
    errors = np.empty((repetitions, len(names)))
    chosen = np.empty((repetitions, len(names)), dtype=int)
    for r in range(repetitions):
        v = rng.uniform(30, 160, n)
        y = curve(v) + rng.normal(0, NOISE, n)
        fits = [coefficients(v, y, d) for d in DEGREES]
        new = np.array([rmse_on_new_trips(b, d) for d, b in enumerate(fits)])
        half, five = make_folds(n, 2, rng), make_folds(n, 5, rng)
        table = np.array([
            [np.mean((y - design(v, d) @ fits[d]) ** 2) for d in DEGREES],
            [cross_validation(v, y, d, half[:1]) for d in DEGREES],
            [cross_validation(v, y, d, five) for d in DEGREES],
            [leave_one_out(v, y, d) for d in DEGREES],
            *np.array([criteria(v, y, d) for d in DEGREES]).T,
            new,
        ])  # fmt: skip
        chosen[r] = table.argmin(1)
        errors[r] = new[chosen[r]]
    return names, errors, chosen


def nearest_mean(x_train, y_train, x):
    """A simple classifier: choose the class whose mean is nearer. The last axis holds the columns."""
    a, b = x_train[y_train == 0].mean(0), x_train[y_train == 1].mean(0)
    return ((x - b) ** 2 - (x - a) ** 2).sum(-1) < 0


def leakage(rng, n=50, genes=5000, keep=20, k=10):
    """Cross-validated accuracy on pure noise: genes chosen before, and inside, the folds."""
    x = rng.normal(size=(n, genes))
    y = rng.permutation(np.repeat([0, 1], n // 2))

    def best(rows):
        z = x[rows] - x[rows].mean(0)
        return np.argsort(-np.abs(z.T @ (y[rows] - y[rows].mean())) / np.sqrt((z**2).sum(0)))[:keep]

    before = best(np.arange(n))
    hits = np.zeros(2)
    for test in make_folds(n, k, rng):
        train = np.setdiff1d(np.arange(n), test)
        for i, columns in enumerate((before, best(train))):
            hits[i] += np.sum(
                nearest_mean(x[np.ix_(train, columns)], y[train], x[np.ix_(test, columns)]) == y[test]
            )
    return hits / n


def scaling(rng, n=50, k=10):
    """The same with 20 fixed genes: standardized with all rows, and inside the folds."""
    x = rng.normal(size=(n, 20)) * np.exp(rng.normal(size=20))
    y = rng.permutation(np.repeat([0, 1], n // 2))
    hits = np.zeros(2)
    for test in make_folds(n, k, rng):
        train = np.setdiff1d(np.arange(n), test)
        for i, rows in enumerate((np.arange(n), train)):
            z = (x - x[rows].mean(0)) / x[rows].std(0)
            hits[i] += np.sum(nearest_mean(z[train], y[train], z[test]) == y[test])
    return hits / n


def tuning(rng, n=40, models=50, k=5):
    """Pure noise again: best of 50 cross-validated accuracies, and nested cross-validation."""
    x = rng.normal(size=(n, models, 3))
    y = rng.permutation(np.repeat([0, 1], n // 2))

    def scores(rows):
        hits = np.zeros(models)
        for test in make_folds(len(rows), k, rng):
            train, test = np.delete(rows, test), rows[test]
            hits += np.sum(nearest_mean(x[train], y[train], x[test]) == y[test][:, None], axis=0)
        return hits / len(rows)

    hits = 0
    for test in make_folds(n, k, rng):
        train = np.setdiff1d(np.arange(n), test)
        m = np.argmax(scores(train))
        hits += np.sum(nearest_mean(x[train, m], y[train], x[test, m]) == y[test])
    return scores(np.arange(n)).max(), hits / n


def patients(rng, people=20, visits=10, k=5):
    """Repeated visits, diagnosis unrelated to the measurements: folds of visits, folds of people."""
    who = np.repeat(np.arange(people), visits)
    y = rng.permutation(np.repeat([0, 1], people // 2))[who]
    x = rng.normal(size=(people, 5))[who] + 0.3 * rng.normal(size=(len(who), 5))
    distance = ((x[:, None] - x) ** 2).sum(2)
    out = []
    by_people = [np.flatnonzero(np.isin(who, group)) for group in make_folds(people, k, rng)]
    for folds in (make_folds(len(who), k, rng), by_people):
        hits = 0
        for test in folds:
            train = np.setdiff1d(np.arange(len(who)), test)
            nearest = train[distance[np.ix_(test, train)].argmin(1)]
            hits += np.sum(y[nearest] == y[test])
        out.append(hits / len(who))
    return out


def figure_fits():
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.plot(SPEED, FUEL, "o", color=C.blue)
    for degree, color, text, xy in (
        (1, C.gray, "degree 1", (161.5, 8.55)),
        (2, C.aqua, "degree 2", (161.5, 10.1)),
        (9, C.orange, "degree 9", (40.5, 7.4)),
    ):
        ax.plot(GRID, design(GRID, degree) @ coefficients(SPEED, FUEL, degree), color=color)
        ax.text(*xy, text, color=color)
    ax.set(ylim=(3.5, 11), xlim=(28, 176), xlabel="speed in km/h", ylabel="litres per 100 km")
    ax.set_title("Three models for the same twenty trips")
    save(fig, __file__, "fits")


def figure_errors(table):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for column, color, text, xy in (
        (0, C.blue, "on the trips used for fitting", (3.6, 0.36)),
        (1, C.orange, "leaving out one trip at a time", (2.75, 4.6)),
        (2, C.ink, "on new trips", (5.6, 1.07)),
    ):
        ax.semilogy(DEGREES, table[:, column], "o-", color=color)
        ax.text(*xy, text, color=color)
    ax.set(
        xticks=DEGREES,
        yticks=[0.5, 1, 2, 5, 10, 20, 50],
        yticklabels=["0.5", "1", "2", "5", "10", "20", "50"],
    )
    ax.minorticks_off()
    ax.set(xlabel="degree of the polynomial", ylabel="RMSE in litres per 100 km", ylim=(0.3, 90))
    ax.set_title("The training error only falls")
    save(fig, __file__, "errors")


def figure_folds():
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.5), width_ratios=(1, 1.25))
    names = {"fit": "#cfe3fa", "judge": C.orange, "choose": "#a58ef0"}

    def cell(ax, x, y, kind, w=1.0, h=0.8):
        ax.add_patch(plt.Rectangle((x, y), w * 0.94, h, fc=names[kind], ec="white"))

    for r in range(5):
        for c in range(5):
            cell(axes[0], c, -r, "judge" if r == c else "fit")
        axes[0].text(-0.15, 0.4 - r, f"round {r + 1}", ha="right", va="center", color=C.gray)
    axes[0].set(xlim=(-1.4, 5.1), ylim=(-4.4, 1.7), title="Cross-validation")
    ax = axes[1]
    for c in range(5):
        cell(ax, c, 0, "judge" if c == 4 else "fit")
    ax.text(5.15, 0.4, "outer round 5", va="center", color=C.gray)
    for r in range(4):
        for c in range(4):
            cell(ax, c, -1.6 - 0.8 * r, "choose" if r == c else "fit", h=0.64)
        ax.text(4.15, -1.28 - 0.8 * r, f"inner round {r + 1}", va="center", color=C.gray)
    ax.set(xlim=(-0.1, 7.2), ylim=(-4.4, 1.7), title="Nested cross-validation")
    axes[0].text(0, 1.15, "fit", color="#5b9be8")
    axes[0].text(0.6, 1.15, "judge", color=C.orange)
    ax.text(0, 1.15, "fit", color="#5b9be8")
    ax.text(0.5, 1.15, "choose the degree", color=C.violet)
    ax.text(3.1, 1.15, "judge the choice", color=C.orange)
    for ax in axes:
        ax.set_axis_off()
    fig.tight_layout()
    save(fig, __file__, "folds")


def figure_optimism(tuned, leaked):
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.8), sharex=True)
    panels = (
        (axes[0], tuned, 2.5, "Best of 50 models", ("score of\nthe winner", "nested")),
        (
            axes[1],
            leaked,
            2,
            "20 genes out of 5,000",
            ("chosen before\nthe folds", "chosen inside\nthe folds"),
        ),
    )
    for ax, data, step, title, labels in panels:
        bins = np.arange(10 - step / 2, 105, step)
        for column, color in ((1, C.blue), (0, C.red)):
            ax.hist(
                100 * data[:, column],
                bins=bins,
                color=color,
                alpha=0.85,
                weights=np.full(len(data), 100 / len(data)),
            )
        top = ax.get_ylim()[1]
        ax.axvline(50, color=C.ink, ls="--", lw=1.2)
        ax.text(100 * data[:, 0].mean(), top * 1.03, labels[0], color=C.red, ha="center", va="bottom")
        ax.text(30, top * 0.5, labels[1], color=C.blue, ha="center", va="bottom")
        ax.text(49, top * 1.2, "truth 50%", ha="right", fontsize=10)
        ax.set(ylim=(0, top * 1.35), xlim=(14, 104), xlabel="reported accuracy in percent", title=title)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("percent of simulations")
    fig.tight_layout()
    save(fig, __file__, "optimism")


def main():
    use_style()
    table = []
    print("degree  training  leave-one-out  new trips     AIC    AICc     BIC")
    for d in DEGREES:
        b = coefficients(SPEED, FUEL, d)
        train = np.sqrt(np.mean((FUEL - design(SPEED, d) @ b) ** 2))
        table.append((train, leave_one_out(SPEED, FUEL, d), rmse_on_new_trips(b, d)))
        print(f"{d:6d} {train:9.3f} {table[-1][1]:14.3f} {table[-1][2]:10.3f}",
              " ".join(f"{c:7.2f}" for c in criteria(SPEED, FUEL, d)))  # fmt: skip
    b = np.polyfit(SPEED, FUEL, 2)
    print("degree 2:", b, "lowest at", -b[1] / (2 * b[0]))
    print("degree 9 at 156 and 160 km/h:", design(np.array([156.0, 160]), 9) @ coefficients(SPEED, FUEL, 9))
    rng = np.random.default_rng(1)
    five = [
        [cross_validation(SPEED, FUEL, d, f) for d in range(6)]
        for f in (make_folds(20, 5, rng) for _ in range(200))
    ]
    print(
        "5 folds, 200 divisions: degree chosen",
        np.bincount(np.argmin(five, 1)),
        "score of degree 2 from",
        np.min(five, 0)[2],
        "to",
        np.max(five, 0)[2],
    )
    half = [
        [cross_validation(SPEED, FUEL, d, f[:1]) for d in range(6)]
        for f in (make_folds(20, 2, rng) for _ in range(200))
    ]
    print(
        "one half held out: degree chosen",
        np.bincount(np.argmin(half, 1)),
        "score of degree 2 from",
        np.min(half, 0)[2],
        "to",
        np.max(half, 0)[2],
    )

    names, errors, chosen = compare_rules(rng)
    for i, name in enumerate(names):
        print(f"{name:15s} median RMSE {np.median(errors[:, i]):.3f}, above 1: {np.mean(errors[:, i] > 1):.3f},"
              f" degree {np.bincount(chosen[:, i], minlength=10)}")  # fmt: skip

    leaked = np.array([leakage(rng) for _ in range(200)])
    tuned = np.array([tuning(rng) for _ in range(300)])
    visits = np.array([patients(rng) for _ in range(200)])
    scaled = np.array([scaling(rng) for _ in range(300)])
    for name, data in (("leakage", leaked), ("scaling", scaled), ("tuning", tuned), ("patients", visits)):
        print(name, "mean", data.mean(0).round(3), "sd", data.std(0).round(3))

    figure_fits()
    figure_errors(np.array(table))
    figure_folds()
    figure_optimism(tuned, leaked)


if __name__ == "__main__":
    main()
