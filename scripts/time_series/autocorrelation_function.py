"""Numbers and figures for notes/time_series/autocorrelation_function.md.

python scripts/time_series/autocorrelation_function.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import co2, elnino, nile, sunspots

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

DAYS = np.array([3, 5, 4, 6, 8, 7, 5, 2])  # eight made-up noon temperatures
BREAK = 28  # the Nile years 1871 to 1898 come before the drop


def acf(x, lags):
    """Sample autocorrelations at lags 0..lags."""
    z = np.asarray(x, float) - np.mean(x)
    return np.array([z[: len(z) - h] @ z[h:] for h in range(lags + 1)]) / (z @ z)


def pacf_from_acf(rho):
    """Partial autocorrelations at lags 0..m: the last coefficient of each system of equations."""
    result = [1.0]
    for k in range(1, len(rho)):
        matrix = [[rho[abs(i - j)] for j in range(k)] for i in range(k)]
        result.append(np.linalg.solve(matrix, rho[1 : k + 1])[-1])
    return np.array(result)


def bartlett_band(r, n):
    """Limits for lag h = 1, 2, ... if the true correlations end before lag h."""
    r = np.asarray(r)
    return np.array([1.96 * np.sqrt((1 + 2 * np.sum(r[1:h] ** 2)) / n) for h in range(1, len(r))])


def nile_flow():
    data = nile.load_pandas().data
    return data["year"].to_numpy().astype(int), data["volume"].to_numpy()


def without_drop(flow):
    """Deviations from the mean before 1899 and the mean from 1899 on."""
    return np.r_[flow[:BREAK] - flow[:BREAK].mean(), flow[BREAK:] - flow[BREAK:].mean()]


def sunspot_numbers():
    data = sunspots.load_pandas().data
    return data["YEAR"].to_numpy().astype(int), data["SUNACTIVITY"].to_numpy()


def pacific():
    """Monthly sea temperature 1950 to 2010, one row per year."""
    return elnino.load_pandas().data.drop(columns="YEAR").to_numpy()


def carbon_dioxide():
    return co2.load_pandas().data["co2"].resample("MS").mean().interpolate().to_numpy()


def false_alarms(n=100, lags=20, repeats=20_000, seed=6):
    """White noise: share of single lags outside the band, and of series with at least one lag outside."""
    w = np.random.default_rng(seed).normal(size=(repeats, n))
    z = w - w.mean(axis=1, keepdims=True)
    total = (z**2).sum(axis=1)
    r = np.array([(z[:, : n - h] * z[:, h:]).sum(axis=1) / total for h in range(1, lags + 1)])
    outside = np.abs(r) > 1.96 / np.sqrt(n)
    return outside.mean(), outside.any(axis=0).mean()


def theoretical_acf(phi, theta, lags, terms=400):
    """ACF of an ARMA(1,1) from its weights on past noise."""
    psi = np.r_[1.0, (phi + theta) * phi ** np.arange(terms)]
    g = np.array([psi[: len(psi) - h] @ psi[h:] for h in range(lags + 1)])
    return g / g[0]


def simulate(phi, theta, n, rng):
    w = rng.normal(size=n + 200)
    x = np.zeros(n + 200)
    for t in range(1, n + 200):
        x[t] = phi * x[t - 1] + w[t] + theta * w[t - 1]
    return x[200:]


def stems(ax, values, color, band=None, start=1):
    """Correlations as vertical lines, with the band as a gray strip."""
    lags = np.arange(start, len(values))
    if band is not None:
        ax.axhspan(-band, band, color="#ececec", lw=0, zorder=0)
    ax.axhline(0, color="#9a9a9a", lw=1)
    ax.vlines(lags, 0, values[start:], color=color, lw=2)
    ax.plot(lags, values[start:], "o", color=color, ms=3.5)
    ax.grid(False)


def draw_pairs():
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4))
    for ax, h in zip(axes, (1, 3), strict=True):
        ax.axhline(5, color=C.gray, lw=1, ls="--")
        ax.axvline(5, color=C.gray, lw=1, ls="--")
        ax.plot(DAYS[:-h], DAYS[h:], "o", color=C.blue)
        ax.text(8.9, 5.15, "mean", color=C.gray, ha="right", fontsize=9.5)
        ax.set(
            title=f"Lag {h}: $r_{h}={acf(DAYS, 3)[h]:.2f}$",
            xlabel="temperature on day $t$",
            ylabel=f"temperature on day $t+{h}$",
            xlim=(1, 9),
            ylim=(1, 9),
            aspect="equal",
        )
    fig.tight_layout()
    save(fig, __file__, "pairs")


def draw_nile():
    year, flow = nile_flow()
    fig = plt.figure(figsize=(10, 6))
    grid = fig.add_gridspec(2, 2, height_ratios=(1, 1))
    ax = fig.add_subplot(grid[0, :])
    ax.plot(year, flow, color=C.blue, lw=1.5)
    for part, x in ((slice(None, BREAK), 1893), (slice(BREAK, None), 1955)):
        level = flow[part].mean()
        ax.plot(year[part][[0, -1]], [level, level], color=C.orange)
        ax.text(x, 1285, f"mean {level:.0f}", color="#b34a12", ha="center")
    ax.set(title="Flow of the Nile at Aswan", ylabel="100 million m³ per year", xlim=(1870, 1971))
    left = fig.add_subplot(grid[1, 0])
    stems(left, acf(flow, 20), C.blue, 0.196)
    left.set(title="Autocorrelations of the flow", xlabel="lag (years)", ylim=(-0.3, 0.6))
    right = fig.add_subplot(grid[1, 1], sharey=left)
    stems(right, acf(without_drop(flow), 20), C.orange, 0.196)
    right.set(title="After subtracting the two means", xlabel="lag (years)")
    for ax in (left, right):
        ax.set_xticks([1, 5, 10, 15, 20])
    fig.tight_layout()
    save(fig, __file__, "nile")


def draw_shapes():
    _, spots = sunspot_numbers()
    series = (
        ("Rising trend: carbon dioxide", carbon_dioxide(), "lag (months)", 48),
        ("Season: Pacific temperature", pacific().ravel(), "lag (months)", 48),
        ("Loose cycle: sunspots", spots, "lag (years)", 48),
        ("One lag only: changes of the Nile", np.diff(nile_flow()[1]), "lag (years)", 24),
    )
    fig, axes = plt.subplots(2, 2, figsize=(10, 6), sharey=True)
    for ax, (title, x, label, lags) in zip(axes.flat, series, strict=True):
        stems(ax, acf(x, lags), C.blue, 1.96 / np.sqrt(len(x)))
        ax.set(
            title=title, xlabel=label, ylim=(-0.85, 1.05), xticks=range(0, lags + 1, 12 if lags > 24 else 6)
        )
    fig.tight_layout()
    save(fig, __file__, "shapes")


def draw_sunspots():
    year, spots = sunspot_numbers()
    r = acf(spots, 30)
    fig = plt.figure(figsize=(10, 6))
    grid = fig.add_gridspec(2, 2)
    ax = fig.add_subplot(grid[0, :])
    ax.plot(year, spots, color=C.blue, lw=1.4)
    ax.set(title="Yearly sunspot numbers", xlim=(1698, 2010), ylim=(0, 200))
    band = 1.96 / np.sqrt(len(spots))
    left = fig.add_subplot(grid[1, 0])
    stems(left, r, C.blue, band)
    left.set(title="Autocorrelation", xlabel="lag (years)", ylim=(-0.75, 0.9))
    right = fig.add_subplot(grid[1, 1], sharey=left)
    stems(right, pacf_from_acf(r), C.violet, band)
    right.set(title="Partial autocorrelation", xlabel="lag (years)")
    fig.tight_layout()
    save(fig, __file__, "sunspots")


def draw_models(n=100, lags=12):
    rng = np.random.default_rng(12)
    models = (("AR(1), $\\phi=0.7$", 0.7, 0), ("MA(1), $\\theta=0.8$", 0, 0.8), ("ARMA(1,1)", 0.7, 0.8))
    fig, axes = plt.subplots(3, 2, figsize=(10, 7.4), sharex=True, sharey=True)
    at = np.arange(1, lags + 1)
    for row, (name, phi, theta) in zip(axes, models, strict=True):
        rho = theoretical_acf(phi, theta, lags)
        r = acf(simulate(phi, theta, n, rng), lags)
        for ax, truth, estimate, kind in (
            (row[0], rho, r, "autocorrelation"),
            (row[1], pacf_from_acf(rho), pacf_from_acf(r), "partial"),
        ):
            ax.axhspan(-1.96 / np.sqrt(n), 1.96 / np.sqrt(n), color="#ececec", lw=0, zorder=0)
            ax.axhline(0, color="#9a9a9a", lw=1)
            ax.bar(at, truth[1:], width=0.55, color="#9dc8f7")
            ax.plot(at, estimate[1:], "o", color=C.orange, ms=5)
            ax.set(title=f"{name}: {kind}", ylim=(-0.55, 1), xticks=range(1, lags + 1))
            ax.grid(False)
    axes[0, 0].text(6.2, 0.75, "bars: model", color="#1757ac")
    axes[0, 0].text(6.2, 0.55, "dots: one sample of 100", color="#b34a12")
    for ax in axes[-1]:
        ax.set_xlabel("lag")
    fig.tight_layout()
    save(fig, __file__, "models")


def main():
    use_style()
    r = acf(DAYS, 7)
    print("eight days:", r.round(4), "sum of r_1..r_7:", r[1:].sum())
    print("ordinary correlation of the 7 pairs:", np.corrcoef(DAYS[:-1], DAYS[1:])[0, 1])
    print("band for n = 8 and 100:", 1.96 / np.sqrt(8), 1.96 / np.sqrt(100))
    single, any_lag = false_alarms()
    print(
        f"white noise, n=100, 20 lags: {single:.4f} of single lags outside, {any_lag:.3f} of series",
        1 - 0.95**20,
    )
    _, flow = nile_flow()
    r = acf(flow, 20)
    print("Nile:", r[:11].round(3))
    print("   Bartlett limits:", bartlett_band(r, 100).round(3))
    print("   means:", flow[:BREAK].mean(), flow[BREAK:].mean())
    print("   without the drop:", acf(without_drop(flow), 10).round(3))
    print("   changes:", acf(np.diff(flow), 5).round(3))
    sea = pacific()
    print("Pacific, lags 1, 6, 12:", acf(sea.ravel(), 12)[[1, 6, 12]].round(3))
    print("   without the monthly means:", acf((sea - sea.mean(axis=0)).ravel(), 12)[[1, 2, 6, 12]].round(3))
    print("CO2, lags 1, 12, 24:", acf(carbon_dioxide(), 24)[[1, 12, 24]].round(3))
    _, spots = sunspot_numbers()
    r = acf(spots, 30)
    print("sunspots:", r[:13].round(4), "band", 1.96 / np.sqrt(len(spots)))
    print("   lag 2 partial:", (r[2] - r[1] ** 2) / (1 - r[1] ** 2), "r1^2", r[1] ** 2)
    print("   partial:", pacf_from_acf(r)[:13].round(3))
    print("straight line 1..10:", acf(np.arange(1, 11), 9).round(3))
    draw_pairs()
    draw_nile()
    draw_shapes()
    draw_sunspots()
    draw_models()


if __name__ == "__main__":
    main()
