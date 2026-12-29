"""Numbers and figures for notes/time_series/statistical_moments_and_time_series.md.

python scripts/time_series/statistical_moments_and_time_series.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import elnino, macrodata

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

LAGS = 24  # autocorrelations that enter the standard error of the sea temperature


def sea():
    """Monthly temperature of the sea off Peru (region Nino 1+2), 61 years times 12 months."""
    return elnino.load_pandas().data.iloc[:, 1:].to_numpy(float)


def without_season(table):
    """Subtract the mean of each calendar month and add the overall mean again."""
    return (table - table.mean(axis=0) + table.mean()).ravel()


def autocorrelations(x, lags):
    d = x - x.mean()
    return np.array([(d[h:] * d[: len(d) - h]).sum() for h in range(lags + 1)]) / (d * d).sum()


def inflation(rho, n):
    """Var(mean) divided by sigma^2/n, exactly, from rho(0), rho(1), ..., rho(n-1)."""
    h = np.arange(1, n)
    return 1 + 2 * np.sum((1 - h / n) * np.asarray(rho)[1:n])


def estimated_inflation(x, lags=LAGS):
    """The same from data, with weights that fade out linearly up to `lags`."""
    r = autocorrelations(x, lags)
    h = np.arange(1, lags + 1)
    return 1 + 2 * np.sum((1 - h / (lags + 1)) * r[1:])


def growth():
    data = macrodata.load_pandas().data
    when = (data["year"] + (data["quarter"] - 1) / 4).to_numpy()[1:]
    return when, 100 * np.diff(np.log(data["realgdp"].to_numpy()))


def rolling(x, width, statistic):
    """Trailing window: the value at position i uses x[i - width + 1], ..., x[i]."""
    windows = np.lib.stride_tricks.sliding_window_view(x, width)
    return statistic(windows, axis=1)


def sample_sd(windows, axis):
    return np.std(windows, axis=axis, ddof=1)


def sea_figure():
    table = sea()
    x = without_season(table)
    when = 1950 + (np.arange(len(x)) + 0.5) / 12
    fig, ax = plt.subplots(figsize=(9.4, 4.4))
    ax.plot(when, x, color=C.blue, lw=0.9)
    ax.axhline(x.mean(), color=C.gray, lw=1, ls="--")
    for i, mean in enumerate(table[:60].reshape(6, -1).mean(axis=1)):
        ax.hlines(mean, 1950 + 10 * i, 1960 + 10 * i, color=C.orange, lw=3)
        ax.text(1955 + 10 * i, 19.75, f"{mean:.2f}", color=C.orange, ha="center")
    ax.text(1949.3, 20.35, "mean of the decade", color=C.orange)
    ax.set(ylabel="°C, season removed", xlabel="year", ylim=(19.4, 28.2))
    ax.set_title("Temperature of the sea off Peru")
    save(fig, __file__, "sea")


def correlations_figure():
    r = autocorrelations(without_season(sea()), 36)
    h = np.arange(37)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(h, r, 0.55, color=C.blue)
    ax.plot(h, r[1] ** h, color=C.orange)
    ax.axhline(0, color=C.gray, lw=0.8)
    ax.text(13, 0.36, "0.91 to the power h", color=C.orange)
    ax.text(4.5, -0.16, "the data", color=C.blue)
    ax.set(xlabel="distance h in months", ylabel="autocorrelation", ylim=(-0.25, 1.05))
    ax.set_title("The memory of the sea fades faster than a simple model says")
    save(fig, __file__, "correlations")


def sensors(number, days, rng):
    """Thermometers with an error of their own (SD 0.5) and daily noise (SD 1) around 20 degrees."""
    own = rng.normal(0, 0.5, size=(number, 1))
    return 20 + own + rng.normal(0, 1, size=(number, days))


def ergodic_figure():
    rng = np.random.default_rng(3)
    days = np.arange(1, 1001)
    same = 20 + rng.normal(0, np.sqrt(1.25), size=(6, 1000))
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.2), sharey=True)
    for ax, x, title in (
        (axes[0], same, "all errors new each day"),
        (axes[1], sensors(6, 1000, rng), "each thermometer has its own error"),
    ):
        means = np.cumsum(x, axis=1) / days
        ax.semilogx(days, means.T, color=C.blue, lw=1.2)
        ax.axhline(20, color=C.orange, lw=1.5)
        ax.set(title=title, xlabel="days averaged", ylim=(18, 22))
        ax.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1,000"])
    axes[0].set_ylabel("mean so far (°C)")
    axes[0].text(1100, 20.15, "true mean", color=C.orange, ha="right")
    fig.tight_layout()
    save(fig, __file__, "ergodic")


def rolling_figure():
    when, g = growth()
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    axes[0].plot(when, g, color="#b5b5b5", lw=1)
    for width, color, height in ((8, C.violet, 2.75), (20, C.orange, 3.25)):
        axes[0].plot(when[width - 1 :], rolling(g, width, sample_sd), color=color)
        axes[0].text(1984, height, f"SD of the last {width} quarters", color=color, va="center")
    axes[0].set(ylabel="percent per quarter", xlabel="year", ylim=(-2.6, 4.3))
    axes[0].set_title("Growth of the US economy")
    noise = np.random.default_rng(5).normal(size=240)
    axes[1].plot(noise, ".", color="#b5b5b5", ms=3)
    axes[1].plot(np.arange(11, 240), rolling(noise, 12, np.mean), color=C.orange)
    axes[1].set(title="Rolling mean of 12 values of pure noise", xlabel="t", ylim=(-3.3, 3.3))
    fig.tight_layout()
    save(fig, __file__, "rolling")


def main():
    use_style()
    table = sea()
    x = without_season(table)
    n, s = len(x), x.std(ddof=1)
    print(f"sea: {n} months, mean {x.mean():.2f}, s {s:.2f}, simple SE {s / np.sqrt(n):.3f}")
    decades = table[:60].reshape(6, -1).mean(axis=1)
    print("decades", decades.round(2), f"SD {decades.std(ddof=1):.2f}, simple formula {s / np.sqrt(120):.2f}")
    rho = 0.8 ** np.arange(4)
    grid = 0.8 ** np.abs(np.subtract.outer(np.arange(4), np.arange(4)))
    print("grid\n", grid.round(3), "sum", grid.sum().round(3), "over 16:", (grid.sum() / 16).round(3))
    print(f"SE {np.sqrt(grid.sum()) / 4:.2f} sigma, worth {4 / inflation(rho, 4):.2f} values")
    print(f"mean of s^2: {4 / 3 * (1 - grid.sum() / 16):.2f} sigma^2")
    for phi in (-0.5, 0, 0.5, 0.8, 0.9, 0.95):
        factor = (1 + phi) / (1 - phi)
        exact = inflation(phi ** np.arange(100.0), 100)
        print(
            f"phi {phi}: factor {factor:.2f}, 100 values worth {100 / factor:.1f} (exact {100 / exact:.1f})"
        )
    r = autocorrelations(x, 36)
    print(
        "autocorrelations 1, 2, 3, 6, 9, 12:", r[[1, 2, 3, 6, 9, 12]].round(2), "0.91^12", round(0.91**12, 2)
    )
    first_order = (1 + r[1]) / (1 - r[1])
    factor = estimated_inflation(x)
    for name, value in (("first order", first_order), ("sum of autocorrelations", factor)):
        print(f"{name}: factor {value:.1f}, worth {n / value:.0f} months, SE {s * np.sqrt(value / n):.2f}")
    print("factor with 12, 36, 48 lags:", [round(estimated_inflation(x, k), 1) for k in (12, 36, 48)])
    years = table.mean(axis=1)
    print(f"years: s {years.std(ddof=1):.2f}, autocorrelation {autocorrelations(years, 1)[1]:.2f},", end=" ")
    print(f"SE {years.std(ddof=1) / np.sqrt(61):.2f}; decades expected {s * np.sqrt(factor / 120):.2f}")
    long = sensors(2000, 1000, np.random.default_rng(8))
    print(f"SD between the 1,000-day means of 2,000 thermometers: {long.mean(axis=1).std():.2f}")
    when, g = growth()
    before, after = g[when < 1984], g[(when >= 1984) & (when < 2008)]
    print(
        f"growth: SD before 1984 {before.std(ddof=1):.2f} ({len(before)}), 1984-2007 {after.std(ddof=1):.2f} ({len(after)})"
    )
    print(f"  means {before.mean():.2f} and {after.mean():.2f}")
    noise = np.random.default_rng(5).normal(size=240)
    smooth = rolling(noise, 12, np.mean)
    print(
        f"rolling mean of noise: {smooth.min():.2f} to {smooth.max():.2f}; SD in theory {1 / np.sqrt(12):.2f}"
    )
    for width in (8, 20):
        print(f"SD from {width} values: relative error {1 / np.sqrt(2 * (width - 1)):.0%}")
    k = np.arange(1, 101)
    print("mean of a walk of 100 steps: SD", round(np.sqrt(np.sum(k**2)) / 100, 1))
    sea_figure()
    correlations_figure()
    ergodic_figure()
    rolling_figure()


if __name__ == "__main__":
    main()
