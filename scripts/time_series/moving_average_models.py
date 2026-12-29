"""Numbers and figures for notes/time_series/moving_average_models.md.

python scripts/time_series/moving_average_models.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import lfilter
from statsmodels.datasets import nile
from statsmodels.tsa.arima.model import ARIMA

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up brook: level 10 plus today's rain (as deviation from its mean) plus half of yesterday's.
LEVEL, THETA = 10.0, 0.5
RAIN = np.array([2, -1, 0, 1, -1])


def moving_average(w, theta, mean=0.0):
    """mean + w_t + theta_1 w_(t-1) + ..., with no noise before the first value."""
    return mean + lfilter(np.r_[1, theta], [1], w)


def acovf(theta, lags, noise=1.0):
    """Autocovariances of an MA(q): products of the weights that share a day."""
    weights = np.r_[1, theta]
    return np.array(
        [noise * np.sum(weights[: max(len(weights) - h, 0)] * weights[h:]) for h in range(lags + 1)]
    )


def rho1(theta):
    return theta / (1 + theta**2)


def theta_from_rho(r):
    """The solution of rho_1 = theta / (1 + theta^2) between -1 and 1."""
    return (1 - np.sqrt(1 - 4 * r**2)) / (2 * r)


def noise_from_data(x, theta, mean=0.0):
    """w_t = x_t - mean - theta w_(t-1), starting with w_0 = 0; works along the last axis."""
    return lfilter([1], [1, theta], np.asarray(x) - mean)


def squares(x, theta):
    return np.sum(noise_from_data(x, theta) ** 2, axis=-1)


def lag_one(x):
    z = x - x.mean(axis=-1, keepdims=True)
    return np.sum(z[..., :-1] * z[..., 1:], axis=-1) / np.sum(z**2, axis=-1)


def nile_changes():
    return np.diff(nile.load_pandas().data["volume"].to_numpy())


def compare_estimators(theta=-0.73, n=99, repeats=4000, seed=5):
    """Estimates from r_1 (where they exist) and from the least sum of squares."""
    w = np.random.default_rng(seed).normal(size=(repeats, n + 1))
    x = w[:, 1:] + theta * w[:, :-1]
    r = lag_one(x)
    usable = np.abs(r) < 0.5
    grid = np.arange(-0.99, 0.995, 0.01)
    totals = np.array([squares(x, value) for value in grid])
    return theta_from_rho(r[usable]), usable.mean(), grid[np.argmin(totals, axis=0)]


def draw_overlap():
    theta = (0.7, -0.35)
    weights = np.r_[1, theta]
    fig, axes = plt.subplots(1, 3, figsize=(10.6, 3.2))
    for ax, h in zip(axes, (1, 2, 3), strict=True):
        for row, (first, name) in enumerate(((0, "$X_t$"), (h, f"$X_{{t+{h}}}$"))):
            y = 1.3 * (1 - row)
            for j, weight in enumerate(weights):
                day = first - j
                shared = day <= 0 and day >= h - 2
                ax.add_patch(
                    plt.Rectangle(
                        (day - 0.46, y - 0.38), 0.92, 0.76, color="#9dc8f7" if shared else "#ececec", lw=0
                    )
                )
                ax.text(day, y, f"{weight:g}", ha="center", va="center", color=C.ink)
            ax.text(-3.0, y, name, ha="right", va="center", color=C.gray)
        value = acovf(theta, 3)[h]
        ax.set(
            title=f"Lag {h}: covariance {value:.3g}",
            xlim=(-3.9, 3.6),
            ylim=(-0.75, 1.9),
            yticks=[],
            xticks=range(-2, h + 1),
        )
        ax.set_xticklabels([f"$w_{{t{k:+d}}}$" if k else "$w_t$" for k in range(-2, h + 1)], fontsize=11)
        ax.grid(False)
        ax.tick_params(length=0)
        for side in ax.spines.values():
            side.set_visible(False)
    fig.tight_layout()
    save(fig, __file__, "overlap")


def draw_limit():
    theta = np.linspace(-4, 4, 600)
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    ax.axhline(0, color="#9a9a9a", lw=1)
    for y in (0.5, -0.5):
        ax.axhline(y, color=C.red, ls="--", lw=1.2)
    ax.plot(theta, rho1(theta), color=C.blue)
    ax.plot([-4, 2], [0.4, 0.4], color=C.gray, lw=1, ls=":")
    for value in (0.5, 2):
        ax.plot([value, value], [-0.62, 0.4], color=C.gray, lw=1, ls=":")
        ax.plot(value, 0.4, "o", color=C.orange)
    ax.text(-3.9, 0.53, "limit 0.5", color=C.red)
    ax.text(2.2, 0.41, r"$\theta=0.5$ and $\theta=2$", color="#b34a12")
    ax.set(
        title="Correlation of neighbors in an MA(1)",
        xlabel=r"$\theta$",
        ylabel=r"$\rho(1)$",
        ylim=(-0.62, 0.65),
        xlim=(-4, 4),
        xticks=[-4, -2, 0, 0.5, 2, 4],
        xticklabels=["-4", "-2", "0", "0.5", "2", "4"],
    )
    save(fig, __file__, "limit")


def draw_nile():
    x = nile_changes()
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9))
    ax = axes[0]
    theta = np.linspace(-0.99, 0.6, 200)
    total = np.array([squares(x, value) for value in theta]) / 1e6
    ax.plot(theta, total, color=C.blue)
    best = theta[np.argmin(total)]
    ax.plot(best, total.min(), "o", color=C.orange)
    ax.annotate(
        f"best: {best:.2f}",
        (best, total.min()),
        (-0.62, 3.1),
        color="#b34a12",
        ha="center",
        arrowprops={"arrowstyle": "->", "color": "#b34a12", "shrinkB": 6},
    )
    moment = theta_from_rho(lag_one(x))
    ax.plot(moment, squares(x, moment) / 1e6, "o", color=C.violet)
    ax.text(moment + 0.05, squares(x, moment) / 1e6 - 0.26, f"from $r_1$: {moment:.2f}", color=C.violet)
    ax.set(
        title="Changes of the Nile: which $\\theta$?",
        xlabel=r"$\theta$",
        ylabel="sum of squared shocks (millions)",
        ylim=(1.6, 5),
    )
    ax = axes[1]
    by_rho, _, by_squares = compare_estimators()
    bins = np.arange(-1.005, 0.2, 0.03)
    ax.hist(by_squares, bins, density=True, color=C.orange, alpha=0.4)
    ax.hist(by_rho, bins, density=True, color=C.violet, alpha=0.35)
    ax.axvline(-0.73, color=C.ink, ls="--", lw=1.3)
    ax.text(-0.71, 6.1, "truth -0.73", color=C.ink)
    ax.text(-0.58, 3.4, "least squares", color="#b34a12")
    ax.text(-0.38, 1.75, "from $r_1$", color=C.violet)
    ax.set(
        title="Estimates from 4,000 simulated series",
        xlabel=r"estimate of $\theta$",
        yticks=[],
        xlim=(-1, 0.1),
        ylim=(0, 6.6),
    )
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    fig.tight_layout()
    save(fig, __file__, "nile")


def draw_smoother():
    w = np.random.default_rng(3).normal(size=160)
    smooth = np.convolve(w, np.ones(9) / 9, mode="valid")
    fig, axes = plt.subplots(2, 1, figsize=(9, 4.4), sharex=True)
    axes[0].plot(np.arange(160), w, color=C.gray, lw=1.1)
    axes[0].set(title="Independent random numbers", ylim=(-3.4, 3.4))
    axes[1].plot(np.arange(8, 160), smooth, color=C.orange)
    axes[1].set(title="Mean of the last nine", ylim=(-1.15, 1.15), xlabel="step", xlim=(0, 160))
    for ax in axes:
        ax.axhline(0, color="#9a9a9a", lw=1)
    fig.tight_layout()
    save(fig, __file__, "smoother")


def main():
    use_style()
    level = moving_average(RAIN, [THETA], LEVEL)
    print("brook:", level, "recovered rain:", noise_from_data(level, THETA, LEVEL))
    print("   autocovariances:", acovf([THETA], 3), "rho(1)", rho1(THETA), rho1(2))
    print("   forecast after the last day:", LEVEL + THETA * RAIN[-1], "then", LEVEL, "sd", np.sqrt(1.25))
    g = acovf([0.7, -0.35], 4)
    print("MA(2):", g, g / g[0])
    x = nile_changes()
    r = lag_one(x)
    fit = ARIMA(x, order=(0, 0, 1), trend="n").fit()
    grid = np.arange(-0.99, 0.9, 0.001)
    best = grid[np.argmin([squares(x, value) for value in grid])]
    print(
        "Nile changes: r_1", r, "theta from r_1", theta_from_rho(r), "least squares", best, "ML", fit.params
    )
    last = noise_from_data(x, fit.params[0])[-1]
    print("   last shock", last, "forecast change", fit.params[0] * last, fit.forecast(2), "last flow 740")
    by_rho, usable, by_squares = compare_estimators()
    print("simulated: usable", usable, "sd from r_1", by_rho.std(), "sd least squares", by_squares.std())
    print("mean of nine: rho", acovf(np.ones(8), 9) / 9)
    draw_overlap()
    draw_limit()
    draw_nile()
    draw_smoother()


if __name__ == "__main__":
    main()
