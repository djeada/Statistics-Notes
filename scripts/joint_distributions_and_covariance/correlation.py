"""Numbers and figures for notes/joint_distributions_and_covariance/correlation.md."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import kendalltau, norm, rankdata, spearmanr, t

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Seven made-up days: temperature in degrees Celsius and portions of ice cream sold.
TEMPERATURE = np.array([14, 16, 18, 20, 22, 24, 26])
SOLD = np.array([20, 35, 30, 50, 45, 70, 65])
TYPO = np.array([20, 35, 30, 50, 45, 70, 650])  # the last value with one zero too many
DOUBLING = 2 ** np.arange(1, 8)
ARCH = np.array([10, 30, 45, 50, 45, 30, 10])


def pearson(x, y):
    a, b = x - np.mean(x), y - np.mean(y)
    return np.sum(a * b) / np.sqrt(np.sum(a**2) * np.sum(b**2))


def spearman(x, y):
    """Pearson's coefficient of the ranks; equal values share the mean of their ranks."""
    return pearson(rankdata(x), rankdata(y))


def pairs(x, y):
    """Number of pairs of points with the same order in x and y, and with opposite order."""
    i, j = np.triu_indices(len(x), 1)
    sign = np.sign((x[i] - x[j]) * (y[i] - y[j]))
    return int(np.sum(sign > 0)), int(np.sum(sign < 0))


def test_of_zero(r, n):
    """t statistic and two-sided p-value for the hypothesis that the population correlation is 0."""
    statistic = r * np.sqrt((n - 2) / (1 - r**2))
    return statistic, 2 * t.sf(abs(statistic), n - 2)


def fisher_interval(r, n, level=0.95):
    half = norm.ppf((1 + level) / 2) / np.sqrt(n - 3)
    return np.tanh(np.arctanh(r) - half), np.tanh(np.arctanh(r) + half)


def coefficients(x, y):
    return pearson(x, y), spearmanr(x, y).statistic, kendalltau(x, y).statistic


def with_correlation(x, shape, r=0.8, mean=5, sd=2):
    """y with the given mean, standard deviation and correlation to x; what is left over has the given shape."""
    zx = (x - x.mean()) / x.std(ddof=1)
    rest = shape - shape.mean() - np.sum(shape * zx) / np.sum(zx**2) * zx
    return mean + sd * (r * zx + np.sqrt(1 - r**2) * rest / rest.std(ddof=1))


def four_sets():
    """Four data sets of ten points with the same means, standard deviations and Pearson correlation."""
    x = np.arange(1.0, 11)
    scatter = np.array([0.3, -1.0, 1.2, -0.4, -0.9, 1.1, 0.4, -1.3, 0.9, -0.3])
    two = np.array([0.0, 0.7, 1.4, 2.1, 2.8, 7.2, 7.9, 8.6, 9.3, 10.0])
    two = 5.5 + (two - two.mean()) * x.std(ddof=1) / two.std(ddof=1)
    within = np.tile([2.0, 1.2, -0.3, -0.7, -2.2], 2)
    return [
        ("a noisy line", x, with_correlation(x, scatter)),
        ("a curve", x, with_correlation(x, -((x - 5.5) ** 2))),
        ("a line and one mistake", x, with_correlation(x, 1.0 * (x == 9))),
        ("two groups", two, with_correlation(two, within)),
    ]


def label(values):
    r, rs, tau = (f"{v:.2f}".replace("-0.00", "0.00") for v in values)
    return f"Pearson {r}\nSpearman {rs}\nKendall {tau}"


def figure_clouds():
    rng = np.random.default_rng(8)
    fig, axes = plt.subplots(1, 4, figsize=(11, 3.1), sharex=True, sharey=True, layout="constrained")
    for ax, r in zip(axes, (0, 0.3, 0.6, 0.93)):
        x = rng.normal(size=200)
        y = with_correlation(x, rng.normal(size=200), r, 0, 1)
        ax.plot(x, y, "o", markersize=4, color=C.blue, alpha=0.6, markeredgewidth=0)
        ax.set(title=f"$r={r}$", aspect="equal", xlim=(-3.5, 3.5), ylim=(-3.5, 3.5), xticks=(-2, 0, 2))
        ax.set_yticks((-2, 0, 2))
    axes[0].set_ylabel("$y$ (standard units)")
    fig.supxlabel("$x$ (standard units), simulated", color=C.gray, fontsize=11)
    save(fig, __file__, "clouds")


