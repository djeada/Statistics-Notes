"""Numbers and figures for notes/time_series/time_series.md.

python scripts/time_series/time_series.py
"""

import sys
from itertools import combinations
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import co2, macrodata, nile, sunspots

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

DAM = 1899  # the first year of the lower level
HIDDEN = 60  # months that are hidden in the forecasting experiment


def nile_flow():
    """Years and annual flow of the Nile at Aswan in 10^8 cubic metres."""
    data = nile.load_pandas().data
    return data["year"].to_numpy(int), data["volume"].to_numpy(float)


def co2_months():
    """Monthly means of the weekly CO2 samples from Mauna Loa, without the empty months."""
    months = co2.load_pandas().data["co2"].resample("MS").mean()
    known = months.notna().to_numpy()
    return np.arange(len(months))[known], months.to_numpy()[known], months.index[known]


def neighbour_gap(x):
    return np.abs(np.diff(x)).mean()


def pair_gap(x):
    return np.mean([abs(a - b) for a, b in combinations(x, 2)])


def lag_one(x):
    d = x - x.mean()
    return (d[1:] * d[:-1]).sum() / (d * d).sum()


def shuffled_lag_one(x, repetitions=9999, seed=1):
    rng = np.random.default_rng(seed)
    return np.array([lag_one(rng.permutation(x)) for _ in range(repetitions)])


def rmse(error):
    return np.sqrt(np.mean(np.square(error)))


def forecasts(x, start=10):
    """RMSE of next year's forecast with the last value and with the mean of all earlier ones."""
    last = x[start:] - x[start - 1 : -1]
    mean = np.array([x[i] - x[:i].mean() for i in range(start, len(x))])
    return rmse(last), rmse(mean)


def two_nearest(t_known, x_known, t_new):
    """Predict a month by the mean of the two known months that are closest in time."""
    order = np.argsort(np.abs(t_new[:, None] - t_known[None]), axis=1, kind="stable")
    return x_known[order[:, :2]].mean(axis=1)


def season_and_rise(t_known, x_known, t_new):
    """The same month of the last known year plus the average rise per year of the last ten."""
    known, last = dict(zip(t_known, x_known, strict=True)), t_known[-1]
    rise = np.mean([known[last - j] - known[last - j - 120] for j in range(12)]) / 10
    ahead = np.ceil((t_new - last) / 12).astype(int)
    return np.array([known[t - 12 * k] + k * rise for t, k in zip(t_new, ahead, strict=True)])


def random_split(t, x, rng):
    order = rng.permutation(len(t))
    hidden, known = np.sort(order[:HIDDEN]), np.sort(order[HIDDEN:])
    return hidden, two_nearest(t[known], x[known], t[hidden])


def sunspot_maxima():
    """Years that are higher than the two years before and the two years after."""
    data = sunspots.load_pandas().data
    year, x = data["YEAR"].to_numpy(int), data["SUNACTIVITY"].to_numpy()
    return [year[i] for i in range(2, len(x) - 2) if x[i] > max(*x[i - 2 : i], *x[i + 1 : i + 3])]


def shuffle_figure(years, flow):
    fig, axes = plt.subplots(2, 1, figsize=(8.6, 5.6), sharex=True, sharey=True)
    mixed = np.random.default_rng(4).permutation(flow)
    for ax, x, color in ((axes[0], flow, C.blue), (axes[1], mixed, C.gray)):
        ax.plot(years, x, color=color, lw=1.3, marker="o", ms=3.5)
        ax.set(ylabel="flow (10⁸ m³)", ylim=(400, 1450))
    before = flow[years < DAM].mean()
    after = flow[years >= DAM].mean()
    axes[0].hlines(before, 1871, DAM - 0.5, color=C.orange)
    axes[0].hlines(after, DAM - 0.5, 1970, color=C.orange)
    axes[0].text(DAM + 1, 1290, f"mean until 1898: {before:.0f}", color=C.orange, va="center")
    axes[0].text(1920, 540, f"mean from 1899: {after:.0f}", color=C.orange, va="center")
    axes[0].set_title("The Nile at Aswan, year by year")
    axes[1].set_title("The same 100 numbers in random order")
    axes[1].set_xlabel("year")
    fig.tight_layout()
    save(fig, __file__, "shuffle")


