"""Numbers and figures for notes/time_series/multivariate_time_series.md.

python scripts/time_series/multivariate_time_series.py

Real data from statsmodels: macrodata (US, 1959-2009) and interest_inflation (Germany, 1972-1998).
"""

import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import statsmodels.api as sm
from scipy import stats
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.vector_ar.vecm import VECM, select_coint_rank

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Two towns: share of the price gap that each price closes per day (made up).
LOADING = np.array([-0.2, 0.1])


def us_data():
    """Growth of real GDP in percent and change of the unemployment rate in points, 202 quarters."""
    data = sm.datasets.macrodata.load_pandas().data
    return np.column_stack([100 * np.diff(np.log(data["realgdp"])), np.diff(data["unemp"])])


def fit_var(y, p=1):
    """Least squares for each equation. Returns intercepts, matrices A_1..A_p, residuals, regressors."""
    n, k = y.shape
    rows = np.column_stack([np.ones(n - p)] + [y[p - j : n - j] for j in range(1, p + 1)])
    coef = np.linalg.lstsq(rows, y[p:], rcond=None)[0]
    matrices = [coef[1 + k * j : 1 + k * (j + 1)].T for j in range(p)]
    return coef[0], matrices, y[p:] - rows @ coef, rows


def forecast(c, a, last, steps):
    """Forecasts of a VAR(1) from the last observation."""
    out = [np.asarray(last, float)]
    for _ in range(steps):
        out.append(c + a @ out[-1])
    return np.array(out[1:])


def granger(y, effect, cause):
    """F test in a VAR(1) equation: does the last value of `cause` help to predict `effect`?"""
    rows = np.column_stack([np.ones(len(y) - 1), y[:-1]])
    target = y[1:, effect]

    def sse(columns):
        e = target - columns @ np.linalg.lstsq(columns, target, rcond=None)[0]
        return e @ e

    small, large = sse(np.delete(rows, 1 + cause, axis=1)), sse(rows)
    df = len(target) - rows.shape[1]
    f = (small - large) / (large / df)
    return f, stats.f.sf(f, 1, df), small, large


def shock_path(a, start, steps):
    """Response to a shock `start` after 0, 1, ... steps: A^h times the shock."""
    out = [np.asarray(start, float)]
    for _ in range(steps):
        out.append(a @ out[-1])
    return np.array(out)


def river(days=200, seed=4, random_sales=False):
    """Made-up town: rain in mm, umbrellas sold on the same day, river level in cm one day later.

    With random_sales, somebody gives umbrellas away on days chosen without regard to the rain."""
    rng = np.random.default_rng(seed)
    rain = rng.gamma(0.5, 10, days + 50)
    sold = 30 + 2 * rain + rng.normal(0, 8, days + 50)
    if random_sales:
        sold = rng.permutation(sold)
    level = np.full(days + 50, 100.0)
    for t in range(1, days + 50):
        level[t] = 40 + 0.6 * level[t - 1] + 1.5 * rain[t - 1] + rng.normal(0, 6)
    return rain[50:], sold[50:], level[50:]


def rain_known(repeats=2000):
    """Share of simulated towns in which umbrellas still seem to predict the river, given the rain."""
    found = 0
    for seed in range(repeats):
        rain, sold, level = river(seed=1000 + seed)
        found += granger(np.column_stack([level, sold, rain]), 0, 1)[1] < 0.05
    return found / repeats


def two_towns(loading, days=250, seed=16):
    """Two prices with the same shocks; the loading says how each reacts to the gap of the day before."""
    shocks = np.random.default_rng(seed).normal(size=(days, 2))
    price = np.full((days, 2), 100.0)
    for t in range(1, days):
        price[t] = price[t - 1] + loading * (price[t - 1, 0] - price[t - 1, 1]) + shocks[t]
    return price


def residual_unit_root(repeats=20_000, n=200, seed=12):
    """Dickey-Fuller t statistics: of a random walk, and of residuals of one random walk regressed on another."""
    rng = np.random.default_rng(seed)
    x, y = rng.normal(size=(2, repeats, n)).cumsum(axis=2)
    x -= x.mean(axis=1, keepdims=True)
    y -= y.mean(axis=1, keepdims=True)
    e = y - np.sum(x * y, axis=1, keepdims=True) / np.sum(x * x, axis=1, keepdims=True) * x

    def statistic(series):
        before, change = series[:, :-1], np.diff(series, axis=1)
        before = before - before.mean(axis=1, keepdims=True)
        change = change - change.mean(axis=1, keepdims=True)
        sxx = np.sum(before**2, axis=1)
        b = np.sum(before * change, axis=1) / sxx
        r = change - b[:, None] * before
        return b / np.sqrt(np.sum(r**2, axis=1) / (n - 3) / sxx)

    return statistic(y), statistic(e)