def figure_four_cases():
    cases = [
        ("Seven days", SOLD),
        ("One typing error", TYPO),
        ("Doubling every 2 degrees", DOUBLING),
        ("Too cold, too hot", ARCH),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(8.6, 6.4), sharex=True, layout="constrained")
    for ax, (title, y) in zip(axes.flat, cases):
        ax.plot(TEMPERATURE, y, "o", color=C.blue)
        ax.set(title=title, xlim=(13, 27), xticks=TEMPERATURE)
        ax.set_ylim(-0.04 * y.max(), 1.12 * y.max())
        low = title == "Too cold, too hot"
        x, height, side = (20, 0.10, "center") if low else (13.5, 0.95, "left")
        ax.text(
            x,
            height,
            label(coefficients(TEMPERATURE, y)),
            transform=ax.get_xaxis_transform(),
            va="bottom" if low else "top",
            ha=side,
            multialignment="left",
        )
    axes[1, 0].set_xlabel("temperature (°C)")
    axes[1, 1].set_xlabel("temperature (°C)")
    axes[0, 0].set_ylabel("portions sold")
    axes[1, 0].set_ylabel("portions sold")
    save(fig, __file__, "four_cases")


def figure_same_r():
    fig, axes = plt.subplots(2, 2, figsize=(8.6, 6.8), sharex=True, sharey=True, layout="constrained")
    for ax, (title, x, y) in zip(axes.flat, four_sets()):
        slope, intercept = np.polyfit(x, y, 1)
        ends = np.array([0, 11])
        ax.plot(ends, intercept + slope * ends, color=C.orange)
        ax.plot(x, y, "o", color=C.blue)
        ax.text(0.03, 0.97, label(coefficients(x, y)), transform=ax.transAxes, va="top")
        ax.set(title=title.capitalize(), xlim=(0, 11), ylim=(-0.5, 11))
    for ax in axes[1]:
        ax.set_xlabel("$x$")
    for ax in axes[:, 0]:
        ax.set_ylabel("$y$")
    save(fig, __file__, "same_r")


def main():
    use_style()
    a, b = TEMPERATURE - TEMPERATURE.mean(), SOLD - SOLD.mean()
    print("sums: products", np.sum(a * b), "x", np.sum(a**2), "y", np.sum(b**2))
    r, n = pearson(TEMPERATURE, SOLD), len(SOLD)
    print(f"r {r:.4f}, r^2 {r**2:.3f}, angle {np.degrees(np.arccos(r)):.1f} degrees")
    print("ranks:", rankdata(SOLD), "pairs in the same and in the opposite order:", pairs(TEMPERATURE, SOLD))
    print("t = {:.2f}, p = {:.4f}".format(*test_of_zero(r, n)))
    print("95% interval: {:.2f} to {:.2f}".format(*fisher_interval(r, n)))
    storm = np.append(TEMPERATURE, 28), np.append(SOLD, 5)
    cases = {
        "seven days": (TEMPERATURE, SOLD),
        "typing error": (TEMPERATURE, TYPO),
        "doubling": (TEMPERATURE, DOUBLING),
        "arch": (TEMPERATURE, ARCH),
        "thunderstorm": storm,
        "three middle days": (TEMPERATURE[2:5], SOLD[2:5]),
        **{title: (x, y) for title, x, y in four_sets()},
    }
    for title, (x, y) in cases.items():
        print(f"{title:24}", "  ".join(f"{v:.3f}" for v in coefficients(x, y)))
    for title, x, y in four_sets():
        print(title, "y =", y.round(1), "slope and intercept", np.polyfit(x, y, 1).round(3))
    figure_clouds()
    figure_four_cases()
    figure_same_r()


if __name__ == "__main__":
    main()
