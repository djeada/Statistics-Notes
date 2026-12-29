"""Numbers and figures for notes/time_series/frequency_domain_analysis.md.

python scripts/time_series/frequency_domain_analysis.py

Data: yearly sunspot numbers 1700-2008 from statsmodels; the eight quarters are made up.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import statsmodels.api as sm
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Made-up sales of a garden centre in eight quarters, in thousands.
SALES = np.array([5.0, 9, 6, 2, 7, 8, 3, 0])


def sunspots():
    data = sm.datasets.sunspots.load_pandas().data
    return data["YEAR"].to_numpy(int), data["SUNACTIVITY"].to_numpy(float)


def wave(x, k):
    """Coefficients of cosine and sine with k cycles in the series, and the sum of squares they explain."""
    n = len(x)
    t = np.arange(n)
    cosine, sine = np.cos(2 * np.pi * k * t / n), np.sin(2 * np.pi * k * t / n)
    z = x - x.mean()
    if 2 * k == n:
        a = z @ cosine / n
        return a, 0.0, n * a**2
    a, b = 2 * z @ cosine / n, 2 * z @ sine / n
    return a, b, n / 2 * (a**2 + b**2)


def periodogram(x, taper=None):
    """Frequencies k/n (k >= 1) and I(k/n) = |sum of x_t exp(-2 pi i k t / n)|^2 / n after removing the mean."""
    n = len(x)
    z = x - x.mean()
    if taper is not None:
        z = z * taper / np.sqrt(np.mean(taper**2))
    power = np.abs(np.fft.rfft(z)) ** 2 / n
    return np.arange(1, len(power)) / n, power[1:]


def smoothed(power, span=7):
    """Mean of `span` neighbouring ordinates; shorter windows at the ends."""
    weights = np.ones(span)
    return np.convolve(power, weights, "same") / np.convolve(np.ones(len(power)), weights, "same")


def best_wave(t, x, periods):
    """Constant, cosine and sine for the period that fits best."""

    def fit(period):
        rows = np.column_stack(
            [np.ones(len(t)), np.cos(2 * np.pi * t / period), np.sin(2 * np.pi * t / period)]
        )
        coef = np.linalg.lstsq(rows, x, rcond=None)[0]
        return coef, np.sum((x - rows @ coef) ** 2)

    period = min(periods, key=lambda p: fit(p)[1])
    coef, sse = fit(period)
    return period, coef, 1 - sse / np.sum((x - x.mean()) ** 2)


def ar2_spectrum(f, phi1, phi2, variance):
    return variance / np.abs(1 - phi1 * np.exp(-2j * np.pi * f) - phi2 * np.exp(-4j * np.pi * f)) ** 2


def leaked(x, taper=None, distance=3):
    """Share of the power that lies more than `distance` ordinates away from the true frequency 0.105."""
    f, power = periodogram(x, taper)
    away = np.abs(f - 0.105) * len(x) > distance
    return power[away].sum() / power.sum()


def largest_ordinate(m, repeats=20_000, seed=6):
    """Mean over simulated white noise of the largest of m ordinates, relative to their mean."""
    x = np.random.default_rng(seed).normal(size=(repeats, 2 * m + 1))
    power = np.abs(np.fft.rfft(x - x.mean(axis=1, keepdims=True), axis=1)[:, 1:]) ** 2
    return np.mean(power.max(axis=1) / power.mean(axis=1))


def figure_sales():
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4), width_ratios=(1.5, 1))
    t, grid = np.arange(8), np.linspace(0, 7, 300)
    a, b, _ = wave(SALES, 2)
    ax = axes[0]
    ax.plot(
        grid,
        SALES.mean() + a * np.cos(2 * np.pi * grid / 4) + b * np.sin(2 * np.pi * grid / 4),
        color=C.orange,
    )
    ax.axhline(SALES.mean(), color=C.gray, lw=1, ls="--")
    ax.plot(t, SALES, "o", color=C.blue)
    ax.text(5.55, 8.2, "one cycle in 4 quarters", color=C.orange)
    ax.set(
        title="Eight quarters", xlabel="quarter $t$", ylabel="sales, thousands", xlim=(-0.2, 8.6), xticks=t
    )
    ax = axes[1]
    parts = [wave(SALES, k)[2] for k in range(1, 5)]
    ax.bar(range(1, 5), parts, color=[C.blue, C.orange, C.blue, C.blue], width=0.6)
    for k, value in enumerate(parts, 1):
        ax.text(k, value + 1.2, f"{value:.1f}", ha="center", color=C.gray)
    ax.set(title="Sum of squares, total 68", xlabel="cycles in the eight quarters", ylim=(0, 67))
    ax.set_xticks(range(1, 5))
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    save(fig, __file__, "sales")


def figure_sunspots(x):
    f, power = periodogram(x)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.2), sharex=True)
    ax = axes[0]
    ax.vlines(f, 0, power / 1000, color=C.blue, lw=1.4)
    for k, label, dx in ((28, "11.0 years", -0.004), (31, "10.0 years", 0.006), (3, "103 years", 0.004)):
        ax.text(
            f[k - 1] + dx, power[k - 1] / 1000 + 0.6, label, color=C.gray, ha="right" if k == 28 else "left"
        )
    ax.set(title="Raw periodogram", xlabel="cycles per year", ylabel="power, thousands", ylim=(0, 73))
    ax = axes[1]
    smooth = smoothed(power) / 1000
    low, high = 14 / stats.chi2.ppf([0.975, 0.025], 14)
    ax.fill_between(f[3:-3], low * smooth[3:-3], high * smooth[3:-3], color=C.blue, alpha=0.18, lw=0)
    ax.plot(f[3:-3], smooth[3:-3], color=C.blue)
    params = sm.tsa.ARIMA(x, order=(2, 0, 0)).fit().params
    ax.plot(f, ar2_spectrum(f, *params[1:]) / 1000, color=C.orange, lw=1.6)
    ax.text(0.125, 21, "mean of 7 neighbours,\nwith 95% limits", color=C.blue)
    ax.text(0.125, 14, "AR(2) model", color=C.orange)
    ax.set(title="Smoothed", xlabel="cycles per year", xlim=(0, 0.3), ylim=(0, 56))
    fig.tight_layout()
    save(fig, __file__, "sunspots")


def figure_noise():
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.7), sharey=True)
    rng = np.random.default_rng(14)
    short, long = rng.normal(size=100), rng.normal(size=1600)
    for ax, (f, power), title in (
        (axes[0], periodogram(short), "100 values"),
        (axes[1], periodogram(long), "1600 values"),
        (axes[2], (periodogram(long)[0], smoothed(periodogram(long)[1], 33)), "1600, smoothed over 33"),
    ):
        ax.plot(f, power, color=C.blue, lw=0.9 if len(f) > 100 else 1.4)
        ax.axhline(1, color=C.orange, lw=1.8)
        ax.set(title=title, xlabel="frequency", xlim=(0, 0.5), ylim=(0, 8.5))
        print(f"  {title}: SD of the ordinates {power.std():.2f}, largest {power.max():.2f}")
    axes[0].set_ylabel("periodogram of white noise")
    axes[0].text(0.49, 7.6, "truth: 1", color=C.orange, ha="right")
    fig.tight_layout()
    save(fig, __file__, "noise")


def figure_leakage():
    t = np.arange(100)
    whole, half = np.sin(2 * np.pi * 0.1 * t), np.sin(2 * np.pi * 0.105 * t)
    hann = np.hanning(102)[1:-1]
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4))
    ax = axes[0]
    f, power = periodogram(whole)
    ax.bar(f - 0.0016, power, 0.0032, color=C.blue)
    ax.bar(f + 0.0016, periodogram(half)[1], 0.0032, color=C.red)
    ax.text(0.095, 24, "10 cycles", color=C.blue, ha="right")
    ax.text(0.117, 11.3, "10.5 cycles", color=C.red)
    ax.set(title="A pure wave in 100 values", xlabel="frequency", ylabel="power", xlim=(0.05, 0.16))
    ax = axes[1]
    ax.semilogy(f, periodogram(half)[1], color=C.red)
    ax.semilogy(f, periodogram(half, hann)[1], color=C.violet)
    ax.text(0.27, 0.06, "10.5 cycles", color=C.red)
    ax.text(0.21, 1.2e-5, "10.5 cycles, tapered", color=C.violet, ha="left")
    ax.set(title="The same, logarithmic", xlabel="frequency", xlim=(0, 0.5), ylim=(1e-8, 100))
    fig.tight_layout()
    save(fig, __file__, "leakage")


def figure_aliasing(period=12.42):
    days = np.linspace(0, 16, 4000)
    noon = np.arange(17)
    fig, ax = plt.subplots(figsize=(8.6, 3.9))
    ax.plot(days, np.cos(2 * np.pi * 24 / period * days), color=C.light, lw=1.2)
    ax.plot(days, np.cos(2 * np.pi * (2 - 24 / period) * days), color=C.orange)
    ax.plot(noon, np.cos(2 * np.pi * 24 / period * noon), "o", color=C.blue)
    ax.text(0, 1.27, "tide, every 12.42 hours", color=C.gray)
    ax.text(7.7, 1.27, "measured once a day", color=C.blue, ha="center")
    ax.text(16, 1.27, "apparent cycle: 14.8 days", color=C.orange, ha="right")
    ax.set(
        xlabel="days", ylabel="height of the water", ylim=(-1.15, 1.5), xlim=(-0.2, 16.2), yticks=[-1, 0, 1]
    )
    save(fig, __file__, "aliasing")


def figure_drift(year, x, period, coef):
    t = year - 1700
    use = year < 1860
    fig, ax = plt.subplots(figsize=(8.6, 4))
    ax.plot(year[use], x[use], color=C.blue, lw=1.6)
    line = coef[0] + coef[1] * np.cos(2 * np.pi * t / period) + coef[2] * np.sin(2 * np.pi * t / period)
    ax.plot(year[t < 100], line[t < 100], color=C.orange)
    later = use & (t >= 99)
    ax.plot(year[later], line[later], color=C.red)
    ax.axvline(1799.5, color=C.gray, lw=1, ls="--")
    ax.text(1701, 163, "wave fitted to these 100 years", color=C.orange)
    ax.text(1802, 163, "continued", color=C.red)
    ax.text(1838.5, 140, "sunspots", color=C.blue, ha="left")
    ax.set(ylabel="yearly sunspot number", ylim=(-5, 180), xlim=(1698, 1862))
    save(fig, __file__, "drift")


def main():
    use_style()
    print("sales: mean", SALES.mean(), "sum of squares", np.sum((SALES - SALES.mean()) ** 2))
    f, power = periodogram(SALES)
    for k in range(1, 5):
        a, b, ss = wave(SALES, k)
        print(f"  k={k}: a {a:.4f}, b {b:.4f}, sum of squares {ss:.3f}, periodogram {power[k - 1]:.4f}")

    year, x = sunspots()
    n = len(x)
    f, power = periodogram(x)
    m = len(power)
    print(f"sunspots: {n} years, {m} ordinates, mean ordinate {power.mean():.0f}")
    for k in np.argsort(power)[::-1][:6] + 1:
        share = power[k - 1] / power.sum()
        print(f"  {k} cycles: period {n / k:.2f}, power {power[k - 1]:.0f}, share {share:.3f}", end=", ")
        print(f"{power[k - 1] / power.mean():.1f} times the mean")
    band = (1 / f >= 9) & (1 / f <= 12.5)
    print(f"  periods 9 to 12.5: {power[band].sum() / power.sum():.3f}, ordinates {band.sum()}")
    print("  peak of the smoothed periodogram:", 1 / f[np.argmax(smoothed(power))])
    share = power.max() / power.sum()
    print(f"  Fisher's test, first term: {m * (1 - share) ** (m - 1):.1e}")
    print("largest ordinate of noise:", largest_ordinate(m), np.sum(1 / np.arange(1, m + 1)))
    print("limits for 14 degrees of freedom", 14 / stats.chi2.ppf([0.975, 0.025], 14))
    params = sm.tsa.ARIMA(x, order=(2, 0, 0)).fit().params
    grid = np.linspace(0.01, 0.5, 100_000)
    peak = grid[np.argmax(ar2_spectrum(grid, *params[1:]))]
    print("AR(2):", params.round(3), "peak of its spectrum at", 1 / peak)
    print("difference filter at 100, 11, 2 years:", [4 * np.sin(np.pi / p) ** 2 for p in (100, 11, 2)])
    period, coef, r2 = best_wave(np.arange(100), x[:100], np.arange(8, 14, 0.01))
    print(f"first 100 years: period {period:.2f}, R2 {r2:.3f}")
    t = np.arange(n)
    line = coef[0] + coef[1] * np.cos(2 * np.pi * t / period) + coef[2] * np.sin(2 * np.pi * t / period)
    print("  correlation 1800-1849:", np.corrcoef(line[100:150], x[100:150])[0, 1])
    t = np.arange(100)
    whole, half = np.sin(2 * np.pi * 0.1 * t), np.sin(2 * np.pi * 0.105 * t)
    print("leakage: ordinates 10, 11 for 10 and 10.5 cycles", periodogram(whole)[1][9:11], end=" ")
    print(periodogram(half)[1][9:11], "far away", leaked(half), leaked(half, np.hanning(102)[1:-1]))
    print("tide:", 24 / 12.42, 2 - 24 / 12.42, 1 / (2 - 24 / 12.42))
    figure_sales()
    figure_sunspots(x)
    figure_noise()
    figure_leakage()
    figure_aliasing()
    figure_drift(year, x, period, coef)


if __name__ == "__main__":
    main()
