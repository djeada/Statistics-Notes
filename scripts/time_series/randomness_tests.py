"""Numbers and figures for notes/time_series/randomness_tests.md.

python scripts/time_series/randomness_tests.py
"""

import sys
from math import comb, factorial
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from scipy import stats
from statsmodels.datasets import nile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

DATA = nile.load_pandas().data
YEARS, FLOW = DATA["year"].to_numpy(int), DATA["volume"].to_numpy(float)
DAM = 1899  # first year of the lower level
TEN = slice(1894 - 1871, 1904 - 1871)  # the ten years 1894 to 1903
N, REPEATS = 100, 10_000  # length and number of the simulated series


# --- statistics; the last axis is time, so that many series can be treated at once ---


def turning_points(x):
    step = np.diff(x)
    return np.sum(step[..., 1:] * step[..., :-1] < 0, axis=-1)


def runs(x):
    """Number of runs above and below the median, and the numbers of values above and below it."""
    above = x > np.median(x, axis=-1, keepdims=True)
    changes = np.sum(above[..., 1:] != above[..., :-1], axis=-1)
    return 1 + changes, above.sum(axis=-1), (~above).sum(axis=-1)


def rank_correlation(x):
    """Spearman's correlation between value and time, without ties."""
    n = x.shape[-1]
    ranks = np.argsort(np.argsort(x, axis=-1), axis=-1)
    return 1 - 6 * np.sum((ranks - np.arange(n)) ** 2, axis=-1) / (n * (n**2 - 1))


def autocorrelations(x, m):
    d = x - x.mean(axis=-1, keepdims=True)
    n = x.shape[-1]
    products = np.stack([np.sum(d[..., h:] * d[..., : n - h], axis=-1) for h in range(1, m + 1)], axis=-1)
    return products / np.sum(d**2, axis=-1)[..., None]


def ljung_box(x, m):
    n = x.shape[-1]
    r = autocorrelations(x, m)
    return n * (n + 2) * np.sum(r**2 / (n - np.arange(1, m + 1)), axis=-1)


# --- what these statistics do if every order of the values is equally likely ---


def turning_point_distribution(n):
    """Exact probabilities of 0, 1, ..., n - 2 turning points in a random order of n values."""
    # counts[k] = number of orders of the first values with k turning points; insert the next value.
    counts = [2]
    for size in range(3, n + 1):
        new = [0] * (size - 1)
        for k in range(size - 1):
            stay = (k + 1) * counts[k] if k < len(counts) else 0
            one = 2 * counts[k - 1] if 1 <= k <= len(counts) else 0
            two = (size - k - 1) * counts[k - 2] if 2 <= k <= len(counts) + 1 else 0
            new[k] = stay + one + two
        counts = new
    return np.array(counts) / factorial(n)


def runs_distribution(above, below):
    """Exact probabilities of 0, 1, 2, ... runs for the given numbers of values above and below."""
    p = np.zeros(above + below + 1)
    for r in range(2, above + below + 1):
        k = r // 2
        if r % 2 == 0:
            p[r] = 2 * comb(above - 1, k - 1) * comb(below - 1, k - 1)
        else:
            p[r] = comb(above - 1, k) * comb(below - 1, k - 1) + comb(above - 1, k - 1) * comb(below - 1, k)
    return p / comb(above + below, above)


def z_turning(x):
    n = x.shape[-1]
    return (turning_points(x) - 2 * (n - 2) / 3) / np.sqrt((16 * n - 29) / 90)


def z_runs(x):
    r, a, b = runs(x)
    n = a + b
    return (r - 1 - 2 * a * b / n) / np.sqrt(2 * a * b * (2 * a * b - n) / (n**2 * (n - 1)))


def z_trend(x):
    return rank_correlation(x) * np.sqrt(x.shape[-1] - 1)


def p_two_sided(z):
    return 2 * stats.norm.sf(np.abs(z))


