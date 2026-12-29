"""Numbers and figures for notes/sampling_and_sampling_distributions/chi_square_distribution.md.

python scripts/sampling_and_sampling_distributions/chi_square_distribution.py
"""

import sys
from math import factorial
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Weights in grams of six made-up bags of coffee, and the standard deviation promised by the maker.
BAGS = (251, 248, 254, 247, 250, 256)
PROMISED_SD = 2
# Results of 60 rolls of a die.
ROLLS = (8, 9, 13, 7, 12, 11)


def sum_of_squares(x):
    x = np.asarray(x, dtype=float)
    return np.sum((x - x.mean()) ** 2)


def sd_interval(x, level=0.95):
    """Confidence interval for sigma from normal data."""
    law = stats.chi2(len(x) - 1)
    ss = sum_of_squares(x)
    return np.sqrt(ss / law.ppf((1 + level) / 2)), np.sqrt(ss / law.ppf((1 - level) / 2))


def new_directions(x):
    """Coordinates of the data in rotated axes: first the direction of the mean, then n - 1 others."""
    x = np.asarray(x, dtype=float)
    rows = [np.ones(len(x)) / np.sqrt(len(x))]
    for k in range(1, len(x)):
        row = np.r_[np.ones(k), -k, np.zeros(len(x) - k - 1)]
        rows.append(row / np.sqrt(k * (k + 1)))
    return np.array(rows) @ x


def die_statistic(rolls):
    """Possible values of the chi-square statistic for a fair die and their exact probabilities."""
    largest = rolls**2
    table = np.zeros((rolls + 1, largest + 1))  # rows: rolls used so far, columns: sum of squared counts
    table[0, 0] = 1
    for _ in range(6):
        new = np.zeros_like(table)
        for count in range(rolls + 1):
            square = count**2
            new[count:, square:] += table[: rolls + 1 - count, : largest + 1 - square] / factorial(count)
        table = new
    probabilities = table[rolls] * float(factorial(rolls)) / 6.0**rolls
    squares = np.flatnonzero(probabilities)
    return squares * 6 / rolls - rolls, probabilities[squares]


def coverage(rng, draw, true_variance, n, repetitions=10_000):
    """Share of samples whose 95% interval for the variance contains the true one."""
    law = stats.chi2(n - 1)
    ss = (n - 1) * draw(rng, (repetitions, n)).var(axis=1, ddof=1)
    low, high = ss / law.ppf(0.975), ss / law.ppf(0.025)
    return np.mean((low <= true_variance) & (true_variance <= high))


def coverage_limit(kurtosis):
    """The value that this coverage approaches for large samples."""
    return 1 - 2 * stats.norm.sf(1.959964 * np.sqrt(2 / (kurtosis - 1)))


POPULATIONS = {
    "uniform": (lambda rng, size: rng.uniform(0, 1, size), 1 / 12, 1.8, C.aqua),
    "normal": (lambda rng, size: rng.normal(0, 1, size), 1.0, 3.0, C.blue),
    "exponential": (lambda rng, size: rng.exponential(1, size), 1.0, 9.0, C.red),
}


def figure_densities():
    x = np.linspace(0.01, 20, 800)
    fig, ax = plt.subplots(figsize=(8, 4.4))
    labels = {1: (0.55, 0.52), 2: (1.55, 0.265), 3: (2.35, 0.215), 5: (5, 0.13), 10: (11, 0.09)}
    for (k, place), color in zip(labels.items(), (C.red, C.orange, C.yellow, C.blue, C.violet), strict=True):
        ax.plot(x, stats.chi2(k).pdf(x), color=color)
        ax.text(*place, f"$k={k}$", color=color, fontsize=12)
    ax.set(xlabel="sum of $k$ squared standard normal values", ylabel="density", xlim=(0, 20), ylim=(0, 0.6))
    save(fig, __file__, "densities")


def figure_rotation(rng):
    z = rng.normal(size=(700, 2))
    fig, ax = plt.subplots(figsize=(5.6, 5.6))
    ax.plot(z[:, 0], z[:, 1], "o", color=C.blue, ms=3, alpha=0.35)
    reach = 3.1
    ax.plot([-reach, reach], [-reach, reach], color=C.gray, lw=1.4)
    ax.plot([-reach, reach], [reach, -reach], color=C.gray, lw=1.4)
    point = np.array([2.2, 0.4])
    foot, side = np.full(2, point.mean()), point - point.mean()
    ax.plot([0, foot[0]], [0, foot[1]], color=C.violet, lw=3)
    ax.plot([foot[0], point[0]], [foot[1], point[1]], color=C.orange, lw=3)
    ax.plot(*point, "o", color=C.ink, ms=8, zorder=5)
    ax.text(point[0] + 0.12, point[1] - 0.1, "$(Z_1,Z_2)$", va="top", color=C.ink, fontsize=12)
    word = {"ha": "center", "va": "center", "weight": "bold", "bbox": {"fc": "white", "ec": "none", "pad": 1}}
    ax.text(0.42, 0.95, "mean", color=C.violet, rotation=45, **word)
    ax.text(2.1, 1.15, "spread", color=C.orange, rotation=-45, **word)
    ax.text(2.35, 2.75, "$Z_1=Z_2$", color=C.gray, ha="right", fontsize=12)
    ax.text(2.35, -2.95, "$Z_1=-Z_2$", color=C.gray, ha="right", fontsize=12)
    ax.set(xlim=(-3.3, 3.3), ylim=(-3.3, 3.3), aspect="equal", xlabel="first value", ylabel="second value")
    save(fig, __file__, "rotation")
    print("the marked point: along the mean", np.hypot(*foot).round(2), "across", np.hypot(*side).round(2))


