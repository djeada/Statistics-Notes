"""Numbers and figures for notes/time_series/forecasting.md.

python scripts/time_series/forecasting.py
"""

import sys
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap
from sklearn.ensemble import RandomForestRegressor
from statsmodels.datasets import co2, elnino, macrodata, nile, sunspots
from statsmodels.tsa.holtwinters import ExponentialSmoothing

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up bicycle shop: bicycles sold per quarter in three years.
SHOP = np.array([21, 35, 44, 28, 25, 42, 54, 31, 29, 47, 58, 38], dtype=float)
ALPHA, BETA, GAMMA = 0.4, 0.25, 0.3  # smoothing parameters for the calculation by hand
NILE = nile.load_pandas().data["volume"].to_numpy(float)


# --- the methods ---


def rules(y, season, steps):
    """The forecasts that need no parameters."""
    h = np.arange(steps)
    last = y[len(y) - season + h % season]
    rise = np.mean(y[season:] - y[:-season])
    return {
        "mean": np.full(steps, y.mean()),
        "last value": np.full(steps, y[-1]),
        "last season": last,
        "drift": last + (h // season + 1) * rise,
    }


def holt_winters(y, alpha, beta, gamma, level, slope, seasons, phi=1.0):
    """Error-correction form: every state moves by a share of the surprise.

    Returns one row (forecast, error, level, slope, new seasonal value) for each value of y.
    """
    seasons, rows = list(seasons), []
    for t, value in enumerate(y):
        i = t % len(seasons)
        guess = level + phi * slope + seasons[i]
        e = value - guess
        level, slope = level + phi * slope + alpha * e, phi * slope + alpha * beta * e
        seasons[i] += gamma * e
        rows.append((guess, e, level, slope, seasons[i]))
    return np.array(rows), seasons


def extend(level, slope, seasons, start, steps, phi=1.0):
    """Forecasts 1..steps ahead; start is the position of the next value in the season."""
    h = np.arange(1, steps + 1)
    return level + slope * np.cumsum(phi**h) + np.array(seasons)[(start + h - 1) % len(seasons)]


def first_states(y, season):
    """Level, slope and season at the end of the first year, from the first two years."""
    one, two = y[:season].mean(), y[season : 2 * season].mean()
    slope = (two - one) / season
    line = one + slope * (np.arange(season) - (season - 1) / 2)
    return line[-1], slope, y[:season] - line


def ses_errors(y, alpha):
    level, errors = y[0], []
    for value in y[1:]:
        errors.append(value - level)
        level += alpha * errors[-1]
    return np.array(errors)


# --- the comparison on real series ---


def real_series():
    """Name: (values, length of the season, steps ahead)."""
    economy = macrodata.load_pandas().data
    monthly = co2.load_pandas().data["co2"].resample("MS").mean()["1965":]
    sea = elnino.load_pandas().data.drop(columns="YEAR").to_numpy(float).ravel()
    spots = sunspots.load_pandas().data["SUNACTIVITY"].to_numpy(float)
    return {
        "CO₂, monthly": (monthly.to_numpy(), 12, 12),
        "sea temperature, monthly": (sea, 12, 12),
        "unemployment, quarterly": (economy["unemp"].to_numpy(float), 1, 8),
        "interest rate, quarterly": (economy["tbilrate"].to_numpy(float), 1, 8),
        "log GDP, quarterly": (np.log(economy["realgdp"].to_numpy(float)), 1, 8),
        "log prices, quarterly": (np.log(economy["cpi"].to_numpy(float)), 1, 8),
        "Nile, yearly": (NILE, 1, 5),
        "sunspots, yearly": (spots, 1, 5),
    }


def smoothing(y, season, steps, origins, slope=False, damped=False):
    """Parameters and first states from the values before the first origin; then only updates."""
    train = y[: origins[0]]
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        found = ExponentialSmoothing(
            train,
            trend="add" if slope else None,
            damped_trend=damped,
            seasonal="add" if season > 1 else None,
            seasonal_periods=season if season > 1 else None,
            initialization_method="estimated",
        ).fit()
    p = found.params
    phi = p["damping_trend"] if damped else 1.0
    level, b = p["initial_level"], p["initial_trend"] if slope else 0.0
    seasons = p["initial_seasons"] if season > 1 else [0.0]
    parameters = (
        p["smoothing_level"],
        p["smoothing_trend"] if slope else 0.0,
        p["smoothing_seasonal"] if season > 1 else 0.0,
    )
    out, done = [], 0
    for origin in origins:
        rows, seasons = holt_winters(
            y[done:origin], *parameters, level, b, np.roll(seasons, -(done % season)), phi
        )
        level, b = rows[-1][2:4]
        seasons, done = np.roll(seasons, done % season), origin
        out.append(extend(level, b, seasons, origin % season, steps, phi))
    return np.array(out)


def windows(x, lags):
    """Rows of `lags` successive values, and the value that follows each row."""
    return np.lib.stride_tricks.sliding_window_view(x, lags)[:-1], x[lags:]


def step_by_step(state, predict, steps):
    """Forecast one step, append it to the lags, forecast the next one."""
    lags = state.shape[1]
    for _ in range(steps):
        state = np.column_stack([state, predict(state[:, -lags:])])
    return state[:, -steps:]


def autoregression(train, lags):
    """Least squares with 0 to `lags` lags, chosen by AIC; returns a function of the last values."""
    rows, target = windows(train, lags)
    best = (np.inf, 0, None)
    for p in range(lags + 1):
        design = np.column_stack([np.ones(len(target)), rows[:, lags - p :]])
        b = np.linalg.lstsq(design, target, rcond=None)[0]
        aic = len(target) * np.log(np.mean((target - design @ b) ** 2)) + 2 * (p + 2)
        if aic < best[0]:
            best = (aic, p, b)
    _, p, b = best
    return lambda state: b[0] + state[:, lags - p :] @ b[1:]


def forest(train, lags):
    rows, target = windows(train, lags)
    model = RandomForestRegressor(100, min_samples_leaf=3, max_features=0.5, random_state=0)
    return model.fit(rows, target).predict


def compare(y, season, steps):
    """Forecasts of all methods from every origin in the last 40% of the series."""
    n, first = len(y), int(0.6 * len(y))
    origins = range(first, n - steps + 1)
    simple = [rules(y[:o], season, steps) for o in origins]
    out = {name: np.array([s[name] for s in simple]) for name in simple[0]}
    out["level"] = smoothing(y, season, steps, origins)
    out["with slope"] = smoothing(y, season, steps, origins, slope=True)
    out["damped slope"] = smoothing(y, season, steps, origins, slope=True, damped=True)
    lags = 25 if season > 1 else 12
    change = np.diff(y)
    state = np.array([change[o - 1 - lags : o - 1] for o in origins])
    last = np.array([[y[o - 1]] for o in origins])
    for name, learn in (("autoregression", autoregression), ("forest", forest)):
        changes = step_by_step(state, learn(change[: first - 1], lags), steps)
        out[name] = last + np.cumsum(changes, axis=1)
    levels = np.array([y[o - lags : o] for o in origins])
    out["forest on levels"] = step_by_step(levels, forest(y[:first], lags), steps)
    out["average"] = (out["drift"] + out["damped slope"] + out["autoregression"] + out["forest"]) / 4
    truth = np.array([y[o : o + steps] for o in origins])
    scale = np.mean(np.abs(y[season:first] - y[: first - season]))
    return out, truth, scale


def scaled_errors():
    table, details = {}, {}
    for name, (y, season, steps) in real_series().items():
        out, truth, scale = compare(y, season, steps)
        table[name] = {m: float(np.mean(np.abs(f - truth)) / scale) for m, f in out.items()}
        details[name] = (out, truth, scale)
    return table, details


# --- a simulated case with a threshold and an interaction ---


def ice_cream(days, rng):
    """Simulated demand: heat counts only above 20 degrees, and twice as much on weekends."""
    temperature = 15 + 10 * np.sin(2 * np.pi * np.arange(days) / 365) + rng.normal(0, 4, days)
    weekend = np.arange(days) % 7 >= 5
    heat = 5 * np.maximum(temperature - 20, 0)
    demand = 60 + 15 * weekend + heat * (1 + weekend) + rng.normal(0, 10, days)
    return np.column_stack([temperature, weekend]), demand


def learning_curve(sizes=(15, 30, 60, 120, 365, 1460), repeats=20, seed=6):
    """RMSE on a later year for a linear regression and a forest, by number of training days.

    The training days are picked at random from four years, so that they come from all seasons.
    """
    result = np.zeros((repeats, len(sizes), 2))
    for r in range(repeats):
        rng = np.random.default_rng([seed, r])
        x, y = ice_cream(1460 + 365, rng)
        order, test = rng.permutation(1460), slice(1460, None)
        for j, size in enumerate(sizes):
            train = order[:size]
            design = np.column_stack([np.ones(len(y)), x])
            b = np.linalg.lstsq(design[train], y[train], rcond=None)[0]
            model = RandomForestRegressor(40, min_samples_leaf=3, random_state=0)
            tree = model.fit(x[train], y[train]).predict(x[test])
            for k, guess in enumerate((design[test] @ b, tree)):
                result[r, j, k] = np.sqrt(np.mean((y[test] - guess) ** 2))
    return np.array(sizes), result.mean(axis=0)


# --- figures ---


def quarters(ax, first, last):
    ax.set_xticks(range(first, last + 1, 4), [f"year {k // 4 + 1}" for k in range(first, last + 1, 4)])


def draw_rules():
    found = rules(SHOP, 4, 4)
    ahead = np.arange(12, 16)
    fig, ax = plt.subplots(figsize=(8.8, 4.3))
    ax.plot(range(12), SHOP, "o-", color=C.blue, ms=5)
    ax.axvline(11.5, color=C.ink, lw=1, ls="--")
    straight = SHOP[-1] + np.arange(1, 5) * (SHOP[-1] - SHOP[0]) / 11
    for name, values, color, at in (
        ("mean", found["mean"], C.gray, 34.2),
        ("drift", straight, C.aqua, 45.5),
        ("last season", found["last season"], C.violet, 30.5),
        ("last season + rise", found["drift"], C.orange, 65.5),
    ):
        ax.plot(ahead, values, "o-", color=color, ms=4, lw=1.6)
        x = {"last season": 12.35, "last season + rise": 14.15}.get(name, 15.3)
        ax.text(x, at, name, color="#b34a12" if color == C.orange else color, va="center")
    ax.set(ylabel="bicycles per quarter", ylim=(15, 70), xlim=(-0.4, 17.4))
    quarters(ax, 0, 12)
    save(fig, __file__, "rules")


def draw_ses():
    years = 1871 + np.arange(100)
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.1), width_ratios=(1.5, 1))
    ax = axes[0]
    ax.plot(years, NILE, "o", color=C.light, ms=4)
    best = best_alpha()
    for alpha, color in ((0.9, C.aqua), (0.02, C.violet), (best, C.orange)):
        guess = NILE[1:] - ses_errors(NILE, alpha)
        ax.plot(years[1:], guess, color=color, lw=2.2 if alpha == best else 1.3)
    ax.text(1903, 1230, "α = 0.02", color=C.violet)
    ax.text(1927, 1080, f"α = {best:.2f}", color="#b34a12")
    ax.text(1916.5, 478, "α = 0.9", color=C.aqua)
    ax.set(title="Forecast for the next year", ylabel="flow (10⁸ m³)", ylim=(430, 1400))
    ax = axes[1]
    grid = np.linspace(0.01, 1, 100)
    ax.plot(grid, [np.sqrt(np.mean(ses_errors(NILE, a) ** 2)) for a in grid], color=C.blue)
    ax.plot(best, np.sqrt(np.mean(ses_errors(NILE, best) ** 2)), "o", color=C.orange)
    ax.set(title="Size of the errors", xlabel="α", ylabel="RMSE", ylim=(130, 240))
    ax.text(0.9, 176, "last value", color=C.gray, ha="right")
    ax.text(0.09, 225, "nearly the\nfirst value", color=C.gray, va="center")
    fig.tight_layout()
    save(fig, __file__, "ses")