# --- simulations ---


def recursion(noise, phi, lag=1):
    x = noise.copy()
    for t in range(lag, x.shape[1]):
        x[:, t] += phi * x[:, t - lag]
    return x


def scenarios(seed=7):
    """Simulated series of length N, REPEATS of each kind, all with noise of standard deviation 1."""
    rng = np.random.default_rng(seed)

    def noise(n=N):
        return rng.normal(size=(REPEATS, n))

    volatile = noise(N + 100)
    for t in range(1, volatile.shape[1]):
        volatile[:, t] *= np.sqrt(0.4 + 0.6 * volatile[:, t - 1] ** 2)
    return {
        "pure noise": noise(),
        "AR(1), φ = 0.3": recursion(noise(N + 100), 0.3)[:, 100:],
        "AR(1), φ = −0.3": recursion(noise(N + 100), -0.3)[:, 100:],
        "only lag 12, φ = 0.4": recursion(noise(N + 240), 0.4, 12)[:, 240:],
        "slope, 1 σ in total": noise() + np.linspace(0, 1, N),
        "step of 1 σ in the middle": noise() + (np.arange(N) >= N // 2),
        "volatile periods": volatile[:, 100:],
    }


def rejections(x, level=0.05):
    """Which of the six tests reject, for each series."""
    squares = (x - x.mean(axis=1, keepdims=True)) ** 2
    return np.stack(
        [
            p_two_sided(z_turning(x)) < level,
            p_two_sided(z_runs(x)) < level,
            p_two_sided(z_trend(x)) < level,
            stats.chi2.sf(ljung_box(x, 5), 5) < level,
            stats.chi2.sf(ljung_box(x, 20), 20) < level,
            stats.chi2.sf(ljung_box(squares, 5), 5) < level,
        ],
        axis=1,
    )


TESTS = [
    "turning\npoints",
    "runs",
    "rank\ntrend",
    "Ljung-Box\n5 lags",
    "Ljung-Box\n20 lags",
    "squares\n5 lags",
]


def fitted_residuals(n=200, seed=3):
    """Residuals of AR(2) models fitted by least squares to series that really are AR(2)."""
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(REPEATS, n + 102))
    for t in range(2, x.shape[1]):
        x[:, t] += 0.5 * x[:, t - 1] - 0.3 * x[:, t - 2]
    x = x[:, 100:]
    y, one, two = x[:, 2:], x[:, 1:-1], x[:, :-2]
    design = np.stack([np.ones_like(y), one, two], axis=2)
    gram = np.einsum("rti,rtj->rij", design, design)
    b = np.linalg.solve(gram, np.einsum("rti,rt->ri", design, y)[..., None])[..., 0]
    return y - np.einsum("rti,ri->rt", design, b)


def draw_ten():
    x, years = FLOW[TEN], YEARS[TEN]
    fig, ax = plt.subplots(figsize=(8.2, 4))
    middle = np.median(x)
    ax.axhline(middle, color=C.gray, lw=1.2, ls="--")
    ax.text(1893.75, middle - 14, f"median {middle:.0f}", color=C.gray, va="top")
    ax.plot(years, x, color=C.blue, lw=1.4)
    turn = np.r_[False, np.diff(x)[1:] * np.diff(x)[:-1] < 0, False]
    ax.plot(years[~turn], x[~turn], "o", color=C.blue, ms=7)
    ax.plot(years[turn], x[turn], "D", color=C.orange, ms=8)
    for year, value in zip(years, x, strict=True):
        dx, dy, ha, va = {
            1897: (-0.13, 0, "right", "center"),
            1899: (0, -28, "center", "top"),
            1902: (0, -28, "center", "top"),
            1903: (0.13, 0, "left", "center"),
        }.get(int(year), (0, 28, "center", "bottom"))
        ax.text(year + dx, value + dy, f"{value:.0f}", ha=ha, va=va, color=C.ink, fontsize=9.5)
    ax.text(1900.6, 1200, "six turning points", color="#b34a12", va="center")
    ax.set(ylabel="flow (10⁸ m³)", ylim=(610, 1350), xlim=(1893.6, 1903.7), xticks=years)
    ax.set_title("The Nile at Aswan, 1894 to 1903")
    save(fig, __file__, "ten")


