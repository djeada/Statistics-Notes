"""Numbers and figures for notes/time_series/regression_with_arma_errors.md.

python scripts/time_series/regression_with_arma_errors.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import statsmodels.api as sm
from scipy import stats
from scipy.signal import lfilter

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Made-up well: depth of the water below a mark, in cm, on the same day of nine years.
YEAR = np.arange(1, 10)
DEPTH = np.array([34.0, 31, 31, 35, 46, 48, 49, 44, 42])


def ols(x, y):
    """Straight line by least squares: intercept, slope, usual standard error of the slope, residuals."""
    xc = x - x.mean()
    slope = xc @ y / (xc @ xc)
    intercept = y.mean() - slope * x.mean()
    e = y - intercept - slope * x
    return intercept, slope, np.sqrt(e @ e / (len(x) - 2) / (xc @ xc)), e


def durbin_watson(e):
    return np.sum(np.diff(e) ** 2) / np.sum(e**2)


def lag_one(e):
    """Coefficient of the regression of e_t on e_{t-1} without intercept."""
    return e[1:] @ e[:-1] / (e[:-1] @ e[:-1])


def transformed(x, y, phi, first=True):
    """Rows of the regression after subtracting phi times the previous row.

    first=True keeps the first row, multiplied by sqrt(1 - phi^2) (Prais-Winsten);
    first=False drops it (Cochrane-Orcutt)."""
    rows = np.column_stack([np.ones(len(x)), x])
    new_rows, new_y = rows[1:] - phi * rows[:-1], y[1:] - phi * y[:-1]
    if first:
        c = np.sqrt(1 - phi**2)
        new_rows, new_y = np.vstack([c * rows[0], new_rows]), np.append(c * y[0], new_y)
    return new_rows, new_y


def quasi_difference_fit(x, y, phi, first=True):
    """Coefficients and standard errors of the regression on transformed rows."""
    rows, target = transformed(x, y, phi, first)
    coef = np.linalg.solve(rows.T @ rows, rows.T @ target)
    e = target - rows @ coef
    cov = np.linalg.inv(rows.T @ rows) * (e @ e) / (len(target) - 2)
    return coef, np.sqrt(np.diag(cov))


def newey_west(x, e, lags):
    """Standard error of an OLS slope that allows for changing variance and for correlation up to `lags`."""
    xc = x - x.mean()
    s = xc * e
    total = s @ s
    for h in range(1, lags + 1):
        total += 2 * (1 - h / (lags + 1)) * (s[h:] @ s[:-h])
    return np.sqrt(total) / (xc @ xc)


def ar1(phi, shape, rng):
    """Stationary AR(1) series with variance 1, one per row."""
    w = rng.normal(size=shape) * np.sqrt(1 - phi**2)
    w[:, 0] /= np.sqrt(1 - phi**2)
    return lfilter([1], [1, -phi], w, axis=1)


def inflation(x, phi):
    """True variance of the OLS slope divided by the one of the usual formula, for AR(1) errors."""
    xc = x - x.mean()
    gap = np.abs(np.subtract.outer(np.arange(len(x)), np.arange(len(x))))
    return xc @ phi**gap @ xc / (xc @ xc)


def many_slopes(x, phi, rng, repeats=10_000, lags=4):
    """Simulate y = 0 + AR(1) errors. x is one regressor for all or one per row.

    Returns OLS slopes, usual SE, HAC SE, GLS slopes with estimated phi, and their SE."""
    u = ar1(phi, (repeats, x.shape[-1]), rng)
    n = u.shape[1]
    x = np.broadcast_to(x, u.shape)
    xc = x - x.mean(axis=1, keepdims=True)
    sxx = np.sum(xc**2, axis=1)
    slope = np.sum(xc * u, axis=1) / sxx
    e = u - u.mean(axis=1, keepdims=True) - slope[:, None] * xc
    usual = np.sqrt(np.sum(e**2, axis=1) / (n - 2) / sxx)
    s = xc * e
    total = np.sum(s**2, axis=1)
    for h in range(1, lags + 1):
        total = total + 2 * (1 - h / (lags + 1)) * np.sum(s[:, h:] * s[:, :-h], axis=1)
    hac = np.sqrt(total) / sxx
    # One step of generalized least squares with the estimated phi, first row kept.
    p = np.sum(e[:, 1:] * e[:, :-1], axis=1) / np.sum(e[:, :-1] ** 2, axis=1)
    p = np.clip(p, -0.99, 0.99)[:, None]
    c = np.sqrt(1 - p**2)
    one = np.hstack([c, np.repeat(1 - p, n - 1, axis=1)])
    xs = np.hstack([c * x[:, :1], x[:, 1:] - p * x[:, :-1]])
    ys = np.hstack([c * u[:, :1], u[:, 1:] - p * u[:, :-1]])
    a, b, d = np.sum(one * one, axis=1), np.sum(one * xs, axis=1), np.sum(xs * xs, axis=1)
    f, g = np.sum(one * ys, axis=1), np.sum(xs * ys, axis=1)
    det = a * d - b * b
    gls, level = (a * g - b * f) / det, (d * f - b * g) / det
    r = ys - level[:, None] * one - gls[:, None] * xs
    gls_se = np.sqrt(np.sum(r**2, axis=1) / (n - 2) * a / det)
    return slope, usual, hac, gls, gls_se


def false_alarms(kind, phi, n=100, repeats=10_000, seed=3):
    """Share of slopes called significant at the 5% level although the true slope is 0: OLS, HAC, GLS."""
    rng = np.random.default_rng([seed, round(100 * phi)])
    x = np.arange(n) - (n - 1) / 2 if kind == "trend" else rng.normal(size=(repeats, n))
    slope, usual, hac, gls, gls_se = many_slopes(x, phi, rng, repeats)
    cut = stats.t.ppf(0.975, n - 2)
    return [np.mean(np.abs(b / se) > cut) for b, se in ((slope, usual), (slope, hac), (gls, gls_se))]


def hac_false_alarms(phi, n, lags, repeats=10_000, seed=4):
    """Share of false alarms with Newey-West standard errors for a trend over n years."""
    slope, _, hac, *_ = many_slopes(np.arange(float(n)), phi, np.random.default_rng(seed), repeats, lags)
    return np.mean(np.abs(slope / hac) > stats.t.ppf(0.975, n - 2))


def mean_estimated_phi(phi, n, repeats=10_000, seed=5):
    """Average of the estimated phi from the residuals of a line through n points."""
    u = ar1(phi, (repeats, n), np.random.default_rng(seed))
    x = np.arange(n) - (n - 1) / 2
    e = u - u.mean(axis=1, keepdims=True) - np.outer(u @ x / (x @ x), x)
    return np.mean(np.sum(e[:, 1:] * e[:, :-1], axis=1) / np.sum(e[:, :-1] ** 2, axis=1))


def small_statistic(value, n=9, repeats=200_000, seed=1):
    """Chance of a Durbin-Watson statistic up to `value` for a line through n points with independent errors."""
    u = np.random.default_rng(seed).normal(size=(repeats, n))
    x = np.arange(n) - (n - 1) / 2
    e = u - u.mean(axis=1, keepdims=True) - np.outer(u @ x / (x @ x), x)
    return np.mean(np.sum(np.diff(e, axis=1) ** 2, axis=1) / np.sum(e**2, axis=1) <= value)


def nile():
    data = sm.datasets.nile.load_pandas().data
    return data["year"].to_numpy(float), data["volume"].to_numpy(float)


def figure_well():
    a, b, _, e = ols(YEAR, DEPTH)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4))
    ax = axes[0]
    ax.plot([0.7, 9.3], [a + 0.7 * b, a + 9.3 * b], color=C.orange)
    ax.vlines(YEAR, a + b * YEAR, DEPTH, color=C.light, lw=2)
    ax.plot(YEAR, DEPTH, "o", color=C.blue)
    ax.text(8.2, 51.5, "+2 cm a year", color=C.orange, ha="center")
    ax.set(title="Depth of the water", xlabel="year", ylabel="cm below the mark", ylim=(55.5, 28))
    ax.set_xticks(YEAR)
    ax = axes[1]
    ax.axhline(0, color=C.orange, lw=1.5)
    ax.plot(YEAR, e, "o-", color=C.blue, lw=1.2)
    for t, value in zip(YEAR, e, strict=True):
        ax.text(
            t - (0.12 if t == 8 else 0),
            value + (0.7 if value > 0 else -0.7),
            f"{value:.0f}".replace("-", "−"),
            color=C.blue,
            ha="center",
            va="bottom" if value > 0 else "top",
        )
    ax.set(title="Residuals come in runs", xlabel="year", ylabel="cm from the line", ylim=(-8.5, 8.5))
    ax.set_xticks(YEAR)
    fig.tight_layout()
    save(fig, __file__, "well")


def figure_slopes():
    phi, n = 0.6, 100
    x = np.arange(n) - (n - 1) / 2
    slope, usual, *_ = many_slopes(x, phi, np.random.default_rng(8))
    fig, ax = plt.subplots(figsize=(8, 4.2))
    scale = 1000  # slopes per thousand years are easier to read than 0.003
    ax.hist(scale * slope, bins=60, density=True, color=C.blue, alpha=0.35)
    grid = np.linspace(-26, 26, 400)
    ax.plot(grid, stats.norm.pdf(grid, 0, scale * usual.mean()), color=C.red)
    ax.text(4.6, 0.095, "what the usual\nstandard error claims", color=C.red)
    ax.text(12.5, 0.026, "10,000 simulated\nslopes", color=C.blue)
    ax.set(xlabel="estimated slope × 1000 (true slope 0)", ylabel="density", xlim=(-26, 26), ylim=(0, 0.13))
    save(fig, __file__, "slopes")


def figure_false_alarms():
    phis = np.round(np.arange(0, 0.96, 0.1), 2)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2), sharey=True)
    for ax, kind in zip(axes, ("trend", "noise"), strict=True):
        rates = 100 * np.array([false_alarms(kind, phi) for phi in phis])
        print(kind, dict(zip(phis.tolist(), rates.round(1).tolist(), strict=True)))
        for column, color in ((0, C.red), (1, C.violet), (2, C.blue)):
            ax.plot(phis, rates[:, column], "o-", ms=4, color=color)
        ax.axhline(5, color=C.gray, lw=1.2, ls="--")
        ax.set(xlabel=r"$\phi$ of the errors", ylim=(0, 72), xlim=(-0.02, 0.92))
    axes[0].set(title="Predictor: time", ylabel="false alarms in percent")
    axes[1].set(title="Predictor: white noise")
    axes[0].text(0.43, 33, "usual SE", color=C.red, ha="right")
    axes[0].text(0.86, 27, "HAC", color=C.violet, ha="left")
    axes[0].text(0.86, 9, "GLS", color=C.blue, ha="left", va="center")
    axes[1].text(0.45, 11, "all three stay close to 5%", color=C.gray, ha="center")
    fig.tight_layout()
    save(fig, __file__, "false_alarms")


def figure_nile():
    year, flow = nile()
    step = (year >= 1899).astype(float)
    a, b, _, e = ols(year, flow)
    a2, b2, _, e2 = ols(step, flow)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2), width_ratios=(1.6, 1))
    ax = axes[0]
    ax.plot(year, flow, color=C.blue, lw=1.2, marker="o", ms=3)
    ax.plot(year, a + b * year, color=C.orange)
    for side in (step == 0, step == 1):
        ax.plot(year[side], (a2 + b2 * step)[side], color=C.violet)
    ax.text(1951, 590, "step in 1899", color=C.violet)
    ax.plot([1957, 1953], [622, 845], color=C.violet, lw=0.8)
    ax.text(1918, 1290, "straight line", color=C.orange)
    ax.plot([1917, 1893], [1290, 1005], color=C.orange, lw=0.8)
    ax.set(title="Yearly flow of the Nile at Aswan", ylabel=r"$10^8$ cubic metres", ylim=(430, 1400))
    ax = axes[1]
    lags = np.arange(1, 11)
    acf = [[r[h:] @ r[:-h] / (r @ r) for h in lags] for r in (e, e2)]
    ax.bar(lags - 0.2, acf[0], 0.38, color=C.orange)
    ax.bar(lags + 0.2, acf[1], 0.38, color=C.violet)
    ax.axhspan(-0.196, 0.196, color=C.light, alpha=0.5, lw=0)
    ax.text(1.8, 0.355, "around the line", color=C.orange)
    ax.text(10.4, -0.27, "around the step", color=C.violet, ha="right")
    ax.set(title="Autocorrelation of residuals", xlabel="lag in years", ylim=(-0.32, 0.45), xticks=lags)
    fig.tight_layout()
    save(fig, __file__, "nile")


def main():
    use_style()
    a, b, se, e = ols(YEAR, DEPTH)
    print(f"well: intercept {a:.3f}, slope {b:.4f}, SE {se:.4f}, t {b / se:.3f}", end=", ")
    print(f"p {2 * stats.t.sf(b / se, 7):.4f}, SSE {e @ e:.1f}, residuals {e.round(6)}")
    phi, dw = lag_one(e), durbin_watson(e)
    print(f"DW {dw:.4f}, phi {phi:.4f}, chance of so small a DW {small_statistic(dw):.4f}")
    print("transformed", *(v.tolist() for v in transformed(YEAR, DEPTH, phi, first=False)))
    for first in (False, True):
        coef, ses = quasi_difference_fit(YEAR, DEPTH, phi, first)
        t = coef[1] / ses[1]
        df = 8 + first - 2
        p = 2 * stats.t.sf(t, df)
        print(f"first row kept: {first}: {coef.round(4)}, SE {ses.round(4)}, t {t:.3f}, p {p:.3f}")
    print("Newey-West, 1 lag:", newey_west(YEAR, e, 1), "variance factor", inflation(YEAR, phi))
    current = phi
    for _ in range(50):
        coef, ses = quasi_difference_fit(YEAR, DEPTH, current)
        current = lag_one(DEPTH - coef[0] - coef[1] * YEAR)
    print("iterated:", current, coef, ses)

    trend = np.arange(100.0)
    for p in (0.3, 0.6, 0.9):
        print(f"phi {p}: variance factor {inflation(trend, p):.2f}, limit {(1 + p) / (1 - p):.2f}", end="; ")
    print()
    noise_x = np.random.default_rng(5).normal(size=(20_000, 100))
    slope, _, _, gls, _ = many_slopes(noise_x, 0.8, np.random.default_rng(6), 20_000)
    print(f"phi 0.8, x noise: variance ratio GLS/OLS {gls.var() / slope.var():.3f}, theory {0.36 / 1.64:.3f}")
    slope, _, _, gls, _ = many_slopes(trend, 0.8, np.random.default_rng(7), 20_000)
    print(f"phi 0.8, x trend: variance ratio GLS/OLS {gls.var() / slope.var():.3f}")
    slope, usual, *_ = many_slopes(trend, 0.6, np.random.default_rng(8))
    print(f"phi 0.6: SD of slopes {slope.std():.5f}, mean usual SE {usual.mean():.5f}")

    for n, lags in ((100, 4), (100, 12), (500, 12)):
        print(f"HAC, phi 0.6, n {n}, {lags} lags: {hac_false_alarms(0.6, n, lags):.3f}")
    print("mean of estimated phi:", mean_estimated_phi(0.5, 9), mean_estimated_phi(0.9, 100))

    year, flow = nile()
    step = (year >= 1899).astype(float)
    for name, x in (("line", year - 1870), ("step", step)):
        a, b, se, e = ols(x, flow)
        hac = newey_west(x, e, 4)
        print(f"Nile {name}: {a:.1f}, {b:.3f}, SE {se:.4f}, t {b / se:.2f}, HAC {hac:.4f}", end=", ")
        print(f"DW {durbin_watson(e):.3f}, r1 {e[1:] @ e[:-1] / (e @ e):.3f}, SSE {e @ e:.0f}")
        fit = sm.tsa.ARIMA(flow, exog=x, order=(1, 0, 0)).fit()
        print("   AR(1) errors:", fit.params.round(4), fit.bse.round(4), "AIC", round(fit.aic, 1))
    figure_well()
    figure_slopes()
    figure_false_alarms()
    figure_nile()


if __name__ == "__main__":
    main()
