"""Numbers and figures for notes/random_variables_and_distributions/continuous/uniform_distribution.md.

python scripts/random_variables_and_distributions/uniform_distribution.py
"""

import sys
from math import log, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

ITEMS = 100  # prices on the bill, each rounded to whole euros
WAIT = 10  # mean of an exponential waiting time in minutes, for the inverse transform


def mean(a, b):
    return (a + b) / 2


def variance(a, b):
    return (b - a) ** 2 / 12


def bills(rng, repetitions):
    """Total rounding error of many simulated bills with uniform errors."""
    return rng.uniform(-0.5, 0.5, (repetitions, ITEMS)).sum(axis=1)


def rounding_error(price):
    """Rounded price minus true price, with .50 rounded up; prices in cents to stay exact."""
    return (100 * ((price + 50) // 100) - price) / 100


def wait_from_uniform(u):
    """Solve u = 1 - exp(-x / WAIT) for x."""
    return -WAIT * np.log(1 - u)


def shapes_figure():
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4))
    for a, b, color, spot in (
        (-0.5, 0.5, C.blue, (0, 1.05)),
        (2, 4, C.orange, (3, 0.55)),
        (5, 9, C.violet, (7, 0.3)),
    ):
        x = [-1.5, a, a, b, b, 10]
        left.plot(x, [0, 0, 1 / (b - a), 1 / (b - a), 0, 0], color=color)
        left.fill_between([a, b], 1 / (b - a), color=color, alpha=0.18, lw=0)
        left.text(*spot, f"{a} to {b}".replace("-", "−"), color=color, ha="center", weight="bold")
        right.plot([-1.5, a, b, 10], [0, 0, 1, 1], color=color)
        right.text(
            mean(a, b) + 0.12 * (b - a) + 0.1, 0.5, f"slope {1 / (b - a):g}", color=color, weight="bold"
        )
    left.set(title="Densities: each area is 1", ylabel="density", xlabel="x", ylim=(0, 1.2), xlim=(-1.5, 10))
    right.set(title="Distribution functions", ylabel="F(x)", xlabel="x", ylim=(-0.02, 1.08), xlim=(-1.5, 10))
    fig.tight_layout()
    save(fig, __file__, "shapes")


def bill_figure(totals):
    fig, ax = plt.subplots(figsize=(9, 4.3))
    ax.hist(totals, bins=np.arange(-14, 14.5, 0.5), density=True, color=C.blue, alpha=0.45)
    x = np.linspace(-14, 14, 400)
    ax.plot(x, stats.norm(0, sqrt(ITEMS / 12)).pdf(x), color=C.orange)
    for side in (-50, 50):
        ax.axvline(side, color=C.red, lw=2)
    ax.text(48.5, 0.1, "worst case\n50 euros", color=C.red, ha="right", weight="bold")
    ax.text(-48.5, 0.1, "worst case\n−50 euros", color=C.red, weight="bold")
    ax.text(7.5, 0.125, "normal curve with\nstandard deviation 2.89", color=C.orange, weight="bold")
    ax.text(-7.5, 0.125, f"{len(totals):,}\nsimulated bills", color=C.blue, weight="bold", ha="right")
    ax.set(xlabel="error of the total in euros", ylabel="density", xlim=(-53, 53), ylim=(0, 0.155))
    ax.set_title("One hundred prices, each rounded to whole euros")
    save(fig, __file__, "bill")


def inverse_figure():
    u = np.linspace(0.025, 0.975, 20)
    x = np.linspace(0, 42, 400)
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    ax.plot(x, 1 - np.exp(-x / WAIT), color=C.ink)
    for ui in u:
        xi = wait_from_uniform(ui)
        ax.plot([0, xi, xi], [ui, ui, 0], color=C.light, lw=1, zorder=0)
    ax.plot(np.zeros_like(u), u, "o", color=C.blue, clip_on=False, ms=6)
    ax.plot(wait_from_uniform(u), np.zeros_like(u), "o", color=C.orange, clip_on=False, ms=6)
    white = {"facecolor": "white", "edgecolor": "none", "pad": 2}
    ax.text(14.6, 0.5, "evenly spread on the vertical axis,", color=C.blue, weight="bold", bbox=white)
    ax.text(
        14.6,
        0.43,
        "crowded on the horizontal one where F is steep",
        color=C.orange,
        weight="bold",
        bbox=white,
    )
    ax.text(27, 0.88, "F(x)", color=C.ink, fontsize=13)
    ax.set(xlim=(0, 42), ylim=(0, 1), xlabel="waiting time x in minutes", ylabel="uniform number u")
    ax.set_title("From a uniform number to a waiting time")
    ax.grid(False)
    save(fig, __file__, "inverse")


def speed_figure():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.7))
    v, t = np.linspace(50, 100, 200), np.linspace(1, 2, 200)
    axes[0].plot(v, np.full(200, 1 / 50), color=C.blue)
    axes[0].plot(v, 100 / v**2, color=C.orange)
    axes[1].plot(t, 2 / t**2, color=C.blue)
    axes[1].plot(t, np.ones(200), color=C.orange)
    axes[0].set(xlabel="speed in km/h", ylabel="density", ylim=(0, 0.044), title="The speed", xlim=(50, 100))
    axes[1].set(xlabel="time in hours", ylim=(0, 2.2), title="The time for 100 km", xlim=(1, 2))
    axes[0].text(83, 0.0212, "speed uniform", color=C.blue, weight="bold")
    axes[0].text(56, 0.034, "time uniform", color=C.orange, weight="bold")
    axes[1].text(1.16, 1.6, "speed uniform", color=C.blue, weight="bold")
    axes[1].text(1.68, 1.07, "time uniform", color=C.orange, weight="bold")
    fig.tight_layout()
    save(fig, __file__, "speed")


def main():
    use_style()
    print(f"rounding error: variance {variance(-0.5, 0.5):.4f}, sd {sqrt(variance(-0.5, 0.5)):.4f}")
    print(
        f"event between 2 and 4 s: mean {mean(2, 4)}, variance {variance(2, 4):.4f}, sd {sqrt(variance(2, 4)):.4f}"
    )
    sd = sqrt(ITEMS / 12)
    print(f"bill: sd {sd:.3f}, 95% within {1.96 * sd:.2f}, P(|error| > 6) = {2 * stats.norm.sf(6 / sd):.4f}")
    totals = bills(np.random.default_rng(1), 20_000)
    print(
        f"simulated: sd {totals.std():.2f}, P(|error| > 6) = {np.mean(abs(totals) > 6):.3f}, largest {abs(totals).max():.1f}"
    )
    for ending in (99, 49):
        print(f"prices ending in .{ending}: error {rounding_error(300 + ending)} each")
    print("waits for u = 0.5 and 0.9:", wait_from_uniform(np.array([0.5, 0.9])))
    print(f"speed uniform: mean time {2 * log(2):.3f} h, P(time > 1.5 h) = {(100 / 1.5 - 50) / 50:.3f}")
    shapes_figure()
    bill_figure(totals)
    inverse_figure()
    speed_figure()


if __name__ == "__main__":
    main()
