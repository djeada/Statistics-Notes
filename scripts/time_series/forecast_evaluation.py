"""Numbers and figures for notes/time_series/forecast_evaluation.md.

python scripts/time_series/forecast_evaluation.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from statsmodels.datasets import elnino, nile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

SEA = elnino.load_pandas().data.drop(columns="YEAR").to_numpy(float).ravel()  # monthly, 1950 to 2010
NILE = nile.load_pandas().data["volume"].to_numpy(float)
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
START, FIRST, STEPS = 1950, 360, 12  # forecasts from January 1980 on, for twelve months each
LEVEL = 0.8  # of the prediction intervals
LAGS = 12  # for the variance of the mean difference
BLUE, ORANGE = C.blue, C.orange


# --- forecasts: each gets only the past ---


def climatology(past, steps):
    """The mean of the same calendar month in all years of the past."""
    return np.array([past[k % 12 - 12 :: -12].mean() for k in range(steps)])


def persistence(past, steps):
    """The usual value of the month, plus the present deviation from the usual value."""
    return climatology(past, steps) + past[-1] - past[::-12].mean()


def last_year(past, steps):
    return past[-12:][np.arange(steps) % 12]


def mean(past, steps):
    return np.full(steps, past.mean())


def backtest(y, forecast, first, steps, window=None):
    """Errors, one row per origin and one column per step ahead."""
    errors = []
    for origin in range(first, len(y) - steps + 1):
        start = 0 if window is None else origin - window
        errors.append(y[origin : origin + steps] - forecast(y[start:origin], steps))
    return np.array(errors)


# --- measures ---


def rmse(e, axis=None):
    return np.sqrt(np.mean(np.square(e), axis=axis))


def mape(e, y):
    return 100 * np.mean(np.abs(e / y))


def half_widths(y, forecast, begin=120, stop=FIRST):
    """Half the width of the interval for each step, from the errors of an earlier backtest."""
    z = stats.norm.ppf((1 + LEVEL) / 2)
    return z * rmse(backtest(y[:stop], forecast, begin, STEPS), axis=0)


def interval_score(e, half):
    return np.mean(2 * half + 2 / (1 - LEVEL) * np.maximum(np.abs(e) - half, 0))


def standard_error(d, lags):
    """Standard error of the mean of correlated values, with weights that decrease with the lag."""
    n, u = len(d), d - d.mean()
    total = u @ u + 2 * sum((1 - k / (lags + 1)) * (u[k:] @ u[:-k]) for k in range(1, lags + 1))
    return np.sqrt(total) / n


# --- simulation: two forecasts that are equally good ---


def equal_forecasts(h, n=120, repeats=4000, seed=1):
    """How often tests at the 5% level call two equally good forecasts different.

    The series is an autoregression with correlation 1/2 at lag h, so the mean and the last value
    have the same expected squared error. Returns the share for the test that ignores the correlation
    and for the Diebold-Mariano test with h - 1 lags and the correction for small samples.
    """
    rng = np.random.default_rng(seed)
    phi = 0.5 ** (1 / h)
    x = rng.normal(size=(repeats, n + h + 200))
    for t in range(1, x.shape[1]):
        x[:, t] += phi * x[:, t - 1]
    now, later = x[:, 200 : 200 + n], x[:, 200 + h :]
    d = later**2 - (later - now) ** 2
    u = d - d.mean(axis=1, keepdims=True)
    plain = np.mean(u**2, axis=1)
    full = plain + 2 * sum(np.sum(u[:, k:] * u[:, :-k], axis=1) / n for k in range(1, h))
    limit = stats.t.ppf(0.975, n - 1)
    correction = np.sqrt((n + 1 - 2 * h + h * (h - 1) / n) / n)
    size = np.abs(d.mean(axis=1)) * np.sqrt(n)
    return np.mean(size > limit * np.sqrt(plain)), np.mean(
        size * correction > limit * np.sqrt(np.maximum(full, 0))
    )


# --- figures ---


def draw_year():
    """The year 2010 and its two forecasts."""
    past, truth = SEA[:-12], SEA[-12:]
    x = np.arange(12)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.plot(x, truth, "o-", color=C.ink, lw=2, ms=5)
    ax.plot(x, climatology(past, 12), "o-", color=BLUE, ms=4)
    ax.plot(x, persistence(past, 12), "o-", color=ORANGE, ms=4)
    ax.text(11.2, truth[-1], "measured", color=C.ink, va="center")
    ax.text(11.2, climatology(past, 12)[-1] - 0.05, "climatology", color=BLUE, va="center")
    ax.text(11.2, persistence(past, 12)[-1] + 0.25, "persistence", color="#b34a12", va="center")
    ax.set_xticks(x, MONTHS)
    ax.set(ylabel="sea temperature in 2010 (°C)", xlim=(-0.4, 13.2))
    save(fig, __file__, "year")


def draw_windows(errors):
    """Expanding and sliding windows, and what the length of the window does on the Nile."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.6), width_ratios=(1.35, 1))
    for block, (name, sliding) in enumerate((("expanding", False), ("sliding", True))):
        for i in range(4):
            y = -(block * 5.2 + i)
            begin = i if sliding else 0
            left.barh(y, 6 + i - begin, left=begin, height=0.62, color=BLUE)
            left.barh(y, 3, left=6 + i, height=0.62, color=ORANGE)
        left.text(-0.3, -(block * 5.2 + 1.5), name, ha="right", va="center")
    left.text(0, 0.75, "used for fitting", color=BLUE, fontsize=10)
    left.text(6, 0.75, "forecast", color="#b34a12", fontsize=10)
    left.text(8.6, -9.5, "time", va="center")
    left.annotate("", (12.1, -9.5), (10, -9.5), arrowprops={"arrowstyle": "->", "color": C.ink})
    left.set(xlim=(-2.6, 12.2), ylim=(-9.9, 1.3))
    left.axis("off")
    sizes = [w for w in errors if w]
    right.plot(sizes, [errors[w] for w in sizes], "o-", color=BLUE)
    right.axhline(errors[None], color=C.ink, ls="--", lw=1)
    right.text(30.5, errors[None] - 2.5, "all years so far", ha="right", va="top")
    right.set(
        xlabel="years in the sliding window", ylabel="RMSE, Nile (10⁸ m³)", ylim=(135, 185), xlim=(0, 31)
    )
    save(fig, __file__, "windows")


