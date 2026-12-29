"""Numbers and figures for notes/time_series/autoregressive_models.md.

python scripts/time_series/autoregressive_models.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import nile, sunspots
from statsmodels.tsa.ar_model import AutoReg

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Invented noon temperatures: mean 5, a deviation keeps 70% from day to day, noise variance 2.04.
DAYS = np.array([3, 5, 4, 6, 8, 7, 5, 2])
MEAN, PHI, NOISE = 5.0, 0.7, 2.04
FIRST_YEAR, CUT = 1700, 1988  # sunspots: forecasts start after 1988


def variance_ar1(phi, noise):
    return noise / (1 - phi**2)


def forecast_ar1(last, steps, mean=MEAN, phi=PHI):
    return mean + phi ** np.arange(1, steps + 1) * (last - mean)


def error_sd(phi, noise, steps):
    """Standard deviation of the error of an AR(1) forecast 1, 2, ..., steps ahead."""
    return np.sqrt(noise * np.cumsum(phi ** (2 * np.arange(steps))))


def acf(phi, lags):
    """Autocorrelations of an AR(2)."""
    rho = [1, phi[0] / (1 - phi[1])]
    while len(rho) <= lags:
        rho.append(phi[0] * rho[-1] + phi[1] * rho[-2])
    return np.array(rho[: lags + 1])


def variance_ar2(phi, noise):
    rho = acf(phi, 2)
    return noise / (1 - phi[0] * rho[1] - phi[1] * rho[2])


def stationary(phi):
    """The three conditions of the triangle."""
    return phi[0] + phi[1] < 1 and phi[1] - phi[0] < 1 and abs(phi[1]) < 1


def least_squares(x):
    """Intercept and slope of x_t on x_(t-1), for one series or for one per row."""
    x = np.atleast_2d(x)
    past, now = x[:, :-1], x[:, 1:]
    centered = past - past.mean(axis=1, keepdims=True)
    slope = (centered * now).sum(axis=1) / (centered**2).sum(axis=1)
    return now.mean(axis=1) - slope * past.mean(axis=1), slope


def simulate(phi, w):
    """AR(1) paths from given noise, one per row, starting at 0."""
    x = np.zeros_like(w)
    for t in range(1, w.shape[1]):
        x[:, t] = phi * x[:, t - 1] + w[:, t]
    return x


def estimates(n, repeats=20_000, phi=PHI, seed=1):
    w = np.random.default_rng(seed).normal(size=(repeats, n + 60))
    return least_squares(simulate(phi, w)[:, 60:])[1]


def spots():
    return sunspots.load_pandas().data["SUNACTIVITY"].to_numpy()


def sunspot_forecast(lags, last_year=CUT, steps=20):
    """Forecasts and 95% limits from the data up to last_year."""
    known = spots()[: last_year - FIRST_YEAR + 1]
    fit = AutoReg(known, lags).fit()
    result = fit.get_prediction(len(known), len(known) + steps - 1)
    return result.predicted_mean, result.conf_int()


def rmse(error):
    return np.sqrt(np.mean(np.square(error)))


def rolling_errors(lags, first=1900, last=CUT, steps=20):
    """Errors of forecasts from every last known year; lags=0 stands for the mean of the past."""
    y, rows = spots(), []
    for year in range(first, last + 1):
        k = year - FIRST_YEAR + 1
        if lags:
            guess = AutoReg(y[:k], lags).fit().predict(k, k + steps - 1)
        else:
            guess = y[:k].mean()
        rows.append(guess - y[k : k + steps])
    return np.array(rows)


def draw_paths():
    w = np.random.default_rng(8).normal(size=(1, 150))
    fig, axes = plt.subplots(2, 2, figsize=(10, 5), sharex=True)
    for ax, phi, color in zip(
        axes.flat, (-0.7, 0.7, 0.95, 1.0), (C.aqua, C.blue, C.violet, C.red), strict=True
    ):
        ax.axhline(0, color="#9a9a9a", lw=1)
        ax.plot(simulate(phi, w)[0], color=color, lw=1.4)
        ax.set(title=rf"$\phi={phi:g}$", ylim=(-13, 13), xlim=(0, 150))
    for ax in axes[1]:
        ax.set_xlabel("step $t$")
    fig.tight_layout()
    save(fig, __file__, "paths")


def draw_triangle():
    cases = {"A": (0.5, 0.3), "B": (-0.5, 0.3), "C": (1.5, -0.75), "D": (-1.0, -0.6)}
    colors = {"A": C.blue, "B": C.aqua, "C": C.orange, "D": C.violet}
    fig = plt.figure(figsize=(11, 5))
    grid = fig.add_gridspec(2, 3, width_ratios=(1, 1.9, 1))
    ax = fig.add_subplot(grid[:, 1])
    x = np.linspace(-2, 2, 200)
    ax.fill([-2, 0, 2], [-1, 1, -1], color="#eef6ff", lw=0)
    ax.fill_between(x, -1, -(x**2) / 4, color="#fde3d6", lw=0)
    ax.plot([-2, 0, 2, -2], [-1, 1, -1, -1], color=C.ink, lw=1.5)
    ax.plot(x, -(x**2) / 4, color=C.gray, lw=1.2, ls="--")
    ax.text(0, 0.5, "real roots", ha="center", color="#1757ac")
    ax.text(0, -0.7, "complex roots:\nwaves", ha="center", va="center", color="#b34a12")
    ax.text(1.1, 0.12, r"$\phi_1+\phi_2=1$", rotation=-45, ha="center", va="center", fontsize=10)
    ax.text(-1.1, 0.12, r"$\phi_2-\phi_1=1$", rotation=45, ha="center", va="center", fontsize=10)
    for name, phi in cases.items():
        ax.plot(*phi, "o", color=colors[name])
        ax.text(phi[0] + (-0.2 if name in "AC" else 0.07), phi[1] + 0.05, name, color=colors[name])
    ax.set(
        title="Stationary models with two lags",
        xlabel=r"$\phi_1$",
        ylabel=r"$\phi_2$",
        xlim=(-2.1, 2.1),
        ylim=(-1.1, 1.1),
        aspect=1.3,
        xticks=[-2, -1, 0, 1, 2],
        yticks=[-1, 0, 1],
    )
    ax.grid(False)
    for name, place in (("B", grid[0, 0]), ("D", grid[1, 0]), ("A", grid[0, 2]), ("C", grid[1, 2])):
        side = fig.add_subplot(place)
        values = acf(cases[name], 14)
        side.axhline(0, color="#9a9a9a", lw=1)
        side.vlines(range(15), 0, values, color=colors[name], lw=2)
        side.plot(range(15), values, "o", color=colors[name], ms=3.5)
        side.set(title=f"{name}: ({cases[name][0]:g}, {cases[name][1]:g})", ylim=(-0.8, 1.08))
        side.set(yticks=[0, 1], xticks=[0, 5, 10], xlabel="lag" if name in "CD" else "")
        side.grid(False)
    fig.tight_layout()
    save(fig, __file__, "triangle")


def draw_estimates():
    fig, ax = plt.subplots(figsize=(7.6, 3.9))
    bins = np.arange(-0.1, 1.05, 0.025)
    for n, color, at in ((300, C.blue, (0.765, 6.6)), (30, C.orange, (0.2, 2.2))):
        values = estimates(n)
        ax.hist(values, bins, density=True, histtype="stepfilled", alpha=0.35, color=color)
        ax.text(*at, f"{n} days: mean {values.mean():.2f}", color="#b34a12" if n == 30 else color)
    ax.axvline(PHI, color=C.ink, ls="--", lw=1.3)
    ax.text(PHI + 0.01, 10, "truth 0.7", color=C.ink)
    ax.set(
        title="Estimates of $\\phi$ from 20,000 simulated series",
        xlabel=r"estimate of $\phi$",
        yticks=[],
        xlim=(0, 1.05),
        ylim=(0, 10.8),
    )
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    save(fig, __file__, "estimates")


def draw_forecast(steps=12):
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4))
    ax = axes[0]
    days = np.arange(1, 9)
    ahead = np.arange(9, 9 + steps)
    guess, sd = forecast_ar1(DAYS[-1], steps), error_sd(PHI, NOISE, steps)
    ax.axhline(MEAN, color=C.gray, ls="--", lw=1.2)
    ax.fill_between(ahead, guess - 1.96 * sd, guess + 1.96 * sd, color=C.orange, alpha=0.18, lw=0)
    ax.plot(days, DAYS, "o-", color=C.blue, lw=1.5, ms=5)
    ax.plot(ahead, guess, "o-", color=C.orange, lw=1.5, ms=5)
    ax.text(1, 5.25, "mean", color=C.gray)
    ax.text(5.6, 8.1, "observed", color=C.blue)
    ax.text(14.5, 7, "forecast and\n95% limits", color="#b34a12", ha="center")
    ax.set(
        title="Temperatures of the next days",
        xlabel="day",
        ylabel="°C",
        ylim=(-1, 10),
        xticks=range(2, 21, 3),
    )
    ax = axes[1]
    h = np.arange(1, 31)
    for phi, color, at in ((0.7, C.blue, (22, 1.6)), (0.95, C.violet, (23, 2.35)), (1.0, C.red, (15.5, 4.6))):
        ax.plot(h, error_sd(phi, 1, 30), color=color)
        ax.text(*at, rf"$\phi={phi:g}$", color=color)
    ax.set(
        title="Typical forecast error",
        xlabel="steps ahead $h$",
        ylabel=r"in units of $\sigma_w$",
        ylim=(0, 5.8),
        xticks=[1, 10, 20, 30],
    )
    fig.tight_layout()
    save(fig, __file__, "forecast")


def draw_sunspots():
    y = spots()
    year = np.arange(FIRST_YEAR, FIRST_YEAR + len(y))
    ahead = np.arange(CUT + 1, CUT + 21)
    fig, ax = plt.subplots(figsize=(9.4, 4.3))
    nine, limits = sunspot_forecast(9)
    two, _ = sunspot_forecast(2)
    known = year <= CUT
    ax.axhline(y[known].mean(), color=C.gray, ls="--", lw=1.1)
    ax.fill_between(ahead, limits[:, 0], limits[:, 1], color=C.orange, alpha=0.15, lw=0)
    ax.plot(year[known], y[known], color=C.blue, lw=1.6)
    ax.plot(year[~known], y[~known], "o", color=C.blue, ms=4.5)
    ax.plot(ahead, nine, color=C.orange)
    ax.plot(ahead, two, color=C.violet, lw=1.6)
    ax.text(1986.6, 193, "forecast starts", color=C.gray, ha="right", fontsize=10)
    ax.axvline(CUT + 0.5, color=C.gray, lw=1)
    ax.text(2001.7, 141, "nine lags,\n95% limits", color="#b34a12", ha="left")
    ax.text(2010.4, 44, "two lags", color=C.violet, ha="left")
    ax.text(1952.5, 172, "sunspots", color=C.blue, ha="right")
    ax.set(xlim=(1940, 2010), ylim=(-50, 208), ylabel="sunspots per year", title="Twenty years ahead")
    save(fig, __file__, "sunspots")


def main():
    use_style()
    print("temperature: intercept", MEAN * (1 - PHI), "variance", variance_ar1(PHI, NOISE))
    print("   half-life", np.log(0.5) / np.log(PHI), "and for 0.95", np.log(0.5) / np.log(0.95))
    print("   forecasts", forecast_ar1(2, 10).round(3), "sd", error_sd(PHI, NOISE, 10).round(3))
    print("   from eight days: intercept and slope", least_squares(DAYS))
    print("AR(2) with 1.5, -0.75: variance", variance_ar2((1.5, -0.75), 1), acf((1.5, -0.75), 2))
    for n in (30, 300):
        e = estimates(n)
        print(f"n={n}: mean estimate {e.mean():.3f}, sd {e.std():.3f}, formula {PHI - (1 + 3 * PHI) / n:.3f}")
    y = spots()
    for lags in (1, 2, 3, 8, 9, 10):
        fit = AutoReg(y, lags, hold_back=12).fit()
        print(f"{lags} lags: sd {fit.sigma2**0.5:.2f}, AIC {fit.aic:.1f}, BIC {fit.bic:.1f}")
    fit = AutoReg(y, 2).fit()
    print("two lags:", fit.params.round(3), "mean", fit.params[0] / (1 - fit.params[1:].sum()), y.mean())
    later = y[CUT - FIRST_YEAR + 1 :]
    past = y[: CUT - FIRST_YEAR + 1].mean()
    print("from 1988, error of the mean:", rmse(past - later))
    for lags in (2, 9):
        guess, limits = sunspot_forecast(lags)
        print(f"   {lags} lags: {rmse(guess - later):.1f}", guess[:3].round(), "lowest limit", limits.min())
    for lags in (0, 2, 9):
        errors = rolling_errors(lags)
        by_step = np.sqrt((errors**2).mean(axis=0))
        print(f"   {len(errors)} starts, {lags} lags: {rmse(errors):.1f}, steps 1, 5, 10, 20:", end=" ")
        print(by_step[[0, 4, 9, 19]].round(1))
    change = np.diff(y)
    print("years with a rise and a fall:", np.sum(change > 0), np.sum(change < 0))
    flow = nile.load_pandas().data["volume"].to_numpy()
    c, phi = least_squares(flow)
    print(
        "Nile AR(1):", c, phi, "returns to", c / (1 - phi), "last", flow[-1], "since 1899", flow[28:].mean()
    )
    draw_paths()
    draw_triangle()
    draw_estimates()
    draw_forecast()
    draw_sunspots()


if __name__ == "__main__":
    main()
