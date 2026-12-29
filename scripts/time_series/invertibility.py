"""Numbers and figures for notes/time_series/invertibility.md.

python scripts/time_series/invertibility.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.tsa.arima.model import ARIMA

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Two made-up brooks: what a unit of rain does to the level today and tomorrow.
QUICK, SLOW = (1.0, 0.5), (0.5, 1.0)
RAIN = np.array([2, -1, 0, 1, -1])


def level(rain, brook, before=0.0):
    """Deviation of the level from normal, with the rain of the day before the record."""
    rain = np.asarray(rain, float)
    return brook[0] * rain + brook[1] * np.r_[before, rain[:-1]]


def acovf(brook):
    """Autocovariances at lags 0 and 1 for rain of variance 1."""
    return brook[0] ** 2 + brook[1] ** 2, brook[0] * brook[1]


def reconstruct(x, brook, guess=0.0):
    """Rain from the levels, day by day, from a guess for the day before the record."""
    rain = [guess]
    for value in x:
        rain.append((value - brook[1] * rain[-1]) / brook[0])
    return np.array(rain[1:])


def inverse_weights(theta, terms):
    """pi_0, pi_1, ... with w_t = sum of pi_k x_(t-k)."""
    theta = np.atleast_1d(theta)
    pi = [1.0]
    for k in range(1, terms):
        pi.append(-sum(theta[j - 1] * pi[k - j] for j in range(1, min(k, len(theta)) + 1)))
    return np.array(pi)


def equivalents(theta, noise=1.0):
    """All real MA models with the same autocovariances, by turning recursion roots r into 1/r."""
    roots = np.roots(np.r_[1, theta])
    found = []
    for mask in range(2 ** len(roots)):
        turned = np.array([1 / r if mask >> i & 1 else r for i, r in enumerate(roots)])
        factor = np.prod([abs(r) ** 2 for i, r in enumerate(roots) if mask >> i & 1])
        coefficients = np.poly(turned)
        if np.allclose(np.imag(coefficients), 0):
            found.append((np.real(coefficients[1:]), noise * factor))
    return found


def slow_levels(n, seed=7):
    rain = np.random.default_rng(seed).normal(size=n + 1)
    return rain[1:], level(rain, SLOW)[1:]


def draw_brooks():
    fig, axes = plt.subplots(2, 2, figsize=(9.6, 5), sharey="col")
    for row, name, brook, color in zip(
        axes, ("Quick brook", "Slow brook"), (QUICK, SLOW), (C.blue, C.orange), strict=True
    ):
        ax = row[0]
        ax.bar(range(4), [*brook, 0, 0], width=0.55, color=color)
        for day, value in enumerate(brook):
            ax.text(day, value + 0.05, f"{value:g}", ha="center", color=C.ink)
        ax.set(
            title=f"{name}: one day of rain",
            ylim=(0, 1.3),
            xticks=range(4),
            xticklabels=["same day", "next day", "2 days later", "3 days later"],
            yticks=[],
        )
        ax.grid(False)
        ax.spines["left"].set_visible(False)
        g = acovf(brook)
        ax = row[1]
        ax.axhline(0, color="#9a9a9a", lw=1)
        ax.vlines(range(6), 0, [1, g[1] / g[0], 0, 0, 0, 0], color=color, lw=5)
        ax.plot(range(6), [1, g[1] / g[0], 0, 0, 0, 0], "o", color=color, ms=5)
        ax.text(1.15, 0.42, "0.4", color=C.ink)
        ax.set(
            title="Autocorrelations of its level",
            ylim=(-0.1, 1.2),
            xlabel="lag (days)" if color == C.orange else "",
        )
        ax.grid(False)
    fig.tight_layout()
    save(fig, __file__, "brooks")


def draw_reconstruction(days=12):
    rain = np.random.default_rng(11).normal(size=days)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4), sharey=True)
    at = np.arange(1, days + 1)
    for ax, name, brook, color in zip(
        axes, ("Quick brook", "Slow brook"), (QUICK, SLOW), (C.blue, C.orange), strict=True
    ):
        found = reconstruct(level(rain, brook, before=1.0), brook, guess=0.0)
        ax.axhline(0, color="#9a9a9a", lw=1)
        ax.plot(at, rain, "o", color=C.gray, ms=8, mfc="white", mew=1.8)
        ax.plot(at, found, "o-", color=color, ms=4.5, lw=1.4)
        ax.set(title=name, xlabel="day", xticks=range(2, days + 1, 2), ylim=(-7, 7), xlim=(0.5, days + 0.5))
    axes[0].set_ylabel("rain (deviation from its mean)")
    axes[0].text(1.0, 5.4, "circles: true rain\nline: calculated from the levels", color=C.gray, va="center")
    axes[1].text(
        8, 5.4, "soon off the scale", color="#b34a12", ha="center", bbox={"color": "white", "pad": 3}
    )
    fig.tight_layout()
    save(fig, __file__, "reconstruction")


def draw_weights():
    fig, ax = plt.subplots(figsize=(7.6, 4))
    k = np.arange(21)
    for theta, color, label in (
        (2, C.red, "2"),
        (1, C.gray, "1"),
        (0.9, C.violet, "0.9"),
        (0.5, C.blue, "0.5"),
    ):
        size = np.abs(inverse_weights(theta, 21))
        ax.semilogy(k, size, "o-", color=color, ms=4, lw=1.4)
        if theta == 2:
            ax.text(8.5, 900, r"$|\theta|=2$", color=color, ha="right")
        elif theta == 0.5:
            ax.text(9.5, 0.0022, r"$|\theta|=0.5$", color=color)
        else:
            ax.text(20.4, size[-1], rf"$|\theta|={label}$", color=color, va="center")
    ax.set(
        title="Weight of an observation in the reconstructed shock",
        xlabel="days back $k$",
        ylabel="size of the weight",
        ylim=(5e-5, 2e4),
        xticks=range(0, 21, 5),
    )
    ax.set_yticks([1e-4, 1e-2, 1, 100, 10_000], ["0.0001", "0.01", "1", "100", "10,000"])
    ax.minorticks_off()
    save(fig, __file__, "weights")


def main():
    use_style()
    for name, brook in (("quick", QUICK), ("slow", SLOW)):
        x = level(RAIN, brook)
        print(name, "levels", 10 + x, "autocovariances", acovf(brook))
        print("   rain from guess 0:", reconstruct(x, brook), "from guess 1:", reconstruct(x, brook, 1.0))
        print("   error after 10 days:", reconstruct(np.zeros(10), brook, 1.0)[-1])
    x = level(RAIN, QUICK)
    print("forecast from the observed levels:", 10 - inverse_weights(0.5, 6)[1:] @ x[::-1])
    print("weights for (0.5, 0.3):", inverse_weights([0.5, 0.3], 6), "zeros", np.abs(np.roots([0.3, 0.5, 1])))
    print("same autocovariances as (0.5, 0.3):", equivalents([0.5, 0.3]))
    print("same as (0.9, 0.2), roots -0.4 and -0.5:", equivalents([0.9, 0.2]))
    rain, x = slow_levels(5000)
    fit = ARIMA(x, order=(0, 0, 1)).fit()
    print("5,000 days of the slow brook:", fit.params.round(3))
    print("   shocks against rain of the same day:", np.corrcoef(fit.resid[1:], rain[1:])[0, 1])
    print("   shocks against rain of the day before:", np.corrcoef(fit.resid[1:], rain[:-1])[0, 1])
    print("days until a wrong start counts 1%:", np.log(0.01) / np.log([0.5, 0.9, 0.95]))
    draw_brooks()
    draw_reconstruction()
    draw_weights()


if __name__ == "__main__":
    main()
