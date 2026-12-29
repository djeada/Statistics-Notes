"""Numbers and figures for notes/time_series/stationarity.md.

python scripts/time_series/stationarity.py
"""

import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from statsmodels.datasets import macrodata, nile
from statsmodels.tsa.stattools import adfuller, kpss

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

CONSTANT, PHI, SIGMA = 1.0, 0.8, 1.0  # x_t = 1 + 0.8 x_{t-1} + w_t
KPSS_LAGS = 4


def mean_and_variance(steps, constant=CONSTANT, phi=PHI, sigma=SIGMA):
    """Mean and variance of x_0, x_1, ..., if the process starts with the fixed value 0."""
    m, v = [0.0], [0.0]
    for _ in range(steps):
        m.append(constant + phi * m[-1])
        v.append(phi**2 * v[-1] + sigma**2)
    return np.array(m), np.array(v)


def ar1(number, steps, phi, rng, constant=0.0, burn_in=0):
    """Several paths that start at 0, one per row; the first `burn_in` values are thrown away."""
    x = np.zeros((number, steps + burn_in + 1))
    for t in range(1, x.shape[1]):
        x[:, t] = constant + phi * x[:, t - 1] + rng.normal(0, SIGMA, number)
    return x[:, burn_in + 1 :]


def dickey_fuller(x):
    """t ratio of the slope in the regression of x_t - x_{t-1} on 1 and x_{t-1}, row by row."""
    change, before = np.diff(x, axis=1), x[:, :-1]
    n = change.shape[1]
    b = before - before.mean(axis=1, keepdims=True)
    c = change - change.mean(axis=1, keepdims=True)
    sbb = (b * b).sum(axis=1)
    slope = (b * c).sum(axis=1) / sbb
    residual = c - slope[:, None] * b
    return slope / np.sqrt((residual**2).sum(axis=1) / (n - 2) / sbb)


def kpss_statistic(x, lags=KPSS_LAGS):
    """KPSS statistic for a constant level, row by row."""
    e = x - x.mean(axis=1, keepdims=True)
    n = x.shape[1]
    long_run = (e * e).sum(axis=1) / n
    for h in range(1, lags + 1):
        long_run += 2 * (1 - h / (lags + 1)) * (e[:, h:] * e[:, :-h]).sum(axis=1) / n
    return (np.cumsum(e, axis=1) ** 2).sum(axis=1) / n**2 / long_run


def rejection_rates(phi, n=100, repetitions=5000, seed=9):
    """How often do the two tests reject their null hypothesis at the 5% level?"""
    rng = np.random.default_rng(seed)
    x = ar1(repetitions, n, phi, rng, burn_in=0 if phi == 1 else 200)
    unit_root = np.mean(dickey_fuller(x) < critical_value(n))
    return unit_root, np.mean(kpss_statistic(x) > 0.463)


def critical_value(n):
    """5% point of the Dickey-Fuller test with a constant (MacKinnon's approximation)."""
    return -2.86154 - 2.8903 / n - 4.234 / n**2 - 40.040 / n**3


def real_series():
    """Name, values and deterministic part ("c" = level, "ct" = level and trend)."""
    flow = nile.load_pandas().data
    economy = macrodata.load_pandas().data
    product = 100 * np.log(economy["realgdp"].to_numpy())
    return [
        ("Nile from 1899", flow["volume"].to_numpy()[flow["year"] >= 1899], "c"),
        ("log GDP", product, "ct"),
        ("Nile from 1871", flow["volume"].to_numpy(), "c"),
        ("unemployment", economy["unemp"].to_numpy(), "c"),
        ("growth of GDP", np.diff(product), "c"),
    ]


def both_tests(x, terms):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # KPSS p-values outside the table of 0.01 to 0.1, future result types
        adf = adfuller(x, regression=terms)
        level = kpss(x, regression=terms, nlags="auto")
    return (adf[0], adf[1], adf[4]["5%"]), (level[0], level[1], level[3]["5%"])


def quiz():
    """Four series of 200 values; only the first is stationary."""
    rng = np.random.default_rng(31)
    n = 200
    t = np.arange(n)
    return [
        ar1(1, n, 0.93, rng, burn_in=300)[0],
        np.cumsum(rng.normal(0, 0.45, n)),
        rng.normal(size=n) * (0.6 + 1.5 * t / n),
        rng.normal(size=n) + 1.6 * t / n,
    ]


def autocorrelation(x):
    d = x - x.mean()
    return (d[1:] * d[:-1]).sum() / (d * d).sum()


def quiz_figure():
    fig, axes = plt.subplots(2, 2, figsize=(10.5, 5.2), sharex=True)
    for ax, x, letter in zip(axes.flat, quiz(), "ABCD", strict=True):
        ax.plot(x, color=C.blue, lw=1.2)
        ax.set_title(letter)
    fig.tight_layout()
    save(fig, __file__, "quiz")


