"""Numbers and figures for notes/sampling_and_sampling_distributions/standard_error_and_lln.md.

python scripts/sampling_and_sampling_distributions/standard_error_and_lln.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up bakery: weights of nine loaves in grams, and the long-run mean and SD of its loaves.
LOAVES = (497, 513, 488, 504, 500, 523, 495, 499, 508)
MU, SIGMA = 500, 12
TRAY, RHO = 4, 0.4  # loaves taken from each tray, correlation between loaves of the same tray


def standard_error(n, sigma=SIGMA):
    """SE of the mean of n independent observations."""
    return sigma / np.sqrt(n)


def finite_population_se(n, population, sigma=SIGMA):
    """SE of the mean of n units drawn without replacement (sigma divides by the population size)."""
    return standard_error(n, sigma) * np.sqrt((population - n) / (population - 1))


def clustered_se(n, size, rho=RHO, sigma=SIGMA):
    """SE of the mean of n observations that come in independent groups of the given size."""
    return standard_error(n, sigma) * np.sqrt(1 + (size - 1) * rho)


def chebyshev(n, error, sigma=SIGMA):
    """Upper bound for the probability that the mean misses mu by the given error or more."""
    return sigma**2 / (n * error**2)


def normal_tail(n, error, sigma=SIGMA):
    """The same probability when the mean is normally distributed."""
    return 2 * stats.norm.sf(error / standard_error(n, sigma))


def figure_loaf_and_mean():
    x = np.linspace(462, 553, 500)
    fig, ax = plt.subplots(figsize=(8, 4.4))
    curves = [(1, C.blue, 521, 0.03, "one loaf\nSD 12 g"), (9, C.orange, 507, 0.062, "mean of 9\nSE 4 g")]
    curves.append((36, C.violet, 503.6, 0.14, "mean of 36\nSE 2 g"))
    for n, color, label_x, label_y, label in curves:
        ax.plot(x, stats.norm(MU, standard_error(n)).pdf(x), color=color)
        ax.text(label_x, label_y, label, color=color, va="center")
    ax.plot(LOAVES, [-0.012] * len(LOAVES), "o", color=C.blue, ms=6)
    ax.plot(np.mean(LOAVES), -0.012, "D", color=C.orange, ms=9)
    ax.text(527, -0.012, "nine loaves and their mean", va="center", color=C.gray, fontsize=10)
    ax.axhline(0, color="#b5b5b5", lw=0.8)
    ax.set(xlabel="weight in grams", ylabel="density", ylim=(-0.024, 0.21), xlim=(462, 553))
    ax.set_yticks([0, 0.05, 0.1, 0.15, 0.2])
    save(fig, __file__, "loaf_and_mean")


def figure_designs():
    n = np.arange(1, 1001)
    batch = np.arange(1, 100)
    trays = np.arange(TRAY, 1001, TRAY)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.loglog(n, clustered_se(n, n), color=C.red)
    ax.loglog(trays, clustered_se(trays, TRAY), color=C.violet)
    ax.loglog(n, standard_error(n), color=C.blue)
    ax.loglog(batch, finite_population_se(batch, 100), color=C.aqua)
    ax.text(1100, clustered_se(1000, 1000), "all from one tray", color=C.red, va="center")
    ax.text(1100, clustered_se(1000, TRAY), "four per tray", color=C.violet, va="center")
    ax.text(1100, standard_error(1000), "independent", color=C.blue, va="center")
    ax.text(92, 0.16, "without replacement\nfrom a batch of 100", color=C.aqua, ha="right", va="center")
    ax.set(
        xlabel="number of loaves weighed", ylabel="standard error in grams", xlim=(1, 1000), ylim=(0.1, 15)
    )
    ax.set_xticks([1, 10, 100, 1000], ["1", "10", "100", "1,000"])
    ax.set_yticks([0.1, 0.3, 1, 3, 10], ["0.1", "0.3", "1", "3", "10"])
    ax.minorticks_off()
    save(fig, __file__, "designs")


def coin_paths(rng, paths, tosses):
    """Number of heads after each toss, one row per path."""
    return rng.integers(0, 2, size=(paths, tosses)).cumsum(axis=1)


def figure_coin(rng):
    tosses, colors = 10_000, (C.blue, C.orange, C.aqua, C.violet, C.yellow)
    heads = coin_paths(rng, len(colors), tosses)
    show = np.unique(np.geomspace(1, tosses, 500).astype(int))
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2))
    for row, color in zip(heads, colors, strict=True):
        left.semilogx(show, row[show - 1] / show, color=color, lw=1.3)
        right.semilogx(show, row[show - 1] - show / 2, color=color, lw=1.3)
    for sign in (-1, 1):
        left.semilogx(show, 0.5 + sign * 1.96 * 0.5 / np.sqrt(show), color=C.gray, lw=1.2, ls="--")
        right.semilogx(show, sign * 1.96 * 0.5 * np.sqrt(show), color=C.gray, lw=1.2, ls="--")
    left.set(title="Share of heads", xlabel="tosses", ylim=(0, 1))
    right.set(title="Heads minus half the tosses", xlabel="tosses", ylim=(-110, 110))
    for ax in (left, right):
        ax.set_xlim(1, tosses)
        ax.set_xticks([1, 10, 100, 1000, 10_000], ["1", "10", "100", "1,000", "10,000"])
    fig.tight_layout()
    save(fig, __file__, "coin")
    print(
        "share of heads after 10, 100, 10,000 tosses:", (heads[:, [9, 99, 9999]] / [10, 100, 10_000]).tolist()
    )
    print("excess after 10,000 tosses:", (heads[:, -1] - tosses / 2).tolist())


def figure_chebyshev():
    n = np.arange(1, 401)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.semilogy(n, np.minimum(1, chebyshev(n, 3)), color=C.orange)
    ax.semilogy(n, normal_tail(n, 3), color=C.blue)
    ax.axhline(0.05, color=C.gray, lw=1.2, ls="--")
    ax.plot([320, 62], [chebyshev(320, 3), normal_tail(62, 3)], "o", color=C.ink, ms=6, zorder=5)
    ax.text(320, 0.09, "320 loaves", ha="center", color=C.ink)
    ax.text(54, 0.017, "62 loaves", ha="right", color=C.ink)
    ax.text(110, 0.24, "Chebyshev's bound", color=C.orange)
    ax.text(185, 1.2e-3, "exact, if weights are normal", color=C.blue)
    ax.set(xlabel="number of loaves", ylabel="P(mean is off by 3 g or more)", xlim=(0, 400), ylim=(1e-6, 2))
    ax.set_yticks([1, 0.05, 1e-2, 1e-4, 1e-6], ["1", "0.05", "0.01", "0.0001", "0.000001"])
    ax.minorticks_off()
    save(fig, __file__, "chebyshev")


def main():
    use_style()
    x = np.array(LOAVES, dtype=float)
    print("deviations", np.sort(x - x.mean()), "squares", np.sum((x - x.mean()) ** 2))
    print(f"mean {x.mean()}, s {x.std(ddof=1):.3f}, estimated SE {x.std(ddof=1) / 3:.3f}")
    print("SE for n = 9, 36, 144, 576:", standard_error(np.array([9, 36, 144, 576])))
    print("SE of the sum of 36:", 36 * standard_error(36))
    print(f"40 of 100: {standard_error(40):.3f} -> {finite_population_se(40, 100):.3f}")
    print(f"40 of 100,000: {finite_population_se(40, 100_000):.3f}")
    print(f"120 loaves: independent {standard_error(120):.3f}, four per tray {clustered_se(120, TRAY):.3f}")
    print(f"one tray, limit {SIGMA * np.sqrt(RHO):.2f}; effective n {120 / (1 + 3 * RHO):.1f}")
    print(f"P(share of loaves < 490 g) = {stats.norm(MU, SIGMA).cdf(490):.3f}")
    print("Chebyshev for 3 g:", {n: chebyshev(n, 3) for n in (9, 16, 320)})
    print(f"needed: Chebyshev {SIGMA**2 / (9 * 0.05):.1f}, normal {(1.959964 * SIGMA / 3) ** 2:.1f}")
    print(f"normal tail at n = 9: {normal_tail(9, 3):.3f}, at n = 320: {normal_tail(320, 3):.1e}")
    print("mean below 495 g:", {n: round(stats.norm.cdf(-5 / standard_error(n)), 4) for n in (10, 40)})
    print(f"crate of 36 below 17,900 g: {stats.norm.cdf(-100 / 72):.3f}")
    figure_loaf_and_mean()
    figure_designs()
    figure_coin(np.random.default_rng(4))
    figure_chebyshev()


if __name__ == "__main__":
    main()
