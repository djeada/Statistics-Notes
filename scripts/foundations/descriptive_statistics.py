"""Numbers and figures for notes/foundations/descriptive_statistics.md.

Ten made-up delivery times of a pizza service, in minutes.
"""

import sys
from math import log, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

MINUTES = np.array([26, 34, 21, 55, 23, 28, 40, 18, 31, 24])
LUNCH = np.array([18, 21, 23, 24])  # the four deliveries before six o'clock
EVENING = np.array([26, 28, 31, 34, 40, 55])
METHODS = ["linear", "inverted_cdf", "median_unbiased", "weibull"]


def skewness(x):
    """g1: mean cubed deviation over the cubed standard deviation, both divided by n."""
    d = x - x.mean()
    return np.mean(d**3) / np.mean(d**2) ** 1.5


def mad(x):
    """Median distance from the median."""
    return np.median(np.abs(x - np.median(x)))


def fences(x):
    q1, q3 = np.quantile(x, [0.25, 0.75])
    return q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)


def rescale(pattern):
    """Move and stretch a pattern so that it has the mean and the s of the deliveries."""
    pattern = np.asarray(pattern, dtype=float)
    z = (pattern - pattern.mean()) / pattern.std(ddof=1)
    return MINUTES.mean() + MINUTES.std(ddof=1) * z


def lookalikes():
    """Four data sets of ten values with the same mean and the same standard deviation."""
    return {
        "the deliveries": MINUTES.astype(float),
        "their mirror image": 60.0 - MINUTES,
        "two groups": rescale([-10.6, -10.3, -10, -9.7, -9.4, 9.4, 9.7, 10, 10.3, 10.6]),
        "nine alike, one far off": rescale([-2, -1.5, -1, -0.5, 0, 0.5, 1, 1.5, 2, 24]),
    }


def month(rng):
    """400 simulated deliveries: quiet hours around 23 minutes, rush hours around 40."""
    return np.concatenate([rng.normal(23, 4, 240), rng.normal(40, 5, 160)])


def figure_bins(rng):
    x = month(rng)
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.3))
    for ax, width, title in zip(axes, (25, 4, 0.5), ("too wide", "about right", "too narrow")):
        ax.hist(x, bins=np.arange(0, 75 + width, width), color=C.blue, edgecolor="white", lw=0.4)
        ax.set(xlim=(5, 62), xlabel="minutes", title=f"bins of {width} min: {title}")
        ax.title.set_fontsize(11)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("deliveries")
    fig.tight_layout()
    save(fig, __file__, "bins")


def figure_centre():
    c = np.linspace(17, 43, 521)
    d = MINUTES[:, None] - c
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9))
    panels = (
        ("Sum of squared distances", (d**2).sum(0), 30, "lowest at the mean, 30", C.orange),
        ("Sum of plain distances", np.abs(d).sum(0), 27, "lowest from 26 to 28", C.aqua),
    )
    for ax, (title, cost, best, text, color) in zip(axes, panels):
        low = cost.min()
        top = cost.max()
        ax.plot(c, cost, color=color)
        ax.plot(best, low, "o", color=color)
        ax.annotate(
            text, (best, low), (best, low + 0.33 * (top - low)), ha="center", color=color,
            arrowprops={"arrowstyle": "->", "color": color},
        )  # fmt: skip
        inside = MINUTES[MINUTES < 43]
        ax.plot(inside, np.full(len(inside), low - 0.12 * (top - low)), "o", ms=5, color=C.blue)
        ax.set(title=title, xlabel="centre c in minutes", ylim=(low - 0.2 * (top - low), None))
    fig.tight_layout()
    save(fig, __file__, "centre")


def figure_lookalikes():
    fig, axes = plt.subplots(4, 1, figsize=(8, 5.6), sharex=True)
    for ax, (name, x) in zip(axes, lookalikes().items()):
        m, s = x.mean(), x.std(ddof=1)
        ax.axvspan(m - s, m + s, color=C.light, alpha=0.45, lw=0)
        ax.axvline(m, color=C.orange)
        ax.axvline(np.median(x), color=C.aqua, ls="--")
        ax.plot(x, np.zeros(10), "o", color=C.blue, ms=8, alpha=0.75)
        ax.set(ylim=(-1, 1), yticks=[], xlim=(0, 86))
        ax.spines["left"].set_visible(False)
        ax.grid(visible=False)
        ax.text(86, 0.25, name, ha="right", color=C.ink)
        ax.text(86, -0.6, f"$g_1 = {round(skewness(x), 2) + 0.0:.2f}$", ha="right", color=C.gray)
    axes[0].text(30.8, 1.15, "mean 30", color=C.orange)
    axes[0].text(26.2, 1.15, "median", color=C.aqua, ha="right")
    axes[0].text(41.4, 1.15, "mean ± s", color=C.gray)
    axes[-1].set_xlabel("minutes")
    axes[0].set_title("Same mean, same standard deviation", pad=24)
    save(fig, __file__, "lookalikes")