def german_data():
    """Long-term interest rate and inflation (quarterly, times four), percent per year."""
    data = sm.datasets.interest_inflation.load_pandas().data
    time = data["year"].to_numpy() + (data["quarter"].to_numpy() - 1) / 4
    return time, np.column_stack([100 * data["R"], 400 * data["Dp"]])


def german_model():
    """Error correction model with three lagged changes and quarterly dummies, and the Johansen trace test."""
    _, y = german_data()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", np.exceptions.ComplexWarning)
        rank = select_coint_rank(y, det_order=0, k_ar_diff=3)
    return VECM(y, k_ar_diff=3, coint_rank=1, deterministic="ci", seasons=4).fit(), rank


def backtest(first=80, horizon=4):
    """RMSE one step ahead for (growth, change), and of the summed change after `horizon` quarters."""
    y = us_data()
    var, alone = [], []
    for n in range(first, len(y) - horizon + 1):
        c, (a,), _, _ = fit_var(y[:n])
        var.append(forecast(c, a, y[n - 1], horizon) - y[n : n + horizon])
        single = [AutoReg(y[:n, j], 1).fit().forecast(horizon) for j in range(2)]
        alone.append(np.column_stack(single) - y[n : n + horizon])
    out = {}
    for name, e in (("VAR", np.array(var)), ("alone", np.array(alone))):
        out[name] = np.sqrt(
            [np.mean(e[:, 0, 0] ** 2), np.mean(e[:, 0, 1] ** 2), np.mean(e[:, :, 1].sum(1) ** 2)]
        )
    return out, len(var)


def figure_shock(a, together):
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.1))
    steps = np.arange(9)
    both = np.cumsum(shock_path(a, [1, together], 8), axis=0)
    only = np.cumsum(shock_path(a, [1, 0], 8), axis=0)
    for ax, j, title in ((axes[0], 0, "Output, percent"), (axes[1], 1, "Unemployment rate, points")):
        ax.plot(steps, both[:, j], "o-", color=C.blue, ms=5)
        ax.plot(steps, only[:, j], "o-", color=C.orange, ms=5)
        ax.axhline(0, color=C.gray, lw=0.8)
        ax.set(title=title, xlabel="quarters after the surprise", xticks=steps)
    axes[0].set_ylim(0, 1.95)
    axes[1].set_ylim(-0.75, 0.05)
    axes[0].text(8, 1.72, "unemployment falls at the same time", color=C.blue, ha="right")
    axes[0].text(8, 1.17, "output alone", color=C.orange, ha="right")
    axes[1].text(8, -0.42, "unemployment falls at the same time", color=C.blue, ha="right", va="top")
    axes[1].text(8, -0.2, "output alone", color=C.orange, ha="right", va="bottom")
    fig.tight_layout()
    save(fig, __file__, "shock")


def figure_river():
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.1), sharex=True, sharey=True)
    for ax, random, title in zip(
        axes, (False, True), ("As it happened", "Umbrellas given away at random"), strict=True
    ):
        _, sold, level = river(random_sales=random)
        x, y = sold[:-1], level[1:]
        ax.plot(x, y, "o", color=C.blue, ms=4, alpha=0.6, mew=0)
        b, a = np.polyfit(x, y, 1)
        grid = np.array([x.min(), x.max()])
        ax.plot(grid, a + b * grid, color=C.orange)
        ax.set(title=title, xlabel="umbrellas yesterday")
    axes[0].set_ylabel("river level today, cm")
    fig.tight_layout()
    save(fig, __file__, "river")


def figure_towns():
    fig, axes = plt.subplots(2, 2, figsize=(10.4, 5.4), sharex=True, sharey="row", height_ratios=(1.5, 1))
    for column, loading, title in (
        (0, np.zeros(2), "No trade between the towns"),
        (1, LOADING, "Trade: gaps are closed"),
    ):
        price = two_towns(loading)
        axes[0, column].plot(price[:, 0], color=C.blue, lw=1.5)
        axes[0, column].plot(price[:, 1], color=C.orange, lw=1.5)
        axes[0, column].set(title=title)
        axes[1, column].plot(price[:, 0] - price[:, 1], color=C.violet, lw=1.3)
        axes[1, column].axhline(0, color=C.gray, lw=0.8)
        axes[1, column].set(xlabel="day")
    axes[0, 0].set_ylabel("price")
    axes[1, 0].set_ylabel("gap A − B")
    price = two_towns(np.zeros(2))
    axes[0, 0].text(252, price[-1, 0], "A", color=C.blue, va="center")
    axes[0, 0].text(252, price[-1, 1], "B", color=C.orange, va="center")
    fig.tight_layout()
    save(fig, __file__, "towns")


