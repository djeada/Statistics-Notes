"""Numbers and figures for notes/random_variables_and_distributions/introduction_to_distributions.md.

python scripts/random_variables_and_distributions/introduction_to_distributions.py
"""

import sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

SIX = F(1, 6)
# A made-up traffic light: red for 45 seconds of every 75.
RED, CYCLE = 45, 75
# Made-up probabilities of owning 0, 1, ..., 5 pets.
PETS = [F(28, 100), F(35, 100), F(22, 100), F(10, 100), F(4, 100), F(1, 100)]


def throws_pmf(k):
    """P(X = k): the first six comes with throw number k."""
    return (1 - SIX) ** (k - 1) * SIX


def throws_cdf(k):
    """P(X <= k): not all of the first k throws fail."""
    return 1 - (1 - SIX) ** k


def dart_cdf(r):
    """Share of the board (radius 1) that lies within r of the centre."""
    return r**2


def light_cdf(w):
    """P(wait <= w) at the traffic light, for 0 <= w <= RED."""
    green = F(CYCLE - RED, CYCLE)
    return float(green) + float(1 - green) * w / RED


def mean_and_variance(values, probabilities):
    mean = sum(x * p for x, p in zip(values, probabilities, strict=True))
    square = sum(x * x * p for x, p in zip(values, probabilities, strict=True))
    return mean, square - mean**2


def ludo_figure():
    k = np.arange(1, 21)
    p = np.array([float(throws_pmf(int(i))) for i in k])
    games = np.random.default_rng(3).geometric(1 / 6, 200)
    share = np.array([(games == i).mean() for i in k])
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.bar(k, p, width=0.72, color=C.orange, alpha=0.55)
    ax.plot(k, share, "o", ms=6, color=C.blue)
    ax.text(20.6, 0.075, "bars: probabilities", color=C.orange, ha="right", weight="bold")
    ax.text(20.6, 0.063, "dots: shares in 200 simulated games", color=C.blue, ha="right", weight="bold")
    for x, name, y in ((1, "most likely: 1", 0.192), (4, "median: 4", 0.156), (6, "mean: 6", 0.128)):
        ax.plot([x, x], [float(throws_pmf(x)) + 0.004, y - 0.004], color=C.ink, lw=1.1)
        ax.text(x - 0.15, y, name, weight="bold", va="bottom")
    ax.set(
        xlabel="number of throws until the first six",
        ylabel="probability",
        ylim=(0, 0.21),
        xlim=(0.3, 20.7),
        xticks=k,
        title="How long does it take?",
    )
    ax.grid(axis="x", visible=False)
    save(fig, __file__, "ludo")
    return share


def dart_figure():
    rng = np.random.default_rng(5)
    r, angle = np.sqrt(rng.random(600)), rng.uniform(0, 2 * np.pi, 600)
    fig, (board, ax) = plt.subplots(1, 2, figsize=(10.2, 4.6), width_ratios=[1, 1.25])
    grid = np.linspace(0, 2 * np.pi, 200)
    ring = (r > 0.6) & (r <= 0.7)
    board.plot(np.cos(grid), np.sin(grid), color=C.gray, lw=1.4)
    outer, inner = 0.7, 0.6
    board.fill(
        np.r_[outer * np.cos(grid), inner * np.cos(grid[::-1])],
        np.r_[outer * np.sin(grid), inner * np.sin(grid[::-1])],
        color=C.orange,
        alpha=0.3,
        lw=0,
    )
    board.scatter(r[~ring] * np.cos(angle[~ring]), r[~ring] * np.sin(angle[~ring]), s=7, color=C.blue)
    board.scatter(r[ring] * np.cos(angle[ring]), r[ring] * np.sin(angle[ring]), s=9, color=C.orange)
    board.set_aspect("equal")
    board.set_axis_off()
    board.set_title("600 blind throws")
    ax.hist(r, bins=np.linspace(0, 1, 11), density=True, color=C.blue, alpha=0.3)
    x = np.linspace(0, 1, 50)
    ax.plot(x, 2 * x, color=C.blue)
    band = np.linspace(0.6, 0.7, 20)
    ax.fill_between(band, 2 * band, color=C.orange, alpha=0.75, lw=0)
    ax.text(
        0.05, 1.45, "area between 0.6 and 0.7:\n0.13 = probability of the ring", color=C.orange, weight="bold"
    )
    ax.text(0.86, 1.86, r"$f(r)=2r$", color=C.blue, ha="right", fontsize=14)
    ax.set(
        xlabel="distance from the centre, radius of the board = 1",
        ylabel="density",
        xlim=(0, 1),
        ylim=(0, 2.1),
    )
    ax.set_title("Their distances")
    fig.tight_layout()
    save(fig, __file__, "dart")
    return ring.sum()