def draw_null():
    x = FLOW[TEN]
    fig, axes = plt.subplots(1, 3, figsize=(11, 3.6))
    p = turning_point_distribution(10)
    axes[0].bar(range(9), p, color=[C.red if k == turning_points(x) else C.light for k in range(9)])
    axes[0].set(title="Turning points", xlabel="number", ylabel="probability", xticks=range(9))
    p = runs_distribution(5, 5)
    axes[1].bar(range(2, 11), p[2:], color=[C.red if k == runs(x)[0] else C.light for k in range(2, 11)])
    axes[1].set(title="Runs", xlabel="number", xticks=range(2, 11))
    axes[1].annotate(
        "observed", (2, 0.014), (1.7, 0.16), color=C.red, ha="left", arrowprops={"arrowstyle": "->"}
    )
    rng = np.random.default_rng(2)
    r = rank_correlation(rng.permuted(np.tile(x, (200_000, 1)), axis=1))
    # The correlation is 1 - D / 165 with an even number D; each bar collects five of its values.
    axes[2].hist(r, 1 - np.arange(339, -2, -10) / 165, density=True, color=C.light)
    axes[2].axvline(rank_correlation(x), color=C.red)
    axes[2].text(rank_correlation(x) + 0.05, 1.36, "observed", color=C.red, va="center")
    axes[2].set(
        title="Rank correlation with time",
        xlabel="correlation",
        ylabel="density",
        ylim=(0, 1.5),
        xlim=(-1.05, 1.05),
    )
    axes[0].text(turning_points(x), p[0] + 0.32, "observed", color=C.red, ha="center")
    axes[0].set_ylim(0, 0.38)
    for ax in axes:
        ax.grid(axis="x", visible=False)
    fig.tight_layout()
    save(fig, __file__, "null")


def draw_degrees(residuals):
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 3.9), sharey=True)
    grid = np.linspace(0, 30, 400)
    noise = np.random.default_rng(4).normal(size=(REPEATS, 198))
    for ax, x, title in (
        (axes[0], noise, "Pure noise"),
        (axes[1], residuals, "Residuals of a fitted AR(2)"),
    ):
        ax.hist(ljung_box(x, 10), np.arange(0, 31, 1), density=True, color=C.light)
        ax.plot(grid, stats.chi2.pdf(grid, 10), color=C.blue)
        ax.set(title=title, xlabel="Ljung-Box statistic, 10 lags", xlim=(0, 30))
    axes[1].plot(grid, stats.chi2.pdf(grid, 8), color=C.orange)
    axes[0].text(14.3, 0.07, "chi-square, 10 df", color=C.blue)
    axes[1].text(14.3, 0.07, "10 df", color=C.blue)
    axes[1].text(8.4, 0.108, "8 df", color="#b34a12")
    axes[0].set_ylabel("density")
    fig.tight_layout()
    save(fig, __file__, "degrees")


def draw_power(table):
    ramp = LinearSegmentedColormap.from_list("power", ["#ffffff", "#9dc8f7", "#257de0"])
    names, values = list(table), 100 * np.array(list(table.values()))
    fig, ax = plt.subplots(figsize=(9.6, 4.5))
    ax.imshow(values, cmap=ramp, vmin=5, vmax=100, aspect="auto")
    for i, row in enumerate(values):
        for j, v in enumerate(row):
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", color="white" if v > 70 else C.ink)
    ax.set_xticks(range(len(TESTS)), TESTS)
    ax.set_yticks(range(len(names)), names)
    ax.xaxis.tick_top()
    ax.tick_params(length=0, colors=C.ink)
    ax.grid(False)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_title("Rejections in percent of 10,000 series of length 100", pad=14)
    fig.tight_layout()
    save(fig, __file__, "power")


