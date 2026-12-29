"""Numbers and figures for notes/spatial_statistics/spatial_regression.md."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import Normalize, TwoSlopeNorm
from scipy import stats
from scipy.optimize import minimize_scalar

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from spatial_autocorrelation import moran_of_residuals, residual_moran
from spatial_data_and_distance import (
    DISTRICTS,
    GREEN,
    colour_legend,
    draw_cells,
    empty_map,
    zone_means,
)
from spatial_weights import HEAT, grid_weights, row_standardize
from statviz import BLUES, DIVERGING, C, save, use_style

TENS = (
    zone_means(GREEN, 2, 2).ravel() / 10
)  # green area of the nine districts in units of 10 percentage points
ROW, COLUMN = np.divmod(np.arange(9), 3)
W9 = row_standardize(grid_weights(3, 3))
RHO, BETA = 0.5, -1.2  # chosen for the example of the lag model


def design(*predictors):
    return np.column_stack([np.ones(len(predictors[0])), *predictors])


def least_squares(X, y, covariance=None):
    """Estimates, standard errors and residuals; with a covariance matrix this is GLS with known covariance."""
    if covariance is None:
        inverse = np.linalg.inv(X.T @ X)
        b = inverse @ X.T @ y
        e = y - X @ b
        return b, np.sqrt(e @ e / (len(y) - X.shape[1]) * np.diag(inverse)), e
    inverse = np.linalg.inv(X.T @ np.linalg.solve(covariance, X))
    b = inverse @ X.T @ np.linalg.solve(covariance, y)
    return b, np.sqrt(np.diag(inverse)), y - X @ b


def error_covariance(strength, W, variance=1.0):
    """Covariance of u = strength W u + noise."""
    A = np.linalg.inv(np.eye(len(W)) - strength * W)
    return variance * A @ A.T


def slope_spread(x, strength, W):
    """Standard deviation of the OLS slope: the true one, the one that OLS believes in, and that of GLS."""
    X, S = design(x), error_covariance(strength, W)
    inverse = np.linalg.inv(X.T @ X)
    sandwich = inverse @ X.T @ S @ X @ inverse
    M = np.eye(len(x)) - X @ inverse @ X.T
    believed = np.trace(M @ S) / (len(x) - 2) * inverse
    gls = np.linalg.inv(X.T @ np.linalg.solve(S, X))
    return np.sqrt([sandwich[1, 1], believed[1, 1], gls[1, 1]])


def fit_spatial(kind, X, y, W, eigenvalues=None):
    """Maximum likelihood for the "error" model (y = Xb + u, u = r W u + e) or the "lag" model.

    For a given r the coefficients are those of least squares, so only r has to be searched.
    Returns r, the coefficients, their standard errors for this r, the variance and the log-likelihood.
    """
    n = len(y)
    eigenvalues = np.linalg.eigvals(W).real if eigenvalues is None else eigenvalues

    def solve(r):
        A = np.eye(n) - r * W
        yy, XX = A @ y, (A @ X if kind == "error" else X)
        inverse = np.linalg.inv(XX.T @ XX)
        b = inverse @ XX.T @ yy
        variance = np.sum((yy - XX @ b) ** 2) / n
        loglik = np.log(1 - r * eigenvalues).sum() - n / 2 * (np.log(2 * np.pi * variance) + 1)
        return loglik, b, np.sqrt(variance * np.diag(inverse)), variance

    bounds = (1 / eigenvalues.min() + 1e-4, 1 / eigenvalues.max() - 1e-4)
    r = minimize_scalar(lambda r: -solve(r)[0], bounds=bounds, method="bounded", options={"xatol": 1e-8}).x
    loglik, b, se, variance = solve(r)
    return r, b, se, variance, loglik


def impacts(rho, beta, W):
    """Entry i, j: change of the expected outcome of i when the predictor of j rises by one unit."""
    return beta * np.linalg.inv(np.eye(len(W)) - rho * W)


def simulate(repetitions=2000, side=10, seed=11):
    """A region of 100 districts with a fixed smooth predictor: how do the estimators do?"""
    rng = np.random.default_rng(seed)
    n = side * side
    W = row_standardize(grid_weights(side, side))
    eigenvalues = np.linalg.eigvals(W).real
    x = np.linalg.solve(np.eye(n) - 0.7 * W, rng.normal(size=n))
    x = 1.5 * (x - x.mean()) / x.std()
    X, spread = design(x), np.linalg.inv(np.eye(n) - 0.6 * W)
    multiplier = np.linalg.inv(np.eye(n) - RHO * W)
    t = stats.t.ppf(0.975, n - 2)
    covered, lag = [], []
    for _ in range(repetitions):
        noise = rng.normal(size=n)
        y = X @ [30, BETA] + spread @ noise
        b, se, _ = least_squares(X, y)
        _, b_ml, se_ml, _, _ = fit_spatial("error", X, y, W, eigenvalues)
        covered.append([abs(b[1] - BETA) < t * se[1], abs(b_ml[1] - BETA) < 1.96 * se_ml[1], b[1], b_ml[1]])
        y = multiplier @ (X @ [15, BETA] + noise)
        naive = least_squares(design(W @ y, x), y)[0]
        ml = fit_spatial("lag", X, y, W, eigenvalues)
        lag.append([naive[1], naive[2], ml[0], ml[1][1], least_squares(X, y)[0][1]])
    return np.array(covered, dtype=float), np.array(lag)


# Figures --------------------------------------------------------------------------------------------------


def signed(value, digits=1):
    text = f"{value:+.{digits}f}"
    return text[1:] if float(text) == 0 else text.replace("-", "−")


def labels(values, digits=1):
    text = [f"{letter}\n{signed(v, digits)}" for letter, v in zip(DISTRICTS, values)]
    return np.array(text).reshape(3, 3)


def figure_residuals():
    """The regression line, its residuals on the map, and the residuals once the lake is in the model."""
    b, _, e = least_squares(design(TENS), HEAT)
    e_lake = least_squares(design(TENS, COLUMN), HEAT)[2]
    fig, axes = plt.subplots(1, 3, figsize=(11.6, 4.0), layout="constrained", width_ratios=[1.25, 1, 1])
    ax = axes[0]
    ax.plot([5, 65], b[0] + b[1] * np.array([0.5, 6.5]), color=C.orange)
    for x, y, letter, side in zip(TENS * 10, HEAT, DISTRICTS, COLUMN):
        ax.plot(x, y, "o", color=(C.red, C.gray, C.blue)[side], markersize=8)
        left = letter in "BE"
        ax.text(
            x - 1.3 if left else x + 1.3,
            y - 0.5 * (letter == "B") + 0.15,
            letter,
            ha="right" if left else "left",
        )
    for height, name, colour in ((32.6, "west", C.red), (32.0, "middle", C.gray), (31.4, "east", C.blue)):
        ax.plot(50, height, "o", color=colour, markersize=7)
        ax.text(52, height, name, va="center")
    ax.set(xlabel="share of green area (%)", ylabel="temperature (°C)", title="Nine districts")
    ax.set(xlim=(4, 66), ylim=(22, 33.2))
    norm = TwoSlopeNorm(0, -3, 3)
    for ax, values, title in ((axes[1], e, "Residuals"), (axes[2], e_lake, "With the lake in the model")):
        empty_map(ax)
        draw_cells(ax, values.reshape(3, 3), DIVERGING, norm, labels(values))
        ax.set_title(title)
    colour_legend(fig, axes[1:], DIVERGING, norm, "residual (°C)")
    save(fig, __file__, "residuals")


PATTERNS = {
    "rising from north to south": (ROW.astype(float), C.blue),
    "green area of the town": (TENS, C.orange),
    "chessboard": ((ROW + COLUMN) % 2.0, C.aqua),
}


def figure_spread():
    """True over believed standard error of the OLS slope for three maps of the predictor."""
    fig, ax = plt.subplots(figsize=(7.4, 4.4), layout="constrained")
    strengths = np.linspace(0, 0.9, 46)
    for name, (x, colour) in PATTERNS.items():
        ratios = [np.divide(*slope_spread(x, s, W9)[:2]) for s in strengths]
        ax.plot(strengths, ratios, color=colour)
        ax.text(0.915, ratios[-1], name, va="center")
    ax.axhline(1, color=C.gray, linestyle="--", linewidth=1.3)
    ax.text(0.915, 1, "OLS is right about itself", color=C.gray, va="center")
    ax.text(0.01, 1.83, "OLS is too confident", va="center")
    ax.text(0.01, 0.42, "OLS is too modest", va="center")
    ax.set(xlabel="strength λ of the dependence between the errors", ylabel="true / claimed standard error")
    ax.set(title="The pattern of the predictor decides", xlim=(0, 0.9), ylim=(0.3, 2.0))
    save(fig, __file__, "spread")


def figure_impacts():
    """What happens when only the centre becomes greener by 10 points."""
    fig, axes = plt.subplots(1, 2, figsize=(8.6, 4.2), layout="constrained")
    norm = Normalize(0, 1.8)
    change = np.zeros(9)
    change[4] = BETA
    panels = ((change, "Error model"), (impacts(RHO, BETA, W9)[:, 4], "Lag model"))
    for ax, (values, title) in zip(axes, panels):
        empty_map(ax)
        draw_cells(ax, -values.reshape(3, 3), BLUES, norm, labels(values, 2))
        ax.set_title(title)
    colour_legend(fig, axes, BLUES, norm, "cooling (°C)")
    save(fig, __file__, "impacts")


def main():
    use_style()
    X, lake = design(TENS), design(TENS, COLUMN)
    b, se, e = least_squares(X, HEAT)
    print("OLS", b.round(2), "SE", se.round(2), "SSE", (e @ e).round(2), "s2", (e @ e / 7).round(2))
    half = stats.t.ppf(0.975, 7) * se[1]
    print("95 % interval", (b[1] + half * np.array([-1, 1])).round(2), "residuals", e.round(2))
    observed, expected, p = residual_moran(X, HEAT, W9, 200000)
    print(f"Moran of the residuals: observed {observed:.2f}, expected {expected:.2f}, p {p:.4f}")
    b2, se2, e2 = least_squares(lake, HEAT)
    print("with lake", b2.round(2), "SE", se2.round(2), "residuals", e2.round(2))
    observed, expected, p = residual_moran(lake, HEAT, W9)
    print(f"Moran of the residuals: observed {observed:.2f}, expected {expected:.2f}, p {p:.2f}")
    loglik = [-9 / 2 * (np.log(2 * np.pi * (r @ r) / 9) + 1) for r in (e, e2)]
    print("log-likelihood without and with lake", np.round(loglik, 1))
    link = np.polyfit(TENS, COLUMN, 1)[0]
    print(f"column on green {link:.3f}: {b2[1]:.3f} + {b2[2]:.3f} x {link:.3f} = {b2[1] + b2[2] * link:.3f}")
    for kind in ("error", "lag"):
        for name, D in (("", X), ("with lake", lake)):
            r, coefficients, _, _, loglik = fit_spatial(kind, D, HEAT, W9)
            print(kind, name, f"{r:.2f}", coefficients.round(2), f"log-likelihood {loglik:.1f}")

    print("\nthree thermometers")
    S = np.array([[1, 0.8, 0], [0.8, 1, 0], [0, 0, 1]])
    ones, values = np.ones((3, 1)), np.array([31, 30, 25])
    mean, sd, _ = least_squares(ones, values, S)
    weights = np.linalg.solve(S, ones[:, 0])
    print("GLS", mean.round(2), "variance", (sd**2).round(3), "weights", (weights / weights.sum()).round(3))
    print("plain mean", values.mean().round(2), "variance", (S.sum() / 9).round(3))
    print("two districts, strength 0.5\n", error_covariance(0.5, np.array([[0, 1], [1, 0]])).round(3))

    print("\nstandard errors of the slope (true, believed, GLS), sigma = 1, strength 0.6")
    for name, (x, _) in PATTERNS.items():
        spread = slope_spread(x, 0.6, W9)
        print(f"{name:28}", spread.round(3), "ratio", (spread[0] / spread[1]).round(2))
    P = impacts(RHO, BETA, W9)
    print("\nimpact of E", P[:, 4].round(2), "sum", P[:, 4].sum().round(2))
    direct, total = np.trace(P) / 9, P.sum() / 9
    print(f"average direct {direct:.2f}, total {total:.2f}, indirect {total - direct:.2f}")
    r, coefficients, _, _, _ = fit_spatial("error", X, HEAT, W9)
    raw = HEAT - X @ coefficients
    white = raw - r * W9 @ raw
    print(
        "Moran of the raw and the whitened residuals",
        [moran_of_residuals(v, W9).round(2) for v in (raw, white)],
    )

    covered, lag = simulate()
    print(
        "\nerror model, 100 districts: intervals that contain the slope (OLS, ML)",
        covered[:, :2].mean(axis=0).round(3),
    )
    print(
        "mean and SD of the slope (OLS, ML)",
        covered[:, 2:].mean(axis=0).round(3),
        covered[:, 2:].std(axis=0).round(3),
    )
    names = ("rho, OLS on Wy", "beta, OLS on Wy", "rho, ML", "beta, ML", "slope, OLS without Wy")
    for name, column in zip(names, lag.T):
        print(f"lag model, {name:22} mean {column.mean():.3f}, SD {column.std():.3f}")

    figure_residuals()
    figure_spread()
    figure_impacts()


if __name__ == "__main__":
    main()
