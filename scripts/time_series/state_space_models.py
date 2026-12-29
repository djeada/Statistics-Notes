"""Numbers and figures for notes/time_series/state_space_models.md.

python scripts/time_series/state_space_models.py

Data: yearly flow of the Nile at Aswan, 1871-1970, from statsmodels.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import statsmodels.api as sm
from scipy import optimize, stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Variances used for the calculations by hand: maximum likelihood estimates, rounded.
Q, R = 1470.0, 15100.0  # of the yearly change of the level, and of a single year around the level


def nile():
    data = sm.datasets.nile.load_pandas().data
    return data["year"].to_numpy(int), data["volume"].to_numpy(float)


def combine(a, p, y, r):
    """Best weighted mean of an estimate a with variance p and a measurement y with variance r."""
    gain = p / (p + r)
    return a + gain * (y - a), (1 - gain) * p, gain


def kalman(y, q=Q, r=R):
    """Local level filter, started with the first observation. NaN means: no measurement.

    Returns arrays: predicted level, its variance, gain, filtered level, its variance."""
    predicted, before, gains, level, after = (np.full(len(y), np.nan) for _ in range(5))
    level[0], after[0] = y[0], r
    for t in range(1, len(y)):
        predicted[t], before[t] = level[t - 1], after[t - 1] + q
        if np.isnan(y[t]):
            level[t], after[t], gains[t] = predicted[t], before[t], 0.0
        else:
            level[t], after[t], gains[t] = combine(predicted[t], before[t], y[t], r)
    return predicted, before, gains, level, after


def smooth(level, after, q=Q):
    """Improve every filtered level with the later observations, going backwards."""
    s, v = level.copy(), after.copy()
    for t in range(len(level) - 2, -1, -1):
        s[t], rest, share = combine(level[t], after[t], s[t + 1], q)
        v[t] = rest + share**2 * v[t + 1]
    return s, v


def steady(q=Q, r=R):
    """Predicted variance, gain and filtered variance after many years."""
    p = (q + np.sqrt(q**2 + 4 * q * r)) / 2
    return p, p / (p + r), p * r / (p + r)


def log_likelihood(y, q, r):
    """Sum of the log densities of the one-step errors, from the second observation on."""
    predicted, before, *_ = kalman(y, q, r)
    f = before[1:] + r
    return -0.5 * np.sum(np.log(2 * np.pi * f) + (y[1:] - predicted[1:]) ** 2 / f)


def estimate(y):
    """Maximum likelihood estimates of the two variances."""
    fit = optimize.minimize(
        lambda v: -log_likelihood(y, *np.exp(v)), np.log([1000.0, 10_000.0]), method="Nelder-Mead"
    )
    return np.exp(fit.x)


def figure_combine(first, second):
    x = np.linspace(700, 1580, 600)
    fig, ax = plt.subplots(figsize=(8, 4.1))
    level, variance, _ = combine(first, R + Q, second, R)
    for center, var, color, label, place in (
        (first, R + Q, C.orange, "prediction\n1120 ± 129", (900, 0.0014)),
        (second, R, C.blue, "measurement\n1160 ± 123", (1360, 0.0014)),
        (level, variance, C.violet, "both together\n1141 ± 89", (1260, 0.0040)),
    ):
        curve = stats.norm.pdf(x, center, np.sqrt(var))
        ax.plot(x, curve, color=color)
        ax.text(*place, label, color=color, ha="right" if center == first else "left")
        ax.plot([center, center], [0, curve.max()], color=color, lw=1, ls=":")
    ax.set(xlabel="level of the Nile in 1872", yticks=[], ylim=(0, 0.0049), xlim=(700, 1580))
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    save(fig, __file__, "combine")


def figure_filter(year, y):
    _, _, gains, level, after = kalman(y)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2), width_ratios=(2.2, 1))
    ax = axes[0]
    band = 1.96 * np.sqrt(after)
    ax.fill_between(year, level - band, level + band, color=C.orange, alpha=0.2, lw=0)
    ax.plot(year, y, "o", color=C.blue, ms=3.5, alpha=0.8)
    ax.plot(year, level, color=C.orange)
    ax.text(1918, 1240, "single years", color=C.blue)
    ax.text(1935, 550, "estimated level", color=C.orange)
    ax.set(title="The level, year by year", ylabel=r"flow in $10^8$ cubic metres", ylim=(430, 1420))
    ax = axes[1]
    ax.plot(year[1:16], gains[1:16], "o-", color=C.violet, ms=5)
    ax.axhline(steady()[1], color=C.gray, lw=1.2, ls="--")
    ax.text(1886, 0.285, "0.267", color=C.gray, ha="right")
    ax.set(title="Weight of the new year", ylim=(0, 0.58), xticks=(1872, 1876, 1880, 1884))
    fig.tight_layout()
    save(fig, __file__, "filter")


def figure_missing(year, y):
    gap = y.copy()
    hidden = ((year > 1890) & (year <= 1910)) | ((year > 1930) & (year <= 1950))
    gap[hidden] = np.nan
    ahead = np.append(gap, np.full(15, np.nan))
    years = np.arange(1871, 1871 + len(ahead))
    *_, level, after = kalman(ahead)
    s, _ = smooth(level, after)
    fig, ax = plt.subplots(figsize=(8.6, 4.3))
    band = 1.96 * np.sqrt(after)
    ax.fill_between(years, level - band, level + band, color=C.orange, alpha=0.2, lw=0)
    ax.plot(year[~hidden], y[~hidden], "o", color=C.blue, ms=3.5)
    ax.plot(year[hidden], y[hidden], "o", color=C.blue, ms=3.5, mfc="white", mew=0.7, alpha=0.5)
    ax.plot(years, level, color=C.orange)
    ax.plot(years[:100], s[:100], color=C.violet, lw=1.6, ls="--")
    ax.text(1894, 1270, "filter", color=C.orange)
    ax.text(1892, 665, "smoother", color=C.violet, ha="center", va="top")
    ax.text(1977.5, 1130, "forecast", color=C.gray, ha="center")
    ax.set(ylabel=r"flow in $10^8$ cubic metres", ylim=(400, 1560), xlim=(1869, 1987))
    save(fig, __file__, "missing")


def figure_smooth(year, y):
    *_, level, after = kalman(y)
    s, _ = smooth(level, after)
    use = (year >= 1885) & (year <= 1915)
    fig, ax = plt.subplots(figsize=(8, 4.1))
    ax.plot(year[use], y[use], "o", color=C.blue, ms=4.5)
    ax.plot(year[use], level[use], color=C.orange)
    ax.plot(year[use], s[use], color=C.violet)
    for side in (year < 1899, year >= 1899):
        part = use & side
        ax.plot(year[part], np.full(part.sum(), y[side].mean()), color=C.gray, lw=1.4, ls="--")
    ax.text(1902.7, 1010, "filter", color=C.orange)
    ax.text(1897.8, 925, "smoother", color=C.violet, ha="right")
    ax.text(1899.4, 1100, "step in 1899", color=C.gray, va="center")
    ax.set(ylabel=r"flow in $10^8$ cubic metres", ylim=(430, 1300))
    save(fig, __file__, "smooth")


def main():
    use_style()
    year, y = nile()
    predicted, before, gains, level, after = kalman(y)
    print("estimated variances", estimate(y).round(0), "SD", np.sqrt([Q, R]).round(1))
    print("year  flow  predicted  variance  gain  level  variance  SD  standardized error")
    z = (y - predicted) / np.sqrt(before + R)
    for t in [*range(9), 27, 28, 29, 42, 98, 99]:
        print(
            f"{year[t]} {y[t]:6.0f} {predicted[t]:8.1f} {before[t]:8.0f} {gains[t]:.4f} "
            f"{level[t]:8.1f} {after[t]:7.0f} {np.sqrt(after[t]):6.1f} {z[t]:6.2f}"
        )
    print("beyond 2:", year[np.abs(z) > 2], z[np.abs(z) > 2].round(2))
    print("steady state", np.round(steady(), 4))
    for q in (147, 14700):
        print(f"  Q = {q}: gain {steady(q)[1]:.3f}")
    print("ARIMA(0,1,1):", sm.tsa.ARIMA(y, order=(0, 1, 1)).fit().params.round(3))
    s, v = smooth(level, after)
    print(f"smoothed 1969: {s[98]:.1f}, variance {v[98]:.0f}, SD {np.sqrt(v[98]):.1f}")
    print(f"smoothed 1920: SD {np.sqrt(v[49]):.1f}, filtered {np.sqrt(after[49]):.1f}")
    print(f"1898: filtered {level[27]:.0f}, smoothed {s[27]:.0f}")
    for h in (1, 10):
        sd = np.sqrt(after[-1] + h * Q + R)
        print(f"forecast {1970 + h}: {level[-1]:.0f}, SD {sd:.1f}, {level[-1] - 1.96 * sd:.0f} to", end=" ")
        print(f"{level[-1] + 1.96 * sd:.0f}")
    gap = y.copy()
    gap[(year > 1890) & (year <= 1910)] = np.nan
    _, b, g, _, a = kalman(gap)
    print(
        f"after 20 missing years: SD of the level {np.sqrt(a[39]):.0f}, next gain {g[40]:.3f}, from {b[40]:.0f}"
    )
    step = (year >= 1899).astype(float)
    fit = sm.tsa.UnobservedComponents(y, "llevel", exog=step).fit(disp=False)
    print("with a step in 1899:", fit.params.round(1), "log-likelihood", round(fit.llf, 1), end="; ")
    print("without:", round(sm.tsa.UnobservedComponents(y, "llevel").fit(disp=False).llf, 1))
    figure_combine(y[0], y[1])
    figure_filter(year, y)
    figure_missing(year, y)
    figure_smooth(year, y)


if __name__ == "__main__":
    main()