def draw_holt_winters():
    rows, seasons = holt_winters(SHOP[4:], ALPHA, BETA, GAMMA, *first_states(SHOP, 4))
    ahead = extend(rows[-1][2], rows[-1][3], seasons, 0, 4)
    level = first_states(SHOP, 4)[0]
    fig, ax = plt.subplots(figsize=(8.8, 4.3))
    ax.plot(range(12), SHOP, "o-", color=C.blue, ms=5)
    ax.plot(range(4, 12), rows[:, 0], "D", color=C.orange, ms=5)
    ax.plot(range(12, 16), ahead, "D--", color=C.orange, ms=5, lw=1.4)
    ax.plot(range(3, 12), [level, *rows[:, 2]], color=C.gray, lw=1.6)
    ax.plot([11, 15], [rows[-1][2], rows[-1][2] + 4 * rows[-1][3]], color=C.gray, lw=1.6, ls=":")
    for t in range(4, 12):
        ax.plot([t, t], [rows[t - 4, 0], SHOP[t]], color=C.red, lw=1.4)
    ax.axvline(11.5, color=C.ink, lw=1, ls="--")
    ax.text(5.15, 55.5, "forecast one\nquarter before", color="#b34a12", ha="right", va="center", fontsize=10)
    ax.text(10.25, 57.5, "sold", color=C.blue)
    ax.text(7.55, 44.4, "level", color=C.gray)
    ax.text(14.25, 65, "forecast", color="#b34a12")
    ax.set(ylabel="bicycles per quarter", ylim=(15, 70), xlim=(-0.4, 16))
    quarters(ax, 0, 12)
    save(fig, __file__, "holt_winters")


