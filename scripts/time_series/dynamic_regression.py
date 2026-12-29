"""Numbers and figures for notes/time_series/dynamic_regression.md.

python scripts/time_series/dynamic_regression.py

Data: US macroeconomic series 1959-2009 from statsmodels (macrodata).
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

FIRST = 5  # first quarter used in all regressions: four lags of growth exist (1960Q2)


def series():
    """Quarter labels, growth of real GDP in percent per quarter, unemployment rate, its change."""
    data = sm.datasets.macrodata.load_pandas().data
    quarter = data["year"].to_numpy() + (data["quarter"].to_numpy() - 1) / 4
    gdp, rate = data["realgdp"].to_numpy(), data["unemp"].to_numpy()
    growth = np.append(np.nan, 100 * np.diff(np.log(gdp)))
    return quarter, growth, rate, np.append(np.nan, np.diff(rate))


def lagged(x, lags, start=FIRST):
    """Columns x_t, x_{t-1}, ..., x_{t-lags} for t >= start."""
    t = np.arange(start, len(x))
    return np.column_stack([x[t - k] for k in range(lags + 1)])


def least_squares(rows, y):
    """Coefficients, standard errors and residuals; a column of ones is added in front."""
    rows = np.column_stack([np.ones(len(y)), rows])
    coef = np.linalg.solve(rows.T @ rows, rows.T @ y)
    e = y - rows @ coef
    cov = np.linalg.inv(rows.T @ rows) * (e @ e) / (len(y) - rows.shape[1])
    return coef, cov, e


def long_run(weights, delta=0.0):
    """Total effect of the lag weights when a share delta of last period's y is carried over."""
    return np.sum(weights) / (1 - delta)


def pulse_response(weights, delta, steps):
    """Effect on y of a one-period unit pulse in x, 0, 1, ..., steps - 1 periods later."""
    out = []
    for h in range(steps):
        previous = out[-1] if out else 0.0
        out.append(delta * previous + (weights[h] if h < len(weights) else 0.0))
    return np.array(out)


def cross_correlation(x, y, lags):
    """Correlation of x_{t-k} with y_t for every k in lags."""
    x, y, n = x - x.mean(), y - y.mean(), len(x)
    pairs = (((x[: n - k], y[k:]) if k >= 0 else (x[-k:], y[: n + k])) for k in lags)
    return np.array([a @ b for a, b in pairs]) / np.sqrt((x @ x) * (y @ y))


def prewhiten(x, y, order=2):
    """Fit an AR model to x and send both series through the same filter."""
    x, y = x - x.mean(), y - y.mean()
    past = np.column_stack([x[order - j : len(x) - j] for j in range(1, order + 1)])
    phi = np.linalg.lstsq(past, x[order:], rcond=None)[0]
    past_y = np.column_stack([y[order - j : len(y) - j] for j in range(1, order + 1)])
    return phi, x[order:] - past @ phi, y[order:] - past_y @ phi


def ar_path(x, order, steps):
    """Fit an autoregression with intercept to x and continue it."""
    past = np.column_stack([x[order - j : len(x) - j] for j in range(1, order + 1)])
    coef, _, _ = least_squares(past, x[order:])
    path = list(x)
    for _ in range(steps):
        path.append(coef[0] + sum(coef[j] * path[-j] for j in range(1, order + 1)))
    return np.array(path[-steps:])


def lag_forecast(growth, change, future_growth, lags=3):
    """Forecast the changes of the unemployment rate from a given path of future growth.

    The lag regression is fitted to the past; its last residual fades out with its lag-1 coefficient."""
    coef, _, e = least_squares(lagged(growth, lags), change[FIRST:])
    phi = e[1:] @ e[:-1] / (e[:-1] @ e[:-1])
    full, last = np.append(growth, future_growth), len(growth) - 1
    return np.array(
        [
            coef[0] + sum(coef[1 + k] * full[last + h - k] for k in range(lags + 1)) + phi**h * e[-1]
            for h in range(1, len(future_growth) + 1)
        ]
    )