def zoom_figure():
    fig, axes = plt.subplots(2, 3, figsize=(10, 5.4), sharex=True, sharey="row")
    x = np.array([0, 1])
    for column, width in zip(axes.T, (0.2, 0.1, 0.02), strict=True):
        edges = np.arange(round(1 / width) + 1) * width
        probability = np.diff(dart_cdf(edges))
        middle = edges[:-1] + width / 2
        column[0].bar(middle, probability, width=width * 0.94, color=C.orange, alpha=0.7)
        column[1].bar(middle, probability / width, width=width * 0.94, color=C.blue, alpha=0.4)
        column[1].plot(x, 2 * x, color=C.blue, lw=1.6)
        column[0].set_title(f"intervals of length {width}", fontsize=11.5)
        column[1].set_xlabel("distance")
    axes[0, 0].set(ylabel="probability\nof the interval", ylim=(0, 0.4))
    axes[1, 0].set(ylabel="probability\ndivided by length", ylim=(0, 2.05), xlim=(0, 1))
    fig.align_ylabels()
    fig.tight_layout()
    save(fig, __file__, "zoom")


def cdf_figure():
    fig, axes = plt.subplots(1, 3, figsize=(11.2, 3.9), sharey=True)
    ludo, dart, light = axes
    k = np.arange(0, 13)
    height = np.array([float(throws_cdf(int(i))) for i in k])
    ludo.hlines(height, k, k + 1, color=C.blue)
    ludo.plot(k[1:], height[1:], "o", ms=5, color=C.blue)
    ludo.vlines(k[1:], height[:-1], height[1:], color=C.light, lw=1.2)
    ludo.annotate(
        "step of 0.0965\n= P(X = 4)", (4, 0.47), (5.2, 0.2), color=C.orange, weight="bold",
        arrowprops={"arrowstyle": "->", "color": C.orange},
    )  # fmt: skip
    ludo.set(
        title="throws until a six",
        xlabel="number of throws",
        xlim=(0, 13),
        xticks=range(0, 13, 2),
        ylabel="F(x) = P(X ≤ x)",
    )
    r = np.linspace(0, 1, 100)
    dart.plot(r, r**2, color=C.blue)
    dart.plot([0.65 - 0.28, 0.65 + 0.28], [0.4225 - 1.3 * 0.28, 0.4225 + 1.3 * 0.28], color=C.orange, lw=1.5)
    dart.plot(0.65, 0.4225, "o", ms=6, color=C.orange)
    dart.text(0.03, 0.62, "slope 1.3 =\ndensity at 0.65", color=C.orange, weight="bold")
    dart.set(title="distance of a dart", xlabel="distance", xlim=(0, 1))
    light.plot([-12, 0], [0, 0], color=C.blue)
    light.plot([0, RED, 60], [light_cdf(0), 1, 1], color=C.blue)
    light.vlines(0, 0, light_cdf(0), color=C.light, lw=1.2)
    light.plot(0, light_cdf(0), "o", ms=6, color=C.blue)
    light.text(3, 0.14, "jump of 0.4\n= P(no wait)", color=C.orange, weight="bold")
    light.set(title="wait at a traffic light", xlabel="seconds", xlim=(-12, 60), ylim=(-0.02, 1.05))
    fig.tight_layout()
    save(fig, __file__, "cdf")


def main():
    use_style()
    print("k   P(X = k)")
    for k in range(1, 7):
        print(k, throws_pmf(k), f"{float(throws_pmf(k)):.4f}")
    print(f"more than 6: {float(1 - throws_cdf(6)):.4f}, more than 10: {float(1 - throws_cdf(10)):.4f}")
    print(f"at most 3: {float(throws_cdf(3)):.4f}, fewer than 3: {float(throws_cdf(2)):.4f}")
    print(f"more than 3: {float(1 - throws_cdf(3)):.4f}, at least 3: {float(1 - throws_cdf(2)):.4f}")
    print(f"3 or 4: {float(throws_pmf(3) + throws_pmf(4)):.4f}, at most 4: {float(throws_cdf(4)):.4f}")
    for low, high in ((0.6, 0.7), (0.64, 0.66), (0.649, 0.651)):
        p = dart_cdf(high) - dart_cdf(low)
        print(f"dart between {low} and {high}: {p:.4f}, divided by the length {p / (high - low):.4f}")
    print("pets:", [float(x) for x in mean_and_variance(range(6), PETS)])
    print(f"light: P(W > 30) = {1 - light_cdf(30):.3f}, mean {float(F(RED, CYCLE)) * RED / 2}")

    rng = np.random.default_rng(6)
    throws = rng.geometric(1 / 6, 100_000)
    dart = np.sqrt(rng.random(100_000))
    for name, x in (("throws", throws), ("distance", dart)):
        print(f"{name:9} median {np.median(x):.3f}  mean {x.mean():.3f}  variance {x.var():.3f}")

    print("shares in 200 games:", ludo_figure())
    print("darts in the ring:", dart_figure(), "of 600")
    zoom_figure()
    cdf_figure()


if __name__ == "__main__":
    main()