LABELS = {
    "mean": "mean",
    "last value": "last\nvalue",
    "last season": "last\nseason",
    "drift": "drift",
    "level": "SES",
    "with slope": "Holt",
    "damped slope": "Holt,\ndamped",
    "autoregression": "auto-\nregression",
    "forest": "random\nforest",
    "average": "average\nof four",
}


def draw_comparison(table):
    values = np.array([[row[m] for m in LABELS] for row in table.values()])
    ratio = values / values.min(axis=1, keepdims=True)
    ramp = LinearSegmentedColormap.from_list("worse", ["#257de0", "#cfe4fb", "#ffffff"])
    fig, ax = plt.subplots(figsize=(11, 4.7))
    ax.imshow(np.log(np.minimum(ratio, 3)), cmap=ramp, aspect="auto")
    for i, j in np.ndindex(values.shape):
        text = f"{values[i, j]:.0f}" if values[i, j] > 10 else f"{values[i, j]:.2f}"
        color = "white" if ratio[i, j] < 1.12 else C.ink
        ax.text(j, i, text, ha="center", va="center", color=color, fontsize=10.5)
    ax.set_xticks(range(len(LABELS)), LABELS.values())
    ax.set_yticks(range(len(table)), table)
    ax.xaxis.tick_top()
    ax.tick_params(length=0, colors=C.ink)
    ax.grid(False)
    for side in ax.spines.values():
        side.set_visible(False)
    ax.axvline(3.5, color="white", lw=5)
    ax.axvline(6.5, color="white", lw=5)
    ax.axvline(8.5, color="white", lw=5)
    fig.tight_layout()
    save(fig, __file__, "comparison")