def backtest(first_origin=80, horizon=4):
    """Root mean squared error of the forecast unemployment rate, 1 to `horizon` quarters ahead."""
    _, growth, rate, change = series()
    errors = {"true growth": [], "forecast growth": [], "no growth": [], "no change": []}
    for last in range(first_origin, len(rate) - horizon):
        g, d = growth[: last + 1], change[: last + 1]
        ahead = slice(last + 1, last + 1 + horizon)
        forecasts = {
            "true growth": lag_forecast(g, d, growth[ahead]),
            "forecast growth": lag_forecast(g, d, ar_path(g[1:], 2, horizon)),
            "no growth": ar_path(d[1:], 2, horizon),
            "no change": np.zeros(horizon),
        }
        for name, steps in forecasts.items():
            errors[name].append(rate[last] + np.cumsum(steps) - rate[ahead])
    return {name: np.sqrt(np.mean(np.square(e), axis=0)) for name, e in errors.items()}, len(
        errors["no change"]
    )


def figure_recession():
    quarter, growth, rate, _ = series()
    use = quarter >= 2007
    fig, axes = plt.subplots(2, 1, figsize=(8, 5.2), sharex=True, height_ratios=(1, 1.1))
    x = np.arange(use.sum())
    colors = [C.red if g < 0 else C.aqua for g in growth[use]]
    axes[0].bar(x, growth[use], color=colors, width=0.7)
    axes[0].axhline(0, color=C.gray, lw=0.8)
    axes[0].set(title="Growth of output, percent per quarter", ylim=(-1.9, 1.1))
    axes[1].plot(x, rate[use], "o-", color=C.blue, ms=5)
    axes[1].set(title="Unemployment rate, percent", ylim=(4, 10.2))
    axes[1].annotate(
        "output grows again,\nunemployment still rises",
        (9.85, 9.6),
        (4.6, 9.2),
        color=C.gray,
        va="center",
        arrowprops={"arrowstyle": "->", "color": C.gray},
    )
    labels = [f"Q{round(4 * (q % 1)) + 1}" + (f"\n{int(q)}" if q % 1 == 0 else "") for q in quarter[use]]
    axes[1].set_xticks(x, labels)
    for ax in axes:
        ax.grid(axis="x", visible=False)
    axes[1].set_xlim(-0.6, 10.9)
    fig.tight_layout()
    save(fig, __file__, "recession")


def figure_effects(weights, errors, carried, patch):
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2))
    ax = axes[0]
    k = np.arange(len(weights))
    ax.bar(k, weights, color=C.blue, alpha=0.45, width=0.6)
    ax.errorbar(k, weights, 1.96 * errors, fmt="o", color=C.blue, capsize=4)
    ax.axhline(0, color=C.gray, lw=0.8)
    ax.set(
        title="Weight of each quarter", xlabel="quarters after the growth", ylabel="points of unemployment"
    )
    ax.set_xticks(k)
    ax = axes[1]
    steps = np.arange(9)
    paths = (
        (np.cumsum(pulse_response(weights, 0, 9)), C.blue, "weights for four quarters", (8, 0.465)),
        (np.cumsum(pulse_response(*carried, 9)), C.orange, "unemployment carried over", (8, 0.35)),
        (np.cumsum(pulse_response([patch], 0, 9)), C.red, "same quarter only, AR(1) errors", (8, 0.155)),
    )
    for path, color, label, place in paths:
        ax.plot(steps, -path, "o-", color=color, ms=4)
        ax.text(*place, label, color=color, ha="right")
    ax.set(
        title="After a quarter with 1% less output",
        xlabel="quarters after the loss",
        ylabel="unemployment rate, points higher",
        ylim=(0, 0.52),
    )
    fig.tight_layout()
    save(fig, __file__, "effects")


def figure_prewhitening(raw, clean, lags, band):
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4), sharey=True)
    for ax, values, title in zip(axes, (raw, clean), ("Raw series", "After prewhitening"), strict=True):
        ax.axhspan(-band, band, color=C.light, alpha=0.5, lw=0)
        ax.bar(lags, values, color=[C.blue if k >= 0 else C.orange for k in lags], width=0.6)
        ax.axhline(0, color=C.gray, lw=0.8)
        ax.set(title=title, xlabel="lag of growth in quarters", xticks=lags, ylim=(-0.78, 0.22))
    axes[0].set_ylabel("correlation with the change\nof unemployment")
    axes[0].text(-3, -0.42, "unemployment\nfirst", color=C.orange, ha="center", va="top")
    axes[0].text(4, -0.42, "growth\nfirst", color=C.blue, ha="center", va="top")
    fig.tight_layout()
    save(fig, __file__, "prewhitening")


