"""Numbers and figures for notes/time_series/time_series_modeling.md.

python scripts/time_series/time_series_modeling.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import sunspots
from statsmodels.stats.diagnostic import acorr_ljungbox
from statsmodels.tsa.stattools import acf, pacf

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

FIRST, SPLIT = 1700, 1950  # first year of the record, first year that is set aside
START = 20  # the years 1700-1719 serve only as predecessors, for every candidate
TWO, THREE, NINE = (1, 2), (1, 2, 9), tuple(range(1, 10))

SUNSPOTS = sunspots.load_pandas().data["SUNACTIVITY"].to_numpy(float)
YEARS = FIRST + np.arange(len(SUNSPOTS))
ROOTS = np.sqrt(SUNSPOTS)
KNOWN = SPLIT - FIRST  # number of years before the split


def fit(x, lags, start=START, stop=KNOWN):
    """Least squares of x_t on a constant and the given lags; returns coefficients and residuals."""
    t = np.arange(start, stop)
    design = np.column_stack([np.ones(len(t)), *(x[t - lag] for lag in lags)])
    b = np.linalg.lstsq(design, x[t], rcond=None)[0]
    return b, x[t] - design @ b


def criteria(residuals, coefficients):
    """AIC and BIC under normal errors; the variance counts as one more parameter."""
    n, k = len(residuals), coefficients + 1
    minus_two_log_l = n * (np.log(2 * np.pi) + 1 + np.log(np.mean(residuals**2)))
    return minus_two_log_l + 2 * k, minus_two_log_l + k * np.log(n)


def path(b, lags, history, steps):
    """Forecasts 1..steps ahead: unknown values are replaced by their own forecasts."""
    z = list(history)
    for _ in range(steps):
        z.append(b[0] + sum(c * z[-lag] for c, lag in zip(b[1:], lags, strict=True)))
    return np.array(z[len(history) :])


def rmse(error):
    return float(np.sqrt(np.mean(np.square(error))))


def test_errors(lags, steps, b=None):
    """Errors in sunspots at the given horizon for all origins from 1949 on, coefficients frozen."""
    if b is None:
        b = fit(ROOTS, lags)[0]
    origins = range(KNOWN - 1, len(ROOTS) - steps)
    guess = [max(path(b, lags, ROOTS[: o + 1], steps)[-1], 0) ** 2 for o in origins]
    return np.array([SUNSPOTS[o + steps] - g for o, g in zip(origins, guess, strict=True)])


def rival_errors(rule, steps):
    """The same for 'last' value, value 'eleven' years earlier and 'mean' of the past."""
    out = []
    for o in range(KNOWN - 1, len(SUNSPOTS) - steps):
        past = SUNSPOTS[: o + 1]
        guess = {"last": past[-1], "eleven": SUNSPOTS[o + steps - 11], "mean": past.mean()}[rule]
        out.append(SUNSPOTS[o + steps] - guess)
    return np.array(out)


def one_step(lags):
    """One-step forecasts of the roots for the years that were set aside, and the residual s."""
    b, e = fit(ROOTS, lags)
    s = np.sqrt(np.sum(e**2) / (len(e) - len(b)))
    guess = np.array([path(b, lags, ROOTS[:i], 1)[0] for i in range(KNOWN, len(ROOTS))])
    return guess, s


def cycle(b):
    """Damping per year and period of the wave of an AR(2) model with complex roots."""
    root = np.roots([1, -b[1], -b[2]])[0]
    return abs(root), 2 * np.pi / abs(np.angle(root))


def turning_years(x, sign=1, reach=3):
    """Years that are higher (sign 1) or lower (sign -1) than the neighbours up to `reach` years away."""
    y = sign * np.asarray(x)
    found = []
    for i in range(len(y)):
        near = np.r_[y[max(0, i - reach) : i], y[i + 1 : i + 1 + reach]]
        if i >= reach and i + reach < len(y) and y[i] > near.max():
            found.append(int(YEARS[i]))
    return found


def draw_look():
    fig, axes = plt.subplots(2, 1, figsize=(9, 5.4), sharex=True)
    for ax, x, title in (
        (axes[0], SUNSPOTS, "Sunspots per year"),
        (axes[1], ROOTS, "Their square roots"),
    ):
        ax.plot(YEARS[:KNOWN], x[:KNOWN], color=C.blue, lw=1.4)
        ax.plot(YEARS[KNOWN - 1 :], x[KNOWN - 1 :], color=C.gray, lw=1.4)
        ax.axvline(SPLIT - 0.5, color=C.ink, lw=1, ls="--")
        ax.set_title(title)
        ax.set_ylim(0)
    axes[0].text(SPLIT + 3, 212, "set aside", color=C.gray, va="center")
    axes[0].text(SPLIT - 4, 212, "used for modeling", color=C.blue, ha="right", va="center")
    axes[0].set_ylim(0, 225)
    axes[1].set_xlabel("year")
    fig.tight_layout()
    save(fig, __file__, "look")


def draw_correlations():
    x, lags = ROOTS[:KNOWN], np.arange(1, 25)
    band = 1.96 / np.sqrt(len(x))
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9), sharey=True)
    for ax, values, title in (
        (axes[0], acf(x, nlags=24)[1:], "Correlation with earlier years"),
        (axes[1], pacf(x, nlags=24, method="ywm")[1:], "What the lag adds to the shorter lags"),
    ):
        ax.axhspan(-band, band, color="#eeeeee", lw=0)
        ax.axhline(0, color=C.gray, lw=1)
        ax.bar(lags, values, width=0.55, color=C.blue)
        ax.set(title=title, xlabel="lag in years", ylim=(-0.85, 1), xticks=[1, 5, 9, 11, 15, 20])
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("correlation")
    axes[1].annotate("lag 9", (9, 0.31), (9, 0.55), ha="center", color=C.ink, arrowprops={"arrowstyle": "->"})
    axes[1].text(24.4, band + 0.03, "95% band without dependence", color=C.gray, ha="right", fontsize=9)
    fig.tight_layout()
    save(fig, __file__, "correlations")


def draw_residuals():
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.7), sharey=True)
    lags = np.arange(1, 21)
    for ax, chosen, title in (
        (axes[0], TWO, "Lags 1 and 2"),
        (axes[1], THREE, "Lags 1, 2 and 9"),
    ):
        e = fit(ROOTS, chosen)[1]
        band = 1.96 / np.sqrt(len(e))
        values = acf(e, nlags=20)[1:]
        ax.axhspan(-band, band, color="#eeeeee", lw=0)
        ax.axhline(0, color=C.gray, lw=1)
        ax.bar(lags, values, width=0.55, color=[C.red if abs(v) > band else C.orange for v in values])
        ax.set(title=title, xlabel="lag in years", ylim=(-0.25, 0.25), xticks=[1, 5, 9, 12, 15, 20])
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("correlation of the residuals")
    fig.tight_layout()
    save(fig, __file__, "residuals")


def draw_overfitting():
    orders = np.arange(1, 21)
    train = [rmse(fit(ROOTS, range(1, p + 1))[1]) for p in orders]
    test = []
    for p in orders:
        guess, _ = one_step(tuple(range(1, p + 1)))
        test.append(rmse(ROOTS[KNOWN:] - guess))
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.1))
    ax = axes[0]
    ax.plot(orders, train, "o-", color=C.blue, ms=4)
    ax.plot(orders, test, "o-", color=C.red, ms=4)
    ax.text(20, 0.93, "years used for the fit", color=C.blue, ha="right", va="center")
    ax.text(20, 1.19, "years set aside", color=C.red, ha="right", va="center")
    ax.set(
        title="One-step error",
        xlabel="number of lags $p$",
        ylabel="RMSE (roots)",
        ylim=(0.85, 2.05),
        xticks=[1, 2, 5, 9, 15, 20],
    )
    ax = axes[1]
    values = np.array([criteria(fit(ROOTS, range(1, p + 1))[1], p + 1) for p in orders])
    ax.plot(orders[1:], values[1:, 0], "o-", color=C.violet, ms=4)
    ax.plot(orders[1:], values[1:, 1], "o-", color=C.aqua, ms=4)
    three = criteria(fit(ROOTS, THREE)[1], 4)
    ax.plot([3, 3], three, "D", color=C.orange, ms=7)
    ax.annotate(
        "lags 1, 2, 9",
        (3.2, three[1]),
        (4.7, 669),
        color="#b34a12",
        va="center",
        arrowprops={"arrowstyle": "->"},
    )
    ax.annotate("", (3.2, three[0] - 0.8), (4.6, 671), arrowprops={"arrowstyle": "->"})
    ax.text(19.6, 697, "AIC", color=C.violet, ha="right")
    ax.text(14.4, 757, "BIC", color=C.aqua, ha="right")
    ax.set(title="Fit plus price", xlabel="number of lags $p$", xticks=[2, 5, 9, 15, 20], ylim=(660, 772))
    fig.tight_layout()
    save(fig, __file__, "overfitting")


def draw_forecasts():
    guess, s = one_step(THREE)
    years = YEARS[KNOWN:]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), width_ratios=(1.35, 1))
    ax = axes[0]
    low, high = np.maximum(guess - 1.96 * s, 0) ** 2, (guess + 1.96 * s) ** 2
    ax.fill_between(years, low, high, color=C.orange, alpha=0.22, lw=0)
    ax.plot(years, guess**2, color=C.orange, lw=1.6)
    ax.plot(years, SUNSPOTS[KNOWN:], "o", color=C.blue, ms=4)
    ax.set(title="One year ahead", xlabel="year", ylabel="sunspots", ylim=(0, 260))
    ax.text(1961.5, 243, "forecast with 95% interval", color="#b34a12", va="center")
    ax.text(1962, 215, "observed", color=C.blue, va="center")
    ax = axes[1]
    steps = np.arange(1, 12)
    curves = [
        ([rmse(test_errors(THREE, h)) for h in steps], C.orange, "lags 1, 2, 9", (6.6, 27.5)),
        ([rmse(test_errors(TWO, h)) for h in steps], C.violet, "lags 1, 2", (4.2, 64)),
        ([rmse(rival_errors("eleven", h)) for h in steps], C.gray, "eleven years ago", (3.5, 43.5)),
        ([rmse(rival_errors("last", h)) for h in steps], C.red, "last value", (6.1, 101)),
    ]
    for values, color, label, at in curves:
        ax.plot(steps, values, "o-", color=color, ms=4)
        ax.text(*at, label, color="#b34a12" if color == C.orange else color, va="center")
    ax.set(
        title="Further ahead",
        xlabel="years ahead",
        ylabel="RMSE (sunspots)",
        ylim=(0, 112),
        xticks=[1, 3, 5, 7, 9, 11],
    )
    fig.tight_layout()
    save(fig, __file__, "forecasts")


def main():
    use_style()
    train = ROOTS[:KNOWN]
    print("last years:", dict(zip(YEARS[246:251].tolist(), SUNSPOTS[246:251].tolist(), strict=True)))
    top, low = turning_years(SUNSPOTS), turning_years(SUNSPOTS, -1)
    gaps = np.diff(top)
    print("maxima", top, "distances", gaps.min(), gaps.max(), gaps.mean().round(2))
    print("minima", low)
    rise = [t - max(m for m in low if m < t) for t in top if t > low[0]]
    fall = [min(m for m in low if m > t) - t for t in top if t < low[-1]]
    print("rise", np.mean(rise).round(2), "fall", np.mean(fall).round(2))
    for name, x in (("raw", SUNSPOTS), ("root", ROOTS)):
        _, e = fit(x, TWO)
        fitted = x[START:KNOWN] - e
        high = fitted > np.median(fitted)
        print(
            name, "spread of residuals, low and high half:", e[~high].std().round(2), e[high].std().round(2)
        )
        print(name, "AIC with lags 1, 2, 9:", round(criteria(fit(x, THREE)[1], 4)[0], 1))
    print("acf", acf(train, nlags=12).round(2), "\npacf", pacf(train, nlags=12, method="ywm").round(2))
    print("band", round(1.96 / np.sqrt(KNOWN), 3))
    for lags in (TWO, THREE, NINE, tuple(range(1, 21))):
        b, e = fit(ROOTS, lags)
        aic, bic = criteria(e, len(b))
        print(f"\nlags {lags if len(lags) < 5 else len(lags)}: b {b.round(4) if len(b) < 5 else ''}")
        print(
            f"   training RMSE {rmse(e):.4f}, -2 log L {aic - 2 * len(b) - 2:.2f}, AIC {aic:.1f}, BIC {bic:.1f}"
        )
        if len(lags) < 20:
            print("   residual acf", acf(e, nlags=12)[1:].round(2))
            print(acorr_ljungbox(e, lags=[10, 20], model_df=len(lags)).round(4).to_string())
            print("   squares:", acorr_ljungbox(e**2, lags=[10]).round(4).to_string(header=False))
        guess, s = one_step(lags)
        inside = np.abs(ROOTS[KNOWN:] - guess) < 1.96 * s
        print(
            f"   s {s:.4f}, test RMSE roots {rmse(ROOTS[KNOWN:] - guess):.3f}, inside {inside.sum()} of {len(guess)}"
        )
        print(
            "   test RMSE, 1, 2, 5, 10 years:", [round(rmse(test_errors(lags, h)), 1) for h in (1, 2, 5, 10)]
        )
    for rule in ("last", "eleven", "mean"):
        print(rule, [round(rmse(rival_errors(rule, h)), 1) for h in (1, 2, 5, 10)])
    b = fit(ROOTS, TWO)[0]
    print("AR(2): damping and period", cycle(b), "level", (b[0] / (1 - b[1] - b[2])) ** 2)
    for lags in (TWO, THREE):
        print("forecast for 1950", lags, path(fit(ROOTS, lags)[0], lags, train, 1)[0])
    draw_look()
    draw_correlations()
    draw_residuals()
    draw_overfitting()
    draw_forecasts()


if __name__ == "__main__":
    main()