def draw_machine(details, sizes, errors):
    out, _, _ = details["CO₂, monthly"]
    y = real_series()["CO₂, monthly"][0]
    first, year = int(0.6 * len(y)), 1965 + np.arange(len(y)) / 12
    row = 96  # an origin eight years after the end of the training data
    ahead = year[first + row : first + row + 12]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    ax = axes[0]
    ax.plot(year[: first + row], y[: first + row], color=C.blue, lw=1.1)
    ax.plot(ahead, out["forest on levels"][row], color=C.red, lw=2.4)
    ax.plot(ahead, out["forest"][row], color=C.orange, lw=2.4)
    ax.axvline(year[first], color=C.ink, lw=1, ls="--")
    ax.text(year[first] - 0.4, 321, "training data", color=C.ink, ha="right")
    ax.text(1999.6, 340.5, "forest\non levels", color=C.red, ha="right", va="center")
    ax.text(1999.6, 368, "forest on changes", color="#b34a12", ha="right", va="center")
    ax.set(title="CO₂: averages of old values", ylabel="ppm", xlim=(1965, 2001), ylim=(315, 372))
    ax = axes[1]
    for k, (color, label, at) in enumerate(
        ((C.gray, "linear regression", (420, 18.3)), (C.orange, "forest", (420, 12.6)))
    ):
        ax.plot(sizes, errors[:, k], "o-", color=color, ms=5)
        ax.text(*at, label, color="#b34a12" if color == C.orange else color)
    ax.axhline(10, color=C.ink, lw=1, ls="--")
    ax.text(31, 10.4, "noise that nobody can predict", color=C.ink, fontsize=9.5)
    ax.set_xscale("log")
    ax.set_xticks(sizes, [str(s) for s in sizes])
    ax.minorticks_off()
    ax.set(title="Simulated ice cream", xlabel="training days", ylabel="RMSE in the next year", ylim=(9, 26))
    fig.tight_layout()
    save(fig, __file__, "machine")