def figure_germany():
    time, y = german_data()
    year = np.convolve(y[:, 1], np.ones(4) / 4, mode="valid")  # sum of four quarterly changes
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(time, y[:, 0], color=C.blue)
    ax.plot(time[3:], year, color=C.orange)
    ax.fill_between(time[3:], year, y[3:, 0], color=C.light, alpha=0.4, lw=0)
    ax.text(1983.6, 10, "long-term interest rate", color=C.blue)
    ax.text(1984.8, 0.7, "inflation over four quarters", color=C.orange)
    ax.text(1986.6, 4.5, "gap", color=C.gray, ha="center")
    ax.set(ylabel="percent per year", ylim=(-0.5, 12))
    save(fig, __file__, "germany")


def main():
    use_style()
    y = us_data()
    c, (a,), e, rows = fit_var(y)
    n = len(e)
    sigma = e.T @ e / (n - 3)
    print("VAR(1):", n, "quarters\n c", c.round(3), "\n A", a.round(3).tolist())
    print(" innovation SD", np.sqrt(np.diag(sigma)).round(3), "corr", np.corrcoef(e.T)[0, 1].round(3))
    se = np.sqrt(np.outer(np.diag(np.linalg.inv(rows.T @ rows)), np.diag(sigma)))
    print(" standard errors (columns: equations)", se.round(3).tolist())
    print(" last", y[-1].round(3), "forecasts", forecast(c, a, y[-1], 5).round(3).tolist())
    print(" eigenvalues", np.linalg.eigvals(a).round(4), "trace", np.trace(a), "det", np.linalg.det(a))
    print(" mean", np.linalg.solve(np.eye(2) - a, c).round(3), "sample", y.mean(axis=0).round(3))
    together = sigma[0, 1] / sigma[0, 0]
    print(" unemployment surprise that comes with one point of growth:", round(together, 3))
    for start in ([1, together], [1, 0]):
        total = np.linalg.solve(np.eye(2) - a, start)
        print(" shock", start, "path", shock_path(a, start, 3).round(3).tolist(), "total", total.round(3))
    for effect, cause, name in ((0, 1, "unemployment -> growth"), (1, 0, "growth -> unemployment")):
        print(name, "F {:.2f}, p {:.4f}, SSE {:.3f} and {:.3f}".format(*granger(y, effect, cause)))
    print("backtest: growth 1, change 1, change over 4 quarters", backtest())

    rain, sold, level = river()
    system = np.column_stack([level, sold])
    print("umbrellas -> river: F {:.1f}, p {:.2g}".format(*granger(system, 0, 1)[:2]))
    print("river -> umbrellas: F {:.2f}, p {:.2f}".format(*granger(system, 1, 0)[:2]))
    print("with rain: F {:.2f}, p {:.2f}".format(*granger(np.column_stack([system, rain]), 0, 1)[:2]))
    print("   share of 2,000 towns with p < 0.05:", rain_known())
    _, sold, level = river(random_sales=True)
    print("random sales: F {:.2f}, p {:.2f}".format(*granger(np.column_stack([level, sold]), 0, 1)[:2]))
    price = two_towns(LOADING)
    gap = price[:, 0] - price[:, 1]
    print(
        "towns: gap SD",
        gap.std(),
        "largest",
        np.abs(gap).max(),
        "loose gap",
        np.abs(np.diff(two_towns(np.zeros(2)))).max(),
    )
    single, residual = residual_unit_root()
    for cut in (-2.88, -3.37):
        print(
            f"below {cut}: random walk {np.mean(single < cut):.3f}, residuals {np.mean(residual < cut):.3f}"
        )

    fit, rank = german_model()
    print(
        "Germany: beta",
        fit.beta.ravel().round(3),
        "SE",
        fit.stderr_beta.ravel().round(3),
        "const",
        fit.const_coint,
    )
    print(" alpha", fit.alpha.ravel().round(3), "t", fit.tvalues_alpha.ravel().round(2))

    print(" trace", rank.test_stats.round(2), rank.crit_vals)
    figure_shock(a, together)
    figure_river()
    figure_towns()
    figure_germany()


if __name__ == "__main__":
    main()
