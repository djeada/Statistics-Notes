"""Numbers and figures for notes/time_series/random_walk.md.

python scripts/time_series/random_walk.py
"""

import sys
from math import comb, log, pi, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import co2, macrodata

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

TOSSES = 100
FIRST_TEN = [1, 1, -1, 1, -1, -1, 1, 1, 1, -1]  # +1 = heads, one euro for Anna


def last_tie(tosses=TOSSES):
    """P(the last tie of a game happens after 0, 2, 4, ... tosses), exactly."""
    n = tosses // 2
    return np.array([comb(2 * k, k) * comb(2 * (n - k), n - k) / 4**n for k in range(n + 1)])


def games(number, tosses, rng):
    """Scores of several games, starting with 0."""
    steps = rng.choice([1, -1], size=(number, tosses))
    return np.column_stack([np.zeros(number), np.cumsum(steps, axis=1)])


def growth():
    """Quarterly growth of the real gross domestic product of the USA in percent (log differences)."""
    return 100 * np.diff(np.log(macrodata.load_pandas().data["realgdp"].to_numpy()))


def years_until_drift_shows(drift, sd, per_year):
    """Time until the drift is as large as two standard deviations of the walk."""
    return (2 * sd / drift) ** 2 / per_year


def correlation(a, b):
    """Row by row."""
    a = a - a.mean(axis=1, keepdims=True)
    b = b - b.mean(axis=1, keepdims=True)
    return (a * b).sum(axis=1) / np.sqrt((a * a).sum(axis=1) * (b * b).sum(axis=1))


def t_values(r, n):
    """t statistic of the slope of a simple regression, from the correlation."""
    return r * np.sqrt((n - 2) / (1 - r * r))


def durbin_watson(x, y):
    """Row by row for the regression of y on x."""
    x = x - x.mean(axis=1, keepdims=True)
    y = y - y.mean(axis=1, keepdims=True)
    e = y - x * ((x * y).sum(axis=1) / (x * x).sum(axis=1))[:, None]
    return (np.diff(e, axis=1) ** 2).sum(axis=1) / (e * e).sum(axis=1)


def pairs(n, repetitions=10_000, seed=2):
    """Correlations of independent walks, of their steps, and the Durbin-Watson statistic."""
    rng = np.random.default_rng(seed)
    dx, dy = rng.normal(size=(2, repetitions, n))
    x, y = np.cumsum(dx, axis=1), np.cumsum(dy, axis=1)
    return correlation(x, y), correlation(dx, dy), durbin_watson(x, y)


def example_pair(n=100):
    """A pair with a high correlation, chosen from the first pairs of a seed."""
    rng = np.random.default_rng(16)
    dx, dy = rng.normal(size=(2, 200, n))
    r = correlation(np.cumsum(dx, axis=1), np.cumsum(dy, axis=1))
    i = int(np.argmax(r > 0.85))
    return np.cumsum(dx[i]), np.cumsum(dy[i])


def gdp_and_co2():
    """Yearly means 1959 to 2001 of the American product and of the carbon dioxide over Hawaii."""
    data = macrodata.load_pandas().data
    product = data.groupby("year")["realgdp"].mean().loc[1959:2001].to_numpy()
    months = co2.load_pandas().data["co2"].resample("MS").mean().interpolate()
    air = months.groupby(months.index.year).mean().loc[1959:2001].to_numpy()
    return product, air


def games_figure():
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.4), width_ratios=[1.35, 1])
    for path, color in zip(games(5, TOSSES, np.random.default_rng(22)), _colors(), strict=True):
        left.plot(path, color=color, lw=1.6)
    left.axhline(0, color=C.gray, lw=1)
    left.set(xlabel="toss", ylabel="score (euro for Anna)")
    left.set_title("Five games with a fair coin")
    p = last_tie()
    right.bar(np.arange(0, TOSSES + 1, 2), 100 * p, 1.5, color=[C.orange] * 26 + [C.light] * 25)
    right.text(8, 6.1, "no tie in the\nsecond half: 51%", color=C.orange, va="center")
    right.set(xlabel="toss of the last tie", ylabel="probability (%)")
    right.set_title("When is the score zero for the last time?")
    fig.tight_layout()
    save(fig, __file__, "games")


def _colors():
    return [C.blue, C.orange, C.aqua, C.violet, C.red]


def forecast_figure():
    data = macrodata.load_pandas().data
    level = 100 * np.log(data["realgdp"].to_numpy() / data["realgdp"].iloc[0])
    when = data["year"].to_numpy() + (data["quarter"].to_numpy() - 1) / 4
    n = int(np.argmax(when == 1990)) + 1
    steps = np.diff(level[:n])
    h = np.arange(0, len(level) - n + 1)
    middle = level[n - 1] + steps.mean() * h
    half = 1.96 * steps.std(ddof=1) * np.sqrt(h)
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    ax.fill_between(when[n - 1 :], middle - half, middle + half, color="#fde3d6", lw=0)
    ax.plot(when, level, color=C.blue)
    ax.plot(when[n - 1 :], middle, color=C.orange)
    ax.text(1998, 172, "forecast of early 1990:\ndrift ± 1.96 σ√h", color=C.orange, ha="right", va="center")
    ax.text(2000.5, 128, "what happened", color=C.blue, va="center")
    ax.set(ylabel="100 · log(GDP / GDP of early 1959)", xlabel="year")
    ax.set_title("Real gross domestic product of the USA as a random walk with drift")
    save(fig, __file__, "forecast")


