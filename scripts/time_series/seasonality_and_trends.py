"""Numbers and figures for notes/time_series/seasonality_and_trends.md.

python scripts/time_series/seasonality_and_trends.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import co2
from statsmodels.tsa.seasonal import STL, seasonal_decompose
from statsmodels.tsa.stattools import acf

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Sales of a made-up ice cream parlour in thousand euro, three years of four quarters.
SALES = np.array([22, 38, 52, 24, 27, 47, 66, 30, 35, 58, 79, 37], dtype=float)
PERIOD = 4
SPLIT = 1986  # the polynomials see only the years before
SPENCER = np.array([-3, -6, -5, 3, 21, 46, 67, 74, 67, 46, 21, 3, -5, -6, -3]) / 320


def centred_trend(y, period=PERIOD):
    """Mean over one full period; for an even period the two outer values get half the weight."""
    weights = np.ones(period + 1) / period
    weights[[0, -1]] /= 2
    half = period // 2
    trend = np.full(len(y), np.nan)
    trend[half:-half] = np.convolve(y, weights, "valid")
    return trend


def seasonal_effects(rest, period, neutral):
    """Mean per position in the cycle, shifted (neutral 0) or rescaled (neutral 1) to the neutral mean."""
    means = np.array([np.nanmean(rest[k::period]) for k in range(period)])
    return means - means.mean() if neutral == 0 else means / means.mean()


def decompose(y, period=PERIOD, multiplicative=False):
    """Trend, one seasonal effect per position, and the remainder in the units of the data."""
    trend = centred_trend(y, period)
    rest = y / trend if multiplicative else y - trend
    effects = seasonal_effects(rest, period, int(multiplicative))
    repeated = np.resize(effects, len(y))
    fit = trend * repeated if multiplicative else trend + repeated
    return trend, effects, y - fit


def rmse(x):
    return np.sqrt(np.nanmean(np.square(x)))


def air():
    """Monthly carbon dioxide over Hawaii in ppm; the five empty months are interpolated."""
    return co2.load_pandas().data["co2"].resample("MS").mean().interpolate()


def swings(seasonal):
    """Highest minus lowest seasonal effect of each year."""
    return seasonal.groupby(seasonal.index.year).agg(lambda v: v.max() - v.min())


def polynomials(degrees):
    """Fit to the seasonally adjusted values before SPLIT, continued to the end: fitted curves and errors."""
    x = air()
    adjusted = (x - seasonal_decompose(x, period=12).seasonal).to_numpy()
    known = x.index.year < SPLIT
    t = np.arange(len(x), dtype=float)
    z = (t - t[known].mean()) / t[known].std()
    curves = {d: np.polyval(np.polyfit(z[known], adjusted[known], d), z) for d in degrees}
    errors = {d: (rmse((c - adjusted)[known]), rmse((c - adjusted)[~known])) for d, c in curves.items()}
    return years(x.index), adjusted, curves, errors


def years(index):
    return index.year + (index.month - 1) / 12


def sales_figure():
    trend, factors, _ = decompose(SALES, multiplicative=True)
    t = np.arange(12)
    fig, ax = plt.subplots(figsize=(8.8, 4.5))
    ax.bar(t, SALES, 0.6, color="#a9cdf5")
    ax.plot(t, trend, color=C.orange, marker="o", ms=5)
    ax.plot(t, SALES / np.resize(factors, 12), color=C.aqua, marker="s", ms=5, lw=1.4)
    ax.text(10, 80.3, "sales", color=C.blue, ha="center")
    ax.annotate(
        "trend", (3, 36.4), (3.0, 45), color=C.orange, ha="center",
        arrowprops={"arrowstyle": "-", "color": C.orange},
    )  # fmt: skip
    ax.text(11.45, 56.3, "without\nseason", color="#00805f", va="center")
    ax.set_xticks(
        t, [f"Q{q + 1}\nyear {y + 1}" if q == 0 else f"Q{q + 1}" for y in range(3) for q in range(4)]
    )
    ax.set(ylabel="thousand euro", ylim=(0, 85), xlim=(-0.6, 12.7))
    ax.grid(axis="x", visible=False)
    ax.set_title("Three years of an ice cream parlour")
    save(fig, __file__, "sales")


def remainders_figure():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7), sharey=True)
    t = np.arange(12)
    for ax, mult, title in ((axes[0], False, "season added"), (axes[1], True, "season multiplied")):
        rest = decompose(SALES, multiplicative=mult)[2]
        ax.bar(t[2:10], rest[2:10], 0.6, color=C.red if not mult else C.aqua)
        ax.axhline(0, color=C.gray, lw=0.8)
        ax.set_xticks(t[2:10], ["Q3", "Q4", "Q1\nyear 2", "Q2", "Q3", "Q4", "Q1\nyear 3", "Q2"])
        ax.set_title(f"{title}: typical size {rmse(rest):.2f}")
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("remainder (thousand euro)")
    fig.tight_layout()
    save(fig, __file__, "remainders")


def stl_figure():
    x = air()
    parts = STL(x, period=12, robust=True).fit()
    fig, axes = plt.subplots(4, 1, figsize=(9.4, 7.6), sharex=True, height_ratios=[1.5, 1.5, 1.2, 1])
    for ax, y, title, color in (
        (axes[0], x, "carbon dioxide (ppm)", C.blue),
        (axes[1], parts.trend, "trend", C.orange),
        (axes[2], parts.seasonal, "season", C.orange),
        (axes[3], parts.resid, "remainder", C.gray),
    ):
        ax.plot(years(x.index), y, color=color, lw=1.2)
        ax.set_title(title)
    axes[2].set_ylim(-4.2, 4.2)
    axes[3].set_ylim(-1.6, 1.6)
    fig.tight_layout()
    save(fig, __file__, "stl")


def polynomials_figure():
    when, adjusted, curves, _ = polynomials((1, 2, 8))
    fig, ax = plt.subplots(figsize=(8.6, 4.5))
    ax.plot(when, adjusted, color=C.blue, lw=2.6)
    for d, color in ((1, C.aqua), (2, C.violet), (8, C.red)):
        ax.plot(when, curves[d], color=color, lw=1.5)
    ax.axvline(SPLIT, color=C.gray, lw=1, ls="--")
    ax.text(SPLIT - 0.4, 312, "fitted to these years", color=C.gray, ha="right")
    ax.text(2002.3, 370.5, "data", color=C.blue, va="center")
    ax.text(2002.3, 361.5, "degree 1", color=C.aqua, va="center")
    ax.text(2002.3, 379, "degree 2", color=C.violet, va="center")
    ax.text(1990.9, 385, "degree 8", color=C.red, va="center")
    ax.set(ylim=(308, 390), xlim=(1957, 2008), xlabel="year", ylabel="ppm, season removed")
    ax.set_title("Similar in the known years, very different afterwards")
    save(fig, __file__, "polynomials")


def differences_figure():
    x = air()
    fig, axes = plt.subplots(2, 2, figsize=(11, 5.4), sharex=True)
    for ax, y, title in zip(
        axes.flat,
        (x, x.diff(), x.diff(12), x.diff(12).diff()),
        ("the series", "minus the month before", "minus the same month of last year", "both"),
        strict=True,
    ):
        ax.plot(years(x.index), y, color=C.blue, lw=1)
        ax.set_title(title)
    for ax in axes.flat[1:]:
        ax.set_ylim(-3.9, 3.9)
        ax.axhline(0, color=C.gray, lw=0.8)
    axes[0, 0].set_ylabel("ppm")
    axes[1, 0].set_ylabel("ppm")
    fig.tight_layout()
    save(fig, __file__, "differences")


def main():
    use_style()
    trend = centred_trend(SALES)
    print("trend:", trend[2:10])
    print("minus trend:", (SALES - trend)[2:10], "ratio:", (SALES / trend)[2:10].round(3))
    for multiplicative in (False, True):
        _, effects, rest = decompose(SALES, multiplicative=multiplicative)
        print(
            "multiplied" if multiplicative else "added",
            effects.round(3),
            "remainder",
            rest[2:10].round(2),
            end=" ",
        )
        print("typical", round(rmse(rest), 2))
    factors = decompose(SALES, multiplicative=True)[1]
    print("without season:", (SALES / np.resize(factors, 12)).round(1))
    print("window of 3:", np.convolve(SALES, np.ones(3) / 3, "valid").round(1))
    print("minus last year:", SALES[4:] - SALES[:-4], "ratio", (SALES[4:] / SALES[:-4]).round(2))
    print("both differences:", np.diff(SALES[4:] - SALES[:-4]))
    x = air()
    parts = STL(x, period=12, robust=True).fit()
    swing = swings(parts.seasonal)
    print(
        f"season: {swing.loc[1959:1963].mean():.1f} ppm in 1959-63, {swing.loc[1997:2001].mean():.1f} in 1997-2001"
    )
    mean = x.groupby(x.index.year).mean()
    print(
        f"rise per year: 1959-69 {(mean[1969] - mean[1959]) / 10:.2f}, 1991-2001 {(mean[2001] - mean[1991]) / 10:.2f}"
    )
    print(f"remainder: SD {parts.resid.std():.2f}, autocorrelation {acf(parts.resid, nlags=1)[1]:.2f}")
    spoilt = x.copy()
    spoilt.loc["1980-06-01"] += 10
    classic, classic_spoilt = seasonal_decompose(x, period=12), seasonal_decompose(spoilt, period=12)
    print(
        f"typo of 10 ppm, classical: June {(classic_spoilt.seasonal - classic.seasonal).iloc[3]:.2f},",
        end=" ",
    )
    print(f"trend {(classic_spoilt.trend - classic.trend).abs().max():.2f}")
    again = STL(spoilt, period=12, robust=True).fit()
    print(f"  robust STL: season {(again.seasonal - parts.seasonal).abs().max():.2f},", end=" ")
    print(
        f"trend {(again.trend - parts.trend).abs().max():.2f}, remainder {again.resid.loc['1980-06-01']:.1f}"
    )
    for degree, (inside, outside) in polynomials((1, 2, 3, 8))[3].items():
        print(f"degree {degree}: error {inside:.2f} before {SPLIT}, {outside:.1f} after")
    for name, d in (("month", x.diff()), ("year", x.diff(12)), ("both", x.diff(12).diff())):
        r = acf(d.dropna(), nlags=13)[[1, 11, 12, 13]].round(2)
        print(
            f"difference {name}: mean {d.mean():.2f}, SD {d.std():.2f}, autocorrelation at 1, 11, 12, 13 {r}"
        )
    print("Spencer: sum of squared weights", round(np.sum(SPENCER**2), 3))
    sales_figure()
    remainders_figure()
    stl_figure()
    polynomials_figure()
    differences_figure()


if __name__ == "__main__":
    main()
