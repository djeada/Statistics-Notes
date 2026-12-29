"""Numbers and figures for notes/time_series/arima_models.md.

python scripts/time_series/arima_models.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import co2
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.stattools import acf

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Monthly means of the weekly samples; from 1965 on no month is missing.
MONTHLY = co2.load_pandas().data["co2"].resample("MS").mean()["1965":]
X, YEARS = MONTHLY.to_numpy(), MONTHLY.index.year + (MONTHLY.index.month - 1) / 12
KNOWN = 27 * 12  # the months 1965 to 1991 are used for the model, 1992 to 2001 are set aside


def difference(x, lag=1):
    x = np.asarray(x, float)
    return x[lag:] - x[:-lag]


def lag_one(x):
    d = x - np.mean(x)
    return float(d[1:] @ d[:-1] / (d @ d))


def fit(order, seasonal, x=X[:KNOWN]):
    """Maximum likelihood, with the first months treated as unknown starting values."""
    return SARIMAX(x, order=order, seasonal_order=(*seasonal, 12)).fit(disp=0)


def moving_average(theta, big_theta):
    """Coefficients of (1 + theta B)(1 + Theta B^12) for the lags 0 to 13."""
    return np.convolve([1, theta], [1, *[0] * 11, big_theta])


def moving_average_acf(coefficients, lags):
    """Autocorrelations of a moving average with these weights."""
    c = np.r_[coefficients, np.zeros(lags)]
    products = np.array([c[: len(c) - h] @ c[h:] for h in range(lags + 1)])
    return products / products[0]


def impulse(ar, ma, steps):
    """Weights psi_0, psi_1, ...: the effect of one unit of noise after 0, 1, ... steps.

    ar holds the coefficients of x_{t-1}, x_{t-2}, ...; ma the weights of w_t, w_{t-1}, ...
    """
    psi = np.zeros(steps)
    for j in range(steps):
        psi[j] = (ma[j] if j < len(ma) else 0) + sum(a * psi[j - k] for k, a in enumerate(ar, 1) if k <= j)
    return psi


def standard_errors(psi, sigma):
    """Standard error of the forecast 1, 2, ... steps ahead."""
    return sigma * np.sqrt(np.cumsum(psi**2))


AIRLINE_AR = np.r_[1, np.zeros(10), 1, -1]  # x_{t-1} + x_{t-12} - x_{t-13}


def airline_noise(x, theta, big_theta, first=None):
    """One-step errors of the model (0,1,1)(0,1,1), by its equation; unknown early noise is set to zero."""
    w = np.zeros(len(x))
    if first is not None:
        w[: len(first)] = first
    for t in range(13 if first is None else len(first), len(x)):
        guess = x[t - 1] + x[t - 12] - x[t - 13]
        guess += theta * w[t - 1] + big_theta * w[t - 12] + theta * big_theta * w[t - 13]
        w[t] = x[t] - guess
    return w


def airline_path(x, w, theta, big_theta, steps):
    """Forecasts by the equation: future noise is zero, future values are replaced by forecasts."""
    x, w = list(x), [*w, *[0.0] * steps]
    for t in range(len(x), len(x) + steps):
        guess = x[t - 1] + x[t - 12] - x[t - 13]
        x.append(guess + theta * w[t - 1] + big_theta * w[t - 12] + theta * big_theta * w[t - 13])
    return np.array(x[-steps:])


def errors_by_distance(noise, theta, big_theta, steps=36):
    """Forecast errors 1..steps months ahead from every month after 1991, coefficients unchanged."""
    out = [[] for _ in range(steps)]
    for origin in range(KNOWN, len(X)):
        reach = min(steps, len(X) - origin)
        guess = airline_path(X[:origin], noise[:origin], theta, big_theta, reach)
        for h, error in enumerate(X[origin : origin + reach] - guess):
            out[h].append(error)
    return [np.array(e) for e in out]


def last_year_plus_rise(steps=120):
    """A simple rival: the same month of 1991 plus the average yearly rise of the last ten years."""
    y = X[:KNOWN]
    rise = np.mean(y[-12:] - y[-132:-120]) / 10
    return np.array([y[-12 + k % 12] + (k // 12 + 1) * rise for k in range(steps)])


def draw_differences():
    y, when = X[:KNOWN], YEARS[:KNOWN]
    season = difference(y, 12)
    panels = [
        (when, y, "CO₂ in ppm"),
        (when[1:], difference(y), "change since last month"),
        (when[12:], season, "change since last year"),
        (when[13:], difference(season), "change of the yearly change"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(10.6, 5.4), sharex=True)
    for ax, (t, z, title) in zip(axes.flat, panels, strict=True):
        ax.plot(t, z, color=C.blue, lw=1.1)
        ax.set_title(title)
        ax.text(
            0.02,
            0.95,
            f"standard deviation {z.std(ddof=1):.2f}",
            transform=ax.transAxes,
            color=C.gray,
            va="top",
            fontsize=10,
        )
        low, high = z.min(), z.max()
        ax.set_ylim(low - 0.06 * (high - low), high + 0.22 * (high - low))
    fig.tight_layout()
    save(fig, __file__, "differences")


def draw_acf(theta, big_theta):
    z = difference(difference(X[:KNOWN], 12))
    lags = np.arange(1, 26)
    band = 1.96 / np.sqrt(len(z))
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    ax.axhspan(-band, band, color="#eeeeee", lw=0)
    ax.axhline(0, color=C.gray, lw=1)
    ax.bar(lags, acf(z, nlags=25)[1:], width=0.55, color=C.blue)
    ax.plot(lags, moving_average_acf(moving_average(theta, big_theta), 25)[1:], "D", color=C.orange, ms=5)
    ax.set(
        title="Autocorrelations after both differences",
        xlabel="lag in months",
        ylabel="correlation",
        xticks=[1, 6, 11, 12, 13, 18, 24],
        ylim=(-0.58, 0.36),
    )
    ax.set_xticklabels(["1", "6", "11", "", "13", "18", "24"])
    ax.grid(axis="x", visible=False)
    ax.text(1.7, -0.34, "model", color="#b34a12", va="center")
    ax.text(1.7, -0.25, "data", color=C.blue, va="center")
    ax.text(12, -0.55, "lag 12", color=C.gray, ha="center", va="center", fontsize=9)
    save(fig, __file__, "acf")


def draw_forecast(model):
    ahead = model.get_forecast(120)
    guess, se = ahead.predicted_mean, ahead.se_mean
    when, truth = YEARS[KNOWN:], X[KNOWN:]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.1))
    ax = axes[0]
    ax.fill_between(when, guess - 1.96 * se, guess + 1.96 * se, color=C.orange, alpha=0.25, lw=0)
    ax.plot(YEARS[KNOWN - 60 : KNOWN], X[KNOWN - 60 : KNOWN], color=C.blue, lw=1.3)
    ax.plot(when, truth, color=C.blue, lw=1.3)
    ax.plot(when, guess, color=C.orange, lw=1.3)
    ax.axvline(1991.96, color=C.ink, lw=1, ls="--")
    ax.set(title="Ten years from one origin", xlabel="year", ylabel="CO₂ (ppm)")
    ax.text(1987, 371, "known", color=C.blue)
    ax.text(1993.2, 348.5, "forecast and 95% interval", color="#b34a12")
    ax = axes[1]
    ax.fill_between(when, -1.96 * se, 1.96 * se, color=C.orange, alpha=0.25, lw=0)
    ax.axhline(0, color=C.orange, lw=1.3)
    ax.plot(when, truth - guess, color=C.blue, lw=1.5)
    ax.set(title="Observed minus forecast", xlabel="year", ylabel="ppm", xticks=range(1992, 2003, 2))
    fig.tight_layout()
    save(fig, __file__, "forecast")


def draw_widening(sigma, theta, big_theta, errors):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axes[0]
    h = np.arange(1, 31)
    curves = [
        (([0.8], [1]), C.aqua, "no difference: AR(1), φ = 0.8", (13.5, 1.0)),
        (([1], [1, -0.6]), C.violet, "ARIMA(0,1,1), θ = −0.6", (15.3, 3.15)),
        (([1], [1]), C.blue, "one difference: random walk", (9.4, 5.75)),
        (([2, -1], [1]), C.red, "two differences", (6.8, 9.7)),
    ]
    for (ar, ma), color, label, at in curves:
        ax.plot(h, standard_errors(impulse(ar, ma, 30), 1), color=color)
        ax.text(*at, label, color=color, va="center", fontsize=10)
    ax.set(
        title="How uncertainty grows",
        xlabel="steps ahead",
        ylabel="standard error of the forecast (σ = 1)",
        ylim=(0, 10.5),
    )
    ax = axes[1]
    se = standard_errors(impulse(AIRLINE_AR, moving_average(theta, big_theta), 36), sigma)
    ax.plot(np.arange(1, 37), se, color=C.orange)
    ax.plot(np.arange(1, 37), [np.sqrt(np.mean(e**2)) for e in errors], "o", color=C.blue, ms=4.5)
    ax.text(25, 0.83, "formula", color="#b34a12")
    ax.text(8.5, 1.02, "observed, forecasts\nfrom 1992 to 2001", color=C.blue, ha="center", va="center")
    ax.set(
        title="The CO₂ model",
        xlabel="months ahead",
        ylabel="size of the error (ppm)",
        ylim=(0, 1.5),
        xticks=[1, 6, 12, 18, 24, 30, 36],
    )
    fig.tight_layout()
    save(fig, __file__, "widening")


def main():
    use_style()
    y = X[:KNOWN]
    season = difference(y, 12)
    twice = difference(season)
    print(MONTHLY["1990-12":"1992-01"].round(2).to_string())
    for name, z in (
        ("level", y),
        ("d=1", difference(y)),
        ("D=1", season),
        ("d=1, D=1", twice),
        ("d=2, D=1", difference(twice)),
    ):
        print(f"{name:10} n {len(z)}, standard deviation {z.std(ddof=1):.3f}, lag 1 {lag_one(z):.2f}")
    r = acf(twice, nlags=24)
    print(
        "acf after both",
        {h: round(float(r[h]), 3) for h in (1, 2, 11, 12, 13, 24)},
        1.96 / np.sqrt(len(twice)),
    )

    rival = np.sqrt(np.mean((X[KNOWN:] - last_year_plus_rise()) ** 2))
    print("rival RMSE", round(rival, 3))
    for order, seasonal in (
        ((0, 1, 1), (0, 1, 1)),
        ((1, 1, 1), (0, 1, 1)),
        ((0, 1, 1), (1, 1, 1)),
        ((1, 1, 0), (1, 1, 0)),
    ):
        m = fit(order, seasonal)
        p = acorr_ljungbox(m.resid[13:], lags=[24], model_df=len(m.params) - 1).lb_pvalue.iloc[0]
        e = X[KNOWN:] - m.forecast(120)
        print(order, seasonal, m.params.round(4), f"AIC {m.aic:.1f} BIC {m.bic:.1f} LB {p:.4f}", end=" ")
        print(f"RMSE of ten years {np.sqrt(np.mean(e**2)):.2f}, last error {e[-1]:.2f}")
        if order == (0, 1, 1) and seasonal == (0, 1, 1):
            model = m
    theta, big_theta, variance = model.params
    sigma = np.sqrt(variance)
    weights = moving_average(theta, big_theta)
    print("sigma", sigma, "theta Theta", theta * big_theta, "standard errors", model.bse)
    print("model acf", {h: round(moving_average_acf(weights, 13)[h], 3) for h in (1, 11, 12, 13)})
    noise = airline_noise(X, theta, big_theta, model.resid)
    print("noise Dec 90, Jan 91, Dec 91:", noise[KNOWN - 13 : KNOWN - 11], noise[KNOWN - 1])
    print(
        "by the equation",
        airline_path(y, noise[:KNOWN], theta, big_theta, 1),
        "statsmodels",
        model.forecast(1),
    )
    psi = impulse(AIRLINE_AR, weights, 120)
    se = standard_errors(psi, sigma)
    print("psi", psi[[0, 1, 11, 12, 13, 24]].round(3), "se", se[[0, 11, 23, 59, 119]].round(3))
    ahead = model.get_forecast(120)
    ratio = (X[KNOWN:] - ahead.predicted_mean) / ahead.se_mean
    print(
        "ten years: largest error in standard errors",
        np.abs(ratio).max(),
        "outside",
        np.sum(np.abs(ratio) > 1.96),
    )
    errors = errors_by_distance(noise, theta, big_theta)
    for h in (1, 6, 12, 24, 36):
        e = errors[h - 1]
        inside = np.mean(np.abs(e) < 1.96 * se[h - 1])
        print(
            f"{h} months: RMSE {np.sqrt(np.mean(e**2)):.2f}, formula {se[h - 1]:.2f}, inside {inside:.2f} of {len(e)}"
        )
    psi = impulse([0.7], [1, 0.2], 200)
    print("ARMA(1,1): psi", psi[:4], "variance", psi @ psi, "gamma 1", psi[1:] @ psi[:-1])
    print("rho", [float((psi[k:] @ psi[: 200 - k]) / (psi @ psi)) for k in (1, 2, 3)])
    draw_differences()
    draw_acf(theta, big_theta)
    draw_forecast(model)
    draw_widening(sigma, theta, big_theta, errors)


if __name__ == "__main__":
    main()