def portraits_figure(years, flow):
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.4))
    _, ppm, dates = co2_months()
    spots = sunspots.load_pandas().data
    economy = macrodata.load_pandas().data
    quarter = economy["year"] + (economy["quarter"] - 1) / 4
    panels = [
        (dates.year + (dates.month - 1) / 12, ppm, "CO₂ in the air: trend and season", "ppm"),
        (years, flow, "Nile: a sudden change of level", "10⁸ m³"),
        (spots["YEAR"], spots["SUNACTIVITY"], "Sunspots: a cycle without a fixed length", "sunspot number"),
        (quarter, economy["unemp"], "US unemployment: slow wandering", "percent"),
    ]
    for ax, (x, y, title, unit) in zip(axes.flat, panels, strict=True):
        ax.plot(x, y, color=C.blue, lw=1.3)
        ax.set_title(title)
        ax.set_ylabel(unit)
    fig.tight_layout()
    save(fig, __file__, "portraits")


def split_figure():
    t, x, dates = co2_months()
    when = dates.year + (dates.month - 1) / 12
    hidden, guess = random_split(t, x, np.random.default_rng(8))
    n = len(t) - HIDDEN
    future = two_nearest(t[:n], x[:n], t[n:])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    axes[0].plot(when, x, color="#b5b5b5", lw=1.5, zorder=1)
    axes[0].plot(when[hidden], guess, "o", color=C.orange, ms=5)
    axes[0].set_title("60 random months hidden")
    axes[0].text(1984.5, 370.5, "guesses from the two\nnearest months", color=C.orange, va="center")
    axes[1].plot(when[:n], x[:n], color="#b5b5b5", lw=1.5)
    axes[1].plot(when[n:], x[n:], color=C.blue, lw=1.5)
    axes[1].plot(when[n:], future, color=C.orange)
    axes[1].set_title("The last 60 months hidden")
    axes[1].text(1993.2, 371, "what happened", color=C.blue, va="center")
    axes[1].text(1997, 359.4, "same method", color=C.orange, va="center")
    for ax in axes:
        ax.set(xlim=(1984, 2002.2), ylim=(341, 374.5), xlabel="year")
        ax.set_xticks([1985, 1990, 1995, 2000])
    axes[0].set_ylabel("CO₂ (ppm)")
    fig.tight_layout()
    save(fig, __file__, "split")


def main():
    use_style()
    years, flow = nile_flow()
    six = flow[(years >= 1896) & (years <= 1901)]
    print("six years:", six, "neighbours", round(neighbour_gap(six), 1), "all pairs", round(pair_gap(six), 1))
    print("100 years: neighbours", round(neighbour_gap(flow), 1), "all pairs", round(pair_gap(flow), 1))
    print(f"mean {flow.mean():.1f}, s {flow.std(ddof=1):.1f}")
    early, late = flow[years < DAM], flow[years >= DAM]
    print(
        f"until 1898: n {len(early)}, mean {early.mean():.1f}; later: n {len(late)}, mean {late.mean():.1f}"
    )
    print(f"lag 1: {lag_one(flow):.3f}; within the levels {lag_one(early):.3f}, {lag_one(late):.3f}")
    chance = shuffled_lag_one(flow)
    print("shuffled:", np.quantile(chance, [0.025, 0.975]).round(2), "largest", chance.max().round(2))
    print("forecast RMSE, last value and mean so far:", np.round(forecasts(flow), 1))
    gaps = np.diff(sunspot_maxima())
    print(
        "sunspot maxima:", len(gaps) + 1, "years apart", gaps.min(), "to", gaps.max(), round(gaps.mean(), 1)
    )
    t, x, dates = co2_months()
    n = len(t) - HIDDEN
    rng = np.random.default_rng(8)
    errors = []
    for _ in range(200):
        hidden, guess = random_split(t, x, rng)
        errors.append(rmse(guess - x[hidden]))
    print(f"CO2: {len(t)} months, hidden from {dates[n]:%Y-%m}")
    print(f"random months hidden: RMSE {np.mean(errors):.2f} (SD between splits {np.std(errors):.2f})")
    print(f"last months hidden: {rmse(two_nearest(t[:n], x[:n], t[n:]) - x[n:]):.2f}")
    print(f"season and rise: {rmse(season_and_rise(t[:n], x[:n], t[n:]) - x[n:]):.2f}")
    shuffle_figure(years, flow)
    portraits_figure(years, flow)
    split_figure()


if __name__ == "__main__":
    main()