def best_alpha():
    grid = np.arange(1, 101) / 100
    return grid[np.argmin([np.sum(ses_errors(NILE, a) ** 2) for a in grid])]


def main():
    use_style()
    found = rules(SHOP, 4, 4)
    print("rules", {k: v.round(2).tolist() for k, v in found.items()})
    print("drift without season", (SHOP[-1] + np.arange(1, 5) * (SHOP[-1] - SHOP[0]) / 11).round(1))
    states = first_states(SHOP, 4)
    print("first states", states)
    rows, seasons = holt_winters(SHOP[4:], ALPHA, BETA, GAMMA, *states)
    print("t, y, forecast, error, level, slope, season")
    for t, (value, row) in enumerate(zip(SHOP[4:], rows, strict=True), 5):
        print(t, value, row.round(2))
    print("next year", extend(rows[-1][2], rows[-1][3], seasons, 0, 4).round(1), np.round(seasons, 2))
    best = best_alpha()
    print("Nile: best alpha", best, end=" ")
    print({a: round(float(np.sqrt(np.mean(ses_errors(NILE, a) ** 2))), 1) for a in (0.02, best, 0.9, 1.0)})
    print("log scale", np.exp(4.6), np.exp(4.6 + 0.3**2 / 2))
    table, details = scaled_errors()
    for name, row in table.items():
        print(f"{name:26}", {k: round(v, 2) for k, v in row.items()})
    for name, (out, truth, scale) in details.items():
        members = np.stack([out[m] - truth for m in ("drift", "damped slope", "autoregression", "forest")])
        rho = np.corrcoef(members.reshape(4, -1))[np.triu_indices(4, 1)].mean()
        single = np.abs(members).mean() / scale
        print(f"{name:26} origins {len(truth)}, members on average {single:.2f}, error correlation {rho:.2f}")
    sizes, errors = learning_curve()
    print("ice cream", dict(zip(sizes.tolist(), errors.round(1).tolist(), strict=True)))
    draw_rules()
    draw_ses()
    draw_holt_winters()
    draw_comparison(table)
    draw_machine(details, sizes, errors)


if __name__ == "__main__":
    main()