def figure_boxplot():
    x = np.sort(MINUTES)
    q1, med, q3 = np.quantile(x, [0.25, 0.5, 0.75])
    fig, ax = plt.subplots(figsize=(8, 3.3))
    ax.boxplot(
        x, orientation="horizontal", positions=[0], widths=0.5, patch_artist=True,
        boxprops={"facecolor": "#e4effc", "edgecolor": C.blue, "lw": 1.6},
        medianprops={"color": C.aqua, "lw": 2.5}, whiskerprops={"color": C.blue, "lw": 1.6},
        capprops={"color": C.blue, "lw": 1.6},
        flierprops={"marker": "o", "markerfacecolor": C.red, "markeredgecolor": C.red},
    )  # fmt: skip
    ax.plot(x, np.full(10, -0.75), "o", color=C.blue, ms=6, alpha=0.8)
    ax.text(17, -0.75, "the ten values", ha="right", va="center", color=C.blue)
    for value, y, text, color in (
        (q1, -0.44, "$Q_1$ = 23.25", C.ink),
        (med, 0.32, "median 27", C.aqua),
        (q3, -0.44, "$Q_3$ = 33.25", C.ink),
    ):
        ax.text(value, y, text, ha="center", color=color)
    ax.axvline(fences(x)[1], color=C.red, ls=":", lw=1.4)
    ax.text(fences(x)[1] - 0.4, 0.62, "fence 48.25", ha="right", color=C.red, fontsize=10)
    ax.text(55, 0.2, "55: beyond", ha="center", color=C.red)
    ax.text(17.6, 0, "whisker\nto 18", ha="right", va="center", color=C.gray, fontsize=10)
    ax.text(40.5, 0, "whisker\nto 40", va="center", color=C.gray, fontsize=10)
    ax.set(ylim=(-1.05, 0.95), xlim=(8, 60), yticks=[], xlabel="minutes")
    ax.set_title("The box holds the middle half")
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    save(fig, __file__, "boxplot")


def figure_quantiles():
    x = np.sort(MINUTES)
    p = np.linspace(0.001, 0.999, 1500)
    fig, ax = plt.subplots(figsize=(7.8, 4.7))
    ax.step(np.r_[12, x, 60], np.r_[0, np.arange(1, 11) / 10, 1], where="post", color=C.light, lw=2.5)
    for method, color, text, dy in (
        ("linear", C.orange, "linear (NumPy)\n41.5", 0.07),
        ("weibull", C.violet, "weibull\n53.5", -0.13),
    ):
        ax.plot(np.quantile(x, p, method=method), p, color=color, lw=1.8)
        value = np.quantile(x, 0.9, method=method)
        ax.plot(value, 0.9, "o", color=color)
        ax.text(value, 0.9 + dy, text, ha="center", va="center", color=color, fontsize=10)
    ax.axhline(0.9, color=C.gray, lw=1, ls="--")
    ax.text(12.3, 0.915, "90%", color=C.gray)
    ax.plot(x, np.arange(1, 11) / 10, "o", color=C.blue, ms=6)
    ax.text(33.5, 0.5, "steps: share of deliveries\nup to this time", color=C.gray, fontsize=10)
    ax.set(xlim=(12, 60), ylim=(0, 1.06), xlabel="minutes", ylabel="share $p$")
    ax.set_title("Two definitions of the same 90% quantile")
    save(fig, __file__, "quantiles")


def main():
    use_style()
    x = np.sort(MINUTES)
    n = len(x)
    print("sorted", x, "sum", x.sum(), "mean", x.mean(), "median", np.median(x))
    counts, edges = np.histogram(x, bins=range(10, 61, 10))
    print("bins", edges, counts, np.cumsum(counts) / n)
    print("means of two groups", LUNCH.mean(), EVENING.mean(), (LUNCH.mean() + EVENING.mean()) / 2)
    d = x - x.mean()
    print("squares", d**2, (d**2).sum(), "divided by n", x.var(), "by n-1", x.var(ddof=1), "s", x.std(ddof=1))
    print("sd divided by n", x.std(), "MAD", mad(x), "scaled", 1.4826 * mad(x))
    print("sum of distances from 27 and 30:", np.abs(x - 27).sum(), np.abs(x - 30).sum())
    print("quartiles", np.quantile(x, [0.25, 0.75]), "fences", fences(x))
    for method in METHODS:
        print(
            f"{method:16s}", {q: round(float(np.quantile(x, q, method=method)), 4) for q in (0.25, 0.75, 0.9)}
        )
    g1 = skewness(x)
    print("cubes", d**3, (d**3).sum(), f"g1 {g1:.4f}, G1 {g1 * sqrt(n * (n - 1)) / (n - 2):.4f}")
    for last in (35, 55, 550):
        y = np.append(x[:-1], last)
        z = (last - y.mean()) / y.std(ddof=1)
        robust = (last - np.median(y)) / (1.4826 * mad(y))
        iqr = np.subtract(*np.quantile(y, [0.75, 0.25]))
        print(f"last {last}: mean {y.mean()}, median {np.median(y)}, s {y.std(ddof=1):.3f}, IQR {iqr},"
              f" z {z:.3f}, robust z {robust:.2f}")  # fmt: skip
    print("largest possible z:", (n - 1) / sqrt(n))
    q3 = norm.ppf(0.75)
    print("flagged by the fences, normal:", 2 * norm.sf(q3 + 1.5 * 2 * q3), "exponential:", 0.25 * 3**-1.5)
    assert np.isclose(np.exp(-(log(4) + 1.5 * log(3))), 0.25 * 3**-1.5)
    for name, y in lookalikes().items():
        print(
            f"{name:24s} mean {y.mean():.2f} s {y.std(ddof=1):.3f} median {np.median(y):.2f} g1 {skewness(y):.3f}"
        )
    figure_bins(np.random.default_rng(3))
    figure_centre()
    figure_lookalikes()
    figure_boxplot()
    figure_quantiles()


if __name__ == "__main__":
    main()