def main():
    use_style()
    x = FLOW[TEN]
    print("ten years", dict(zip(YEARS[TEN].tolist(), x.astype(int).tolist(), strict=True)))
    p = turning_point_distribution(10)
    t = turning_points(x)
    print(
        f"turning points {t}, expected {p @ np.arange(9):.3f}, variance {p @ np.arange(9) ** 2 - (p @ np.arange(9)) ** 2:.4f}"
    )
    print("   probabilities", p.round(4), "P(T >= 6)", p[6:].sum())
    r, a, b = runs(x)
    q = runs_distribution(a, b)
    print(
        f"runs {r} with {a} above and {b} below, expected {q @ np.arange(11):.3f}, P(R <= 2) {q[:3].sum():.4f}"
    )
    print("rank correlation", rank_correlation(x))
    shuffled = rank_correlation(np.random.default_rng(5).permuted(np.tile(x, (400_000, 1)), axis=1))
    print("   permutation p", np.mean(np.abs(shuffled) >= abs(rank_correlation(x)) - 1e-9).round(4))
    for unit in (50, 100):
        z = np.round(FLOW / unit)
        print(f"flows rounded to {unit}: turning points {turning_points(z)}, z {z_turning(z):.1f}")
    step = np.where(YEARS < DAM, FLOW - FLOW[YEARS < DAM].mean(), FLOW - FLOW[YEARS >= DAM].mean())
    for name, z in (("100 years", FLOW), ("without the step", step)):
        print(
            f"\n{name}: turning points {turning_points(z)}, z {z_turning(z):.2f}, p {p_two_sided(z_turning(z)):.2f}"
        )
        print(f"   runs {runs(z)}, z {z_runs(z):.2f}, p {p_two_sided(z_runs(z)):.5f}")
        rho = stats.spearmanr(YEARS, z)[0]
        print(
            f"   rank correlation {rho:.3f}, z {rho * np.sqrt(99):.2f}, p {p_two_sided(rho * np.sqrt(99)):.2g}"
        )
        print("   r", autocorrelations(z, 10).round(3))
        for m in (5, 10, 20):
            print(f"   Ljung-Box {m}: {ljung_box(z, m):.2f}, p {stats.chi2.sf(ljung_box(z, m), m):.3g}")
        print(f"   squares, 5 lags: p {stats.chi2.sf(ljung_box((z - z.mean()) ** 2, 5), 5):.3f}")
    print(
        "expected for n = 100:",
        2 * 98 / 3,
        np.sqrt((1600 - 29) / 90),
        51,
        np.sqrt(5000 * 4900 / (100**2 * 99)),
    )

    residuals = fitted_residuals()
    print("\nresiduals of a fitted AR(2): mean Q(10)", ljung_box(residuals, 10).mean().round(2))
    print(
        "   standard deviations of r1..r5 times root n",
        (autocorrelations(residuals, 5).std(axis=0) * np.sqrt(198)).round(2),
    )
    for m in (3, 5, 10, 20):
        q = ljung_box(residuals, m)
        print(
            f"   {m} lags: rejected with {m} df {np.mean(q > stats.chi2.ppf(0.95, m)):.4f}, with {m - 2} df {np.mean(q > stats.chi2.ppf(0.95, m - 2)):.4f}"
        )
    table = {}
    print()
    for name, series in scenarios().items():
        rejected = rejections(series)
        table[name] = rejected.mean(axis=0)
        print(
            f"{name:28}",
            (100 * table[name]).round(1),
            "at least one",
            round(100 * rejected.any(axis=1).mean(), 1),
        )
    draw_ten()
    draw_null()
    draw_degrees(residuals)
    draw_power(table)


if __name__ == "__main__":
    main()