def draw_horizon(errors):
    x = np.arange(1, 13)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for name, color, shade in (
        ("climatology", BLUE, BLUE),
        ("persistence", ORANGE, "#b34a12"),
        ("last year", C.gray, C.gray),
    ):
        size = np.abs(errors[name]).mean(axis=0)
        ax.plot(x, size, "o-", color=color)
        place = (12.2, size[-1]) if name != "last year" else (1, size[0] + 0.08)
        ax.text(*place, name, color=shade, va="center")
    ax.set(xlabel="months ahead", ylabel="mean absolute error (°C)", ylim=(0, 1.35), xlim=(0.6, 13.9))
    ax.set_xticks(x)
    save(fig, __file__, "horizon")


def draw_coverage(e, half, month):
    """One month ahead: errors with the 80% band, and the share inside by calendar month."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.6), width_ratios=(1.5, 1))
    t = START + (FIRST + np.arange(len(e))) / 12
    out = np.abs(e) > half
    left.axhspan(-half, half, color=C.blue, alpha=0.13, lw=0)
    left.plot(t[~out], e[~out], "o", color=BLUE, ms=2.6)
    left.plot(t[out], e[out], "o", color=C.red, ms=3.6)
    left.set(ylabel="error (°C)", title="One month ahead, 80% interval")
    share = [100 * np.mean(~out[month == k]) for k in range(12)]
    right.axhline(80, color=C.ink, lw=1, ls="--")
    right.vlines(range(12), 80, share, color=C.gray, lw=1.5)
    right.plot(range(12), share, "o", color=BLUE)
    right.set_xticks(range(12), [m[0] for m in MONTHS])
    right.set(ylim=(50, 100), title="Inside the interval (%)")
    right.grid(axis="x", visible=False)
    save(fig, __file__, "coverage")


def draw_difference(d):
    """The loss difference three months ahead, and its mean for all distances with two intervals."""
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 3.6), width_ratios=(1.2, 1))
    three = d[:, 2]
    t = START + (FIRST + 2 + np.arange(len(three))) / 12
    left.fill_between(t, 0, np.maximum(three, 0), color=ORANGE, lw=0)
    left.fill_between(t, 0, np.minimum(three, 0), color=BLUE, lw=0)
    left.text(1999.6, 3.2, "persistence\ncloser", color="#b34a12")
    left.text(1996, -2.4, "climatology closer", color=BLUE)
    left.set(ylabel="difference of the errors (°C)", title="Three months ahead", ylim=(-3, 5))
    x = np.arange(1, 13)
    middle = d.mean(axis=0)
    honest = np.array([standard_error(d[:, h], LAGS) for h in range(12)])
    plain = np.array([standard_error(d[:, h], 0) for h in range(12)])
    right.axhline(0, color=C.ink, lw=1)
    right.vlines(x, middle - 1.96 * honest, middle + 1.96 * honest, color=C.gray, lw=1.6)
    right.vlines(x, middle - 1.96 * plain, middle + 1.96 * plain, color=C.violet, lw=4)
    right.plot(x, middle, "o", color=C.ink, ms=4)
    right.set(xlabel="months ahead", title="Mean difference, 95% intervals", ylim=(-0.72, 0.85))
    right.set_xticks(x)
    right.text(4.4, 0.66, "as if independent", color=C.violet)
    right.text(4.4, 0.5, "with correlation", color=C.gray)
    save(fig, __file__, "difference")


def main():
    use_style()
    past, truth = SEA[:-12], SEA[-12:]
    for k, m in enumerate(MONTHS):
        a, b = climatology(past, 12)[k], persistence(past, 12)[k]
        print(f"{m} {truth[k]:.2f} | {a:.2f} {truth[k] - a:+.2f} | {b:.2f} {truth[k] - b:+.2f}")
    for f in (climatology, persistence):
        e = truth - f(past, 12)
        print(
            f.__name__, "MAE", np.abs(e).mean().round(3), "RMSE", rmse(e).round(3), "mean", e.mean().round(3)
        )

    methods = {"climatology": climatology, "persistence": persistence, "last year": last_year}
    errors = {name: backtest(SEA, f, FIRST, STEPS) for name, f in methods.items()}
    actual = np.array([SEA[o : o + STEPS] for o in range(FIRST, len(SEA) - STEPS + 1)])
    scale = np.mean(np.abs(SEA[12:FIRST] - SEA[: FIRST - 12]))
    print("origins", len(actual), "scale", scale.round(3))
    for name, e in errors.items():
        percent = [mape(e, actual), mape(1.8 * e, 1.8 * actual + 32), mape(e, actual + 273.15)]
        print(
            name,
            "MAE",
            np.abs(e).mean().round(3),
            "RMSE",
            rmse(e).round(3),
            "mean",
            e.mean().round(3),
            end=" ",
        )
        print("MASE", (np.abs(e).mean() / scale).round(3), "MAPE °C, °F, K", np.round(percent, 2))
        print("   by month ahead", np.abs(e).mean(axis=0).round(2))

    windows = {w: rmse(backtest(NILE, mean, 30, 1, w)) for w in (5, 10, 15, 20, 30, None)}
    print("Nile by window", {w: round(float(v), 1) for w, v in windows.items()})

    month = (FIRST + np.arange(len(actual))) % 12
    half = {name: half_widths(SEA, methods[name]) for name in ("climatology", "persistence")}
    for h in (1, 3, 6, 12):
        for name, w in half.items():
            e = errors[name][:, h - 1]
            inside = np.mean(np.abs(e) <= w[h - 1])
            score = interval_score(e, w[h - 1])
            print(f"{h} {name}: width {2 * w[h - 1]:.2f}, inside {100 * inside:.1f}%, score {score:.2f}")
    one = np.abs(errors["persistence"][:, 0]) <= half["persistence"][0]
    print("inside by month", [round(100 * np.mean(one[month == k])) for k in range(12)])

    d = np.abs(errors["climatology"]) - np.abs(errors["persistence"])
    for h in range(1, 13):
        x = d[:, h - 1]
        t = [x.mean() / standard_error(x, lags) for lags in (0, LAGS)]
        print(
            f"{h} mean difference {x.mean():.3f}, t as if independent {t[0]:.2f}, with {LAGS} lags {t[1]:.2f}"
        )
    print(
        "equally good, called different:", {h: np.round(equal_forecasts(h), 3).tolist() for h in (1, 3, 12)}
    )

    draw_year()
    draw_windows(windows)
    draw_horizon(errors)
    draw_coverage(errors["persistence"][:, 0], half["persistence"][0], month)
    draw_difference(d)


if __name__ == "__main__":
    main()
