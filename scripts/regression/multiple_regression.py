"""Numbers and figures for notes/regression/multiple_regression.md."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import f as f_distribution
from scipy.stats import t

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# The eight flats of the note on simple regression, now with the distance from the centre.
SIZE = np.array([30, 40, 45, 50, 60, 65, 70, 80])
DISTANCE = np.array([1, 4, 2, 5, 4, 3, 5, 8])
RENT = np.array([570, 625, 685, 645, 815, 935, 930, 955])


def design(*columns):
    """Matrix with a column of ones and one column per predictor."""
    return np.column_stack([np.ones(len(columns[0])), *columns]).astype(float)


def least_squares(X, y):
    """Coefficients, standard errors, SSE and residual degrees of freedom."""
    b = np.linalg.solve(X.T @ X, X.T @ y)
    sse = np.sum((y - X @ b) ** 2)
    df = X.shape[0] - X.shape[1]
    se = np.sqrt(sse / df * np.diag(np.linalg.inv(X.T @ X)))
    return b, se, sse, df


def leftover(y, *others):
    """What remains of y after regressing it on the other predictors."""
    X = design(*others)
    return y - X @ least_squares(X, y)[0]


def f_test(sse_small, sse_big, q, df):
    """Test whether q additional coefficients are all zero."""
    statistic = (sse_small - sse_big) / q / (sse_big / df)
    return statistic, f_distribution.sf(statistic, q, df)


def simulated_coefficients(r, n=30, repetitions=500, seed=11):
    """Estimates of two coefficients that are both 1, for predictors with sample correlation r, sigma = 1."""
    rng = np.random.default_rng(seed)
    base = rng.normal(size=(n, 2))
    base = np.linalg.qr(base - base.mean(axis=0))[0] * np.sqrt(n - 1)
    X = np.column_stack([base[:, 0], r * base[:, 0] + np.sqrt(1 - r**2) * base[:, 1]])
    y = X.sum(axis=1) + rng.normal(size=(repetitions, n))
    y -= y.mean(axis=1, keepdims=True)
    return np.linalg.solve(X.T @ X, X.T @ y.T).T


def figure_flats():
    b0, b1, b2 = least_squares(design(SIZE, DISTANCE), RENT)[0]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4.9), layout="constrained")
    grid = np.array([25, 92])
    left.plot(grid, 275 + 9 * grid, color=C.gray, linestyle="--")
    left.text(91, 1112, "size alone: slope 9", ha="right")
    for d, start, end in ((2, 28, 73), (5, 34, 80), (8, 43, 86)):
        line = np.array([start, end])
        left.plot(line, b0 + b1 * line + b2 * d, color=C.orange, linewidth=1.5)
        left.text(start, b0 + b1 * start + b2 * d - 10, f"{d} km", ha="center", va="top")
    left.plot(SIZE, RENT, "o", color=C.blue, markersize=15)
    for x, y, d in zip(SIZE, RENT, DISTANCE):
        left.text(x, y - 1, d, ha="center", va="center", color="white", fontweight="bold")
    left.set(
        title="Flats at the same distance: slope 12", xlabel="size (m²)", xlim=(25, 93), ylim=(400, 1160)
    )
    left.set_ylabel("rent (euros per month)")
    left.text(70, 510, "in the circles:\nkm to the centre", color=C.gray)
    x, y = leftover(SIZE, DISTANCE), leftover(RENT, DISTANCE)
    grid = np.array([-22, 20])
    right.plot(grid, b1 * grid, color=C.orange)
    right.plot(x, y, "o", color=C.blue)
    right.text(-20.5, -90, "slope 12", va="center")
    right.set(title="What distance does not explain", xlabel="size minus its prediction from distance (m²)")
    right.set_ylabel("rent minus its prediction from distance")
    save(fig, __file__, "flats")


def figure_roles():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.2), layout="constrained")
    cases = [
        ("Confounder: include it", "distance", [("third", "size"), ("third", "rent")]),
        ("On the way: it depends", "rooms", [("size", "third"), ("third", "rent")]),
        ("Consequence: leave it out", "weeks until let", [("size", "third"), ("rent", "third")]),
    ]
    places = {"size": (0.12, 0.2), "rent": (0.88, 0.2), "third": (0.5, 0.82)}
    for ax, (title, third, arrows) in zip(axes, cases):
        for start, end in [*arrows, ("size", "rent")]:
            main_arrow = (start, end) == ("size", "rent")
            ax.annotate(
                "",
                places[end],
                places[start],
                arrowprops={
                    "arrowstyle": "-|>",
                    "color": C.ink if main_arrow else C.orange,
                    "shrinkA": 20,
                    "shrinkB": 20,
                    "linewidth": 2,
                    "mutation_scale": 16,
                },
            )
        for key, (x, y) in places.items():
            name = third if key == "third" else key
            box = {"boxstyle": "round,pad=0.45", "facecolor": "white", "edgecolor": C.gray}
            ax.text(x, y, name, ha="center", va="center", bbox=box)
        ax.set_title(title)
        ax.set(xlim=(0, 1), ylim=(0, 1))
        ax.axis("off")
    save(fig, __file__, "roles")


def figure_collinearity():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.9), sharex=True, sharey=True, layout="constrained")
    for ax, r in zip(axes, (0, 0.95)):
        b = simulated_coefficients(r)
        ax.plot(b[:, 0], b[:, 1], "o", markersize=4, color=C.blue, alpha=0.5, markeredgewidth=0)
        ax.plot(1, 1, "X", color=C.red, markersize=11, markeredgecolor="white")
        ax.set(xlabel="estimate of $\\beta_1$", xlim=(-1.1, 3.1), ylim=(-1.1, 3.1), aspect="equal")
        ax.set_title(f"Predictors with correlation {r}")
    axes[1].plot([-1.1, 3.1], [3.1, -1.1], color=C.orange, linewidth=1.5, zorder=0)
    axes[1].text(1.5, 2.2, "$b_1+b_2=2$", color=C.ink)
    axes[1].annotate("", (0.55, 1.5), (1.45, 2.2), arrowprops={"arrowstyle": "-", "color": C.gray})
    axes[0].set_ylabel("estimate of $\\beta_2$")
    axes[0].text(-0.95, -0.85, "red: true values (1, 1)\n500 simulated samples", va="center")
    save(fig, __file__, "collinearity")


def main():
    use_style()
    sst = np.sum((RENT - RENT.mean()) ** 2)
    models = {
        "size": design(SIZE),
        "distance": design(DISTANCE),
        "both": design(SIZE, DISTANCE),
    }
    fits = {}
    for name, X in models.items():
        b, se, sse, df = fits[name] = least_squares(X, RENT)
        print(
            f"{name:9} b {b.round(3)} SE {se.round(3)} t {(b / se).round(2)} SSE {sse:.0f} s {np.sqrt(sse / df):.2f}"
        )
        print(
            f"{'':9} p {(2 * t.sf(abs(b / se), df)).round(5)} half widths {(t.ppf(0.975, df) * se).round(2)}"
        )
        print(f"{'':9} R^2 {1 - sse / sst:.3f}, adjusted {1 - sse / df / (sst / 7):.3f}")
    X = models["both"]
    print("X'X =\n", X.T @ X, "\nX'y =", X.T @ RENT)
    a, z = SIZE - SIZE.mean(), DISTANCE - DISTANCE.mean()
    d = RENT - RENT.mean()
    print("centred sums: S11 S12 S22", a @ a, a @ z, z @ z, " S1y S2y", a @ d, z @ d)
    r2 = (a @ z) ** 2 / (a @ a * (z @ z))
    print(f"r of the predictors {np.sqrt(r2):.3f}, VIF {1 / (1 - r2):.2f}, size left over {1 - r2:.3f}")
    print("size on distance:", a @ z / (z @ z), " distance on size:", a @ z / (a @ a))
    print("F for distance:", f_test(fits["size"][2], fits["both"][2], 1, 5))
    print("F for both:", f_test(sst, fits["both"][2], 2, 5))
    print("per standard deviation:", 12 * SIZE.std(ddof=1), 30 * DISTANCE.std(ddof=1))
    s2, inverse = fits["both"][2] / 5, np.linalg.inv(X.T @ X)
    for flat in ((60, 4), (80, 1), (80, 8)):
        x0 = np.array([1, *flat])
        print(
            f"flat {flat}: {x0 @ fits['both'][0]:.0f}, SE of the mean {np.sqrt(s2 * x0 @ inverse @ x0):.1f}"
        )
    for r in (0, 0.95):
        b = simulated_coefficients(r, repetitions=20_000)
        print(f"r = {r}: sd of b1 {b[:, 0].std():.2f}, of the sum {b.sum(axis=1).std():.2f}")
    figure_flats()
    figure_roles()
    figure_collinearity()


if __name__ == "__main__":
    main()