def pair_figure():
    x, y = example_pair()
    fig, axes = plt.subplots(1, 3, figsize=(12, 3.9), width_ratios=[1.35, 1, 1])
    axes[0].plot(x, color=C.blue)
    axes[0].plot(y, color=C.orange)
    axes[0].set(title="Two independent walks", xlabel="step")
    for ax, a, b, title in (
        (axes[1], x, y, "their levels"),
        (axes[2], np.diff(x), np.diff(y), "their steps"),
    ):
        ax.plot(a, b, "o", color=C.gray, ms=3.5)
        ax.set(xlabel="first walk", ylabel="second walk")
        ax.set_title(f"{title}: r = {np.corrcoef(a, b)[0, 1]:.2f}".replace("-", "−"))
    fig.tight_layout()
    save(fig, __file__, "pair")


def nonsense_figure():
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4), sharey=True)
    bins = np.linspace(-1, 1, 41)
    for ax, n in zip(axes, (25, 400), strict=True):
        walks, steps, _ = pairs(n)
        ax.hist(steps, bins, density=True, color=C.light)
        ax.hist(walks, bins, density=True, histtype="step", color=C.red, lw=2)
        ax.set(title=f"{n} observations", xlabel="correlation", ylim=(0, 8.6))
        ax.text(-0.97, 1.2, "two walks", color=C.red)
        ax.text(0.97, 2.4 if n == 400 else 1.4, "two series\nof noise", color=C.gray, ha="right")
    axes[0].set_ylabel("density")
    fig.tight_layout()
    save(fig, __file__, "nonsense")


def main():
    use_style()
    print("first ten:", np.cumsum(FIRST_TEN))
    p = last_tie()
    print(f"no tie after toss 50: {p[:26].sum():.3f}, after toss 20: {p[:11].sum():.3f}, never: {p[0]:.3f}")
    print(f"score 0 after 100 tosses: {comb(100, 50) / 2**100:.3f}; mean distance {sqrt(200 / pi):.2f}")
    g = growth()
    print(
        f"growth: {len(g)} steps, mean {g.mean():.3f}, s {g.std(ddof=1):.3f}, SE {g.std(ddof=1) / sqrt(len(g)):.3f}"
    )
    gdp = macrodata.load_pandas().data["realgdp"]
    print(
        f"from the ends: {100 * log(gdp.iloc[-1] / gdp.iloc[0]) / len(g):.3f} ({gdp.iloc[0]:.0f}, {gdp.iloc[-1]:.0f})"
    )
    print(f"8 quarters: {8 * g.mean():.1f} plus or minus {1.96 * g.std(ddof=1) * sqrt(8):.1f}")
    print(f"drift shows after {years_until_drift_shows(g.mean(), g.std(ddof=1), 1):.1f} quarters")
    print(f"share: {years_until_drift_shows(0.03, 1, 250):.1f} years")
    d = g - g.mean()
    print("autocorrelation of the growth:", round((d[1:] * d[:-1]).sum() / (d * d).sum(), 2))
    for n in (25, 100, 400):
        walks, steps, dw = pairs(n)
        critical = {25: 2.069, 100: 1.984, 400: 1.966}[n]
        print(
            f"n {n}: SD of r {walks.std():.2f}, |r| > 0.5 in {np.mean(abs(walks) > 0.5):.1%},"
            f" > 0.8 in {np.mean(abs(walks) > 0.8):.1%},"
            f" slope significant {np.mean(abs(t_values(walks, n)) > critical):.1%},"
            f" steps {np.mean(abs(t_values(steps, n)) > critical):.1%},"
            f" SD of r of the steps {steps.std():.2f}, median Durbin-Watson {np.median(dw):.2f}"
        )
    x, y = example_pair()
    r = np.corrcoef(x, y)[0, 1]
    print(
        f"example: r {r:.2f}, t {t_values(r, 100):.1f}, steps {np.corrcoef(np.diff(x), np.diff(y))[0, 1]:.2f}"
    )
    a, b = gdp_and_co2()
    print(f"GDP and CO2: {len(a)} years, levels {np.corrcoef(a, b)[0, 1]:.3f},", end=" ")
    print(f"changes {np.corrcoef(np.diff(a), np.diff(b))[0, 1]:.2f}")
    print(f"growth rates {np.corrcoef(np.diff(np.log(a)), np.diff(b))[0, 1]:.2f}")
    games_figure()
    forecast_figure()
    pair_figure()
    nonsense_figure()


if __name__ == "__main__":
    main()