def fans_figure():
    fig, axes = plt.subplots(1, 3, figsize=(12, 4))
    t = np.arange(61)
    for ax, phi, limits in zip(axes, (0.8, 1.0, 1.05), (8, 24, 80), strict=True):
        paths = ar1(40, 60, phi, np.random.default_rng(5))
        paths = np.column_stack([np.zeros(40), paths])
        spread = 2 * np.sqrt(mean_and_variance(60, 0, phi)[1])
        ax.plot(t, paths.T, color="#b5b5b5", lw=0.8)
        ax.plot(t, paths[0], color=C.blue, lw=1.6)
        ax.plot(t, spread, color=C.orange)
        ax.plot(t, -spread, color=C.orange)
        ax.set(xlabel="t", ylim=(-limits, limits), title=f"φ = {phi:g}")
    axes[0].text(30, 5, "two standard deviations", color=C.orange, ha="center")
    fig.tight_layout()
    save(fig, __file__, "fans")


def remedies():
    """A noisy line and a walk with drift, each with a line subtracted and differenced."""
    rng = np.random.default_rng(14)
    t = np.arange(200)
    line = 0.1 * t + rng.normal(size=200)
    walk = np.cumsum(0.1 + rng.normal(size=200))
    return [(x, x - np.polyval(np.polyfit(t, x, 1), t), np.diff(x)) for x in (line, walk)]


def remedies_figure():
    fig, axes = plt.subplots(2, 3, figsize=(12, 5.6), sharex=True)
    names = ["line plus noise", "random walk with drift"]
    good = [(True, False), (False, True)]
    for row, name, versions, ok in zip(axes, names, remedies(), good, strict=True):
        row[0].plot(versions[0], color=C.blue, lw=1.2)
        row[0].set_title(name)
        for ax, x, right, what in zip(
            row[1:], versions[1:], ok, ("line subtracted", "differenced"), strict=True
        ):
            ax.plot(x, color=C.aqua if right else C.red, lw=1.1)
            r = f"{autocorrelation(x):.2f}".replace("-", "−")
            ax.set_title(f"{what}: autocorrelation {r}")
    fig.tight_layout()
    save(fig, __file__, "remedies")


def ratios(n=100, repetitions=20_000):
    return dickey_fuller(ar1(repetitions, n, 1.0, np.random.default_rng(4)))


def dickey_fuller_figure():
    ratio = ratios()
    x = np.linspace(-5, 4, 400)
    fig, ax = plt.subplots(figsize=(8, 4.3))
    ax.hist(ratio, np.arange(-5.5, 3.6, 0.15), density=True, color="#f9c0a4", lw=0)
    ax.plot(x, stats.t.pdf(x, 97), color=C.gray, ls="--", lw=1.5)
    ax.text(1.35, 0.25, "Student's t", color=C.gray)
    ax.text(-3.0, 0.42, "20,000 simulated\nrandom walks", color=C.orange, ha="right", va="center")
    ax.axvline(critical_value(100), color=C.red, lw=1.4)
    ax.text(-2.98, 0.2, "5% limit −2.89", color=C.red, ha="right")
    ax.set(xlabel="t ratio of the slope", ylabel="density", xlim=(-5.5, 4))
    ax.set_title("When there is a unit root, the ratio is almost always negative")
    save(fig, __file__, "dickey_fuller")


def main():
    use_style()
    m, v = mean_and_variance(60)
    print("mean:", m[:6].round(3), "limit", CONSTANT / (1 - PHI))
    print("variance:", v[:6].round(3), "limit", round(SIGMA**2 / (1 - PHI**2), 3))
    print("variance after 60 steps with 1.05:", round(mean_and_variance(60, 0, 1.05)[1][-1], 1))
    print("half-life:", round(np.log(0.5) / np.log(PHI), 1))
    for name, (_, detrended, differenced) in zip(("line", "walk"), remedies(), strict=True):
        print(
            f"{name}: subtracted {autocorrelation(detrended):.2f}, differenced {autocorrelation(differenced):.2f}"
        )
    ratio = ratios()
    limit = stats.t.ppf(0.05, 97)
    print(f"ratio: median {np.median(ratio):.2f}, 5% point {np.quantile(ratio, 0.05):.2f},")
    print(f"  below {limit:.2f}: {np.mean(ratio < limit):.1%}, negative {np.mean(ratio < 0):.1%}")
    print("critical value for n = 100:", round(critical_value(100), 2))
    for name, x, terms in real_series():
        adf, level = both_tests(x, terms)
        print(f"{name} ({terms}, n {len(x)}): ADF {adf[0]:.2f}, p {adf[1]:.4f}, limit {adf[2]:.2f};", end=" ")
        print(f"KPSS {level[0]:.3f}, p {level[1]:.3f}, limit {level[2]}")
    for n in (100, 400):
        for phi in (0.5, 0.8, 0.9, 0.95, 1.0):
            a, k = rejection_rates(phi, n)
            print(f"n {n}, phi {phi}: ADF rejects {a:.0%}, KPSS rejects {k:.0%}")
    quiz_figure()
    fans_figure()
    remedies_figure()
    dickey_fuller_figure()


if __name__ == "__main__":
    main()