def figure_backtest(errors):
    fig, ax = plt.subplots(figsize=(8, 4.3))
    h = np.arange(1, 5)
    for name, color, label, dy in (
        ("no change", C.gray, "no change", 0.03),
        ("no growth", C.violet, "unemployment alone", 0.03),
        ("forecast growth", C.blue, "with forecast growth", -0.04),
        ("true growth", C.red, "with the true future growth", 0.0),
    ):
        ax.plot(h, errors[name], "o-", color=color, ms=5)
        ax.text(4.08, errors[name][-1] + dy, label, color=color, va="center")
    ax.set(
        xlabel="quarters ahead",
        ylabel="typical error (RMSE), points",
        xticks=h,
        xlim=(0.9, 5.6),
        ylim=(0, 1.15),
    )
    save(fig, __file__, "backtest")


def main():
    use_style()
    quarter, growth, rate, change = series()
    y = change[FIRST:]
    print(f"{len(y)} quarters from {quarter[FIRST]}, mean growth {np.nanmean(growth):.3f}")
    for i in range(191, 203):
        print(f"  {quarter[i]:.2f}: growth {growth[i]:.2f}, rate {rate[i]:.1f}, change {change[i]:.1f}")
    for lags in range(5):
        rows = lagged(growth, lags)
        coef, cov, e = least_squares(rows, y)
        se, sum_se = np.sqrt(np.diag(cov)), np.sqrt(cov[1:, 1:].sum())
        dw = np.sum(np.diff(e) ** 2) / (e @ e)
        print(f"lags 0-{lags}: {coef.round(3)}, SE {se.round(3)}, sum {coef[1:].sum():.3f}", end=" ")
        print(f"(SE {sum_se:.3f}), R2 {1 - e @ e / np.sum((y - y.mean()) ** 2):.3f}, DW {dw:.2f}")
        fit = sm.tsa.ARIMA(y, exog=rows, order=(1, 0, 0)).fit()
        print(f"   AR(1) errors: {fit.params.round(3)}, SE {fit.bse.round(3)}", end=", ")
        print(f"sum {fit.params[1 : 2 + lags].sum():.3f}, AIC {fit.aic:.1f}")
        if lags == 0:
            patch = fit.params[1]
        if lags == 3:
            weights, errors = coef[1:], se[1:]
            print(f"   growth that keeps the rate: {-coef[0] / coef[1:].sum():.3f}")
            print("   fitted for 2009Q3:", coef[0] + rows[-1] @ coef[1:], "terms", rows[-1] * coef[1:])
    rows = np.column_stack([change[FIRST - 1 : -1], lagged(growth, 1)])
    coef, cov, e = least_squares(rows, y)
    print(f"with last change: {coef.round(3)}, SE {np.sqrt(np.diag(cov)).round(3)}", end=", ")
    print(f"long run {long_run(coef[2:], coef[1]):.3f}, DW {np.sum(np.diff(e) ** 2) / (e @ e):.2f}")
    print("   response", pulse_response(coef[2:], coef[1], 6).round(3))
    carried = (coef[2:], coef[1])

    g, d = growth[1:], change[1:]
    lags = np.arange(-5, 7)
    raw = cross_correlation(g, d, lags)
    phi, white, filtered = prewhiten(g, d)
    clean = cross_correlation(white, filtered, lags)
    band = 2 / np.sqrt(len(white))
    acf = [
        np.sum((g - g.mean())[h:] * (g - g.mean())[: len(g) - h]) / np.sum((g - g.mean()) ** 2)
        for h in range(6)
    ]
    print("acf of growth", np.round(acf, 3), "AR(2)", phi.round(3), "band", round(band, 3))
    print("raw  ", dict(zip(lags.tolist(), raw.round(2).tolist(), strict=True)))
    print("clean", dict(zip(lags.tolist(), clean.round(2).tolist(), strict=True)))
    print("weights from the clean correlations", (clean[5:10] * filtered.std() / white.std()).round(3))
    for k in (4, -1):
        smear = sum(weights[j] * acf[abs(k - j)] for j in range(4)) * g.std() / d.std()
        print(f"correlation at {k} implied by the weights: {smear:.3f}")

    errors_by_horizon, number = backtest()
    print(number, "forecast origins from", quarter[80])
    for name, values in errors_by_horizon.items():
        print(f"  {name}: {values.round(3)}")
    figure_recession()
    figure_effects(weights, errors, carried, patch)
    figure_prewhitening(raw, clean, lags, band)
    figure_backtest(errors_by_horizon)


if __name__ == "__main__":
    main()