def figure_bags():
    law, x = stats.chi2(5), np.linspace(0, 20, 600)
    low, high = law.ppf([0.025, 0.975])
    observed = sum_of_squares(BAGS) / PROMISED_SD**2
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(x, law.pdf(x), color=C.blue)
    inside = (x >= low) & (x <= high)
    ax.fill_between(x[inside], law.pdf(x[inside]), color=C.blue, alpha=0.15, lw=0)
    beyond = x >= observed
    ax.fill_between(x[beyond], law.pdf(x[beyond]), color=C.red, lw=0)
    for q in (low, high):
        ax.plot([q, q], [0, law.pdf(q)], color=C.blue, lw=1.4)
    ax.text(low + 0.12, 0.006, f"{low:.2f}", color=C.blue)
    ax.text(high - 0.12, 0.0165, f"{high:.2f}", color=C.blue, ha="center")
    ax.text(5, 0.05, "95%", ha="center", color=C.blue, fontsize=13)
    ax.annotate(
        "six bags, if $\\sigma=2$:\n60/4 = 15",
        (15, 0.0035),
        (15, 0.06),
        ha="center",
        color=C.red,
        arrowprops={"arrowstyle": "->", "color": C.red},
    )
    ax.set(
        xlabel="sum of squared deviations divided by $\\sigma^2$",
        ylabel="density",
        xlim=(-0.3, 20),
        ylim=(0, 0.17),
    )
    save(fig, __file__, "bags")


def figure_coverage(rng):
    sizes = (6, 15, 40, 100, 300, 1000)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for name, (draw, variance, kurtosis, color) in POPULATIONS.items():
        shares = [100 * coverage(rng, draw, variance, n) for n in sizes]
        limit = 100 * coverage_limit(kurtosis)
        ax.semilogx(sizes, shares, "o-", color=color, lw=1.6, ms=6)
        ax.plot([6, 1200], [limit, limit], color=color, lw=1, ls="--")
        ax.text(1150, shares[-1] - 0.3 + (3 if name == "exponential" else 0), name, color=color, va="center")
        print(
            f"coverage for {name} data:",
            dict(zip(sizes, np.round(shares, 1), strict=True)),
            f"limit {limit:.1f}",
        )
    ax.set(
        xlabel="sample size",
        ylabel="intervals containing $\\sigma$, in %",
        xlim=(5.5, 1100),
        ylim=(60, 101.5),
    )
    ax.set_xticks(sizes, ["6", "15", "40", "100", "300", "1,000"])
    ax.minorticks_off()
    save(fig, __file__, "coverage")


def figure_die():
    values, probabilities = die_statistic(60)
    width = 1.0
    edges = np.arange(-0.1, 20, width)
    share = np.histogram(values, edges, weights=probabilities)[0] / width
    x = np.linspace(0, 19, 400)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar(edges[:-1] + width / 2, share, width=0.92 * width, color=C.blue, alpha=0.5)
    ax.plot(x, stats.chi2(5).pdf(x), color=C.orange)
    ax.axvline(2.8, ymax=0.93, color=C.ink, lw=1.3, ls="--")
    ax.text(2.95, 0.163, "our die: 2.8", color=C.ink)
    ax.text(7.2, 0.1, "chi-square with 5 degrees of freedom", color=C.orange)
    ax.text(9.6, 0.045, "exact, 60 rolls of a fair die", color=C.blue)
    ax.set(xlabel="$\\sum(O-E)^2/E$", ylabel="density", xlim=(-0.2, 19), ylim=(0, 0.175))
    save(fig, __file__, "die")


def main():
    use_style()
    ss = sum_of_squares(BAGS)
    print(f"bags: mean {np.mean(BAGS)}, SS {ss}, s^2 {ss / 5}, s {np.sqrt(ss / 5):.3f}")
    print(f"statistic {ss / 4}, P(chi2_5 >= 15) = {stats.chi2(5).sf(15):.4f}")
    print(
        "quantiles",
        stats.chi2(5).ppf([0.025, 0.975]).round(4),
        "interval for sigma",
        np.round(sd_interval(BAGS), 3),
    )
    print("interval for the variance", (np.array(sd_interval(BAGS)) ** 2).round(2))
    print("rotated coordinates of the first three bags", new_directions(BAGS[:3]).round(4))
    print("rotated coordinates of all six", new_directions(BAGS).round(3))
    print(f"relative SD of s^2 for n = 6: {np.sqrt(2 / 5):.2f}")
    law = stats.chi2(192)
    print("s/sigma for n = 193:", np.sqrt(law.ppf([0.025, 0.975]) / 192).round(3))
    values, probabilities = die_statistic(60)
    print(f"die: chi2 {sum((o - 10) ** 2 for o in ROLLS) / 10}, approx p {stats.chi2(5).sf(2.8):.4f}")
    print(f"exact p {probabilities[values >= 2.8 - 1e-9].sum():.4f}, mean {probabilities @ values:.4f}")
    print(f"too good: exact P(statistic <= 0.2) = {probabilities[values <= 0.2 + 1e-9].sum():.5f}")
    critical = stats.chi2(5).ppf(0.95)
    print(f"P(statistic > {critical:.2f}) with 60 rolls: {probabilities[values > critical].sum():.4f}")
    few, chances = die_statistic(6)
    print("6 rolls:", dict(zip(few.round(2).tolist(), chances.round(4).tolist(), strict=True)))
    figure_densities()
    figure_rotation(np.random.default_rng(7))
    figure_bags()
    figure_coverage(np.random.default_rng(8))
    figure_die()


if __name__ == "__main__":
    main()
