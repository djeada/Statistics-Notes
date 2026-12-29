"""Numbers and figures for notes/random_variables_and_distributions/statistical_moments.md.

python scripts/random_variables_and_distributions/statistical_moments.py
"""

import sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Results in euros and their probabilities. All four have mean 0 and standard deviation 30.
GAMES = {
    "coin": {-30: F(1, 2), 30: F(1, 2)},
    "ticket": {-10: F(9, 10), 90: F(1, 10)},
    "insurer": {-90: F(1, 10), 10: F(9, 10)},
    "quiet": {-90: F(1, 18), 0: F(16, 18), 90: F(1, 18)},
}
# The ten made-up pizza deliveries of notes/foundations/descriptive_statistics.md, in minutes.
DELIVERIES = np.array([26, 34, 21, 55, 23, 28, 40, 18, 31, 24])
LOGNORMAL = stats.lognorm(1)  # exp(Z) with a standard normal Z


def raw(game, k):
    return sum(p * F(x) ** k for x, p in game.items())


def central(game, k):
    mean = raw(game, 1)
    return sum(p * (x - mean) ** k for x, p in game.items())


def shape(game):
    """Skewness and kurtosis. The standard deviation is assumed to be a whole number."""
    sd = F(round(float(central(game, 2)) ** 0.5))
    return central(game, 3) / sd**3, central(game, 4) / sd**4


def sample_shape(x):
    """g1 and the kurtosis of data, both with sums divided by n."""
    d = x - x.mean()
    return (d**3).mean() / (d**2).mean() ** 1.5, (d**4).mean() / (d**2).mean() ** 2


def sample_skewness_bands(draw, sizes, repetitions=1000):
    """5%, 50% and 95% quantiles of the sample skewness for each sample size."""
    return np.array(
        [np.quantile(stats.skew(draw((repetitions, n)), axis=1), [0.05, 0.5, 0.95]) for n in sizes]
    )


def mgf_estimate(x, t):
    return np.exp(np.outer(t, x)).mean(axis=1)


def games_figure():
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.7), sharey=True)
    colors = (C.gray, C.orange, C.blue, C.violet)
    names = ("toss a coin", "buy a ticket", "insure a stranger", "the quiet game")
    for ax, game, color, name in zip(axes, GAMES.values(), colors, names, strict=True):
        ax.bar(list(game), [float(p) for p in game.values()], width=9, color=color, alpha=0.75)
        for x, p in game.items():
            ax.text(x, float(p) + 0.02, f"{float(p):.2g}", ha="center", color=color, weight="bold")
        skew, kurt = shape(game)
        ax.set_title(name)
        ax.set_xlabel(
            f"euros\n\nskewness {float(skew):.2f}\nkurtosis {float(kurt):.2f}".replace("-", "−"), color=C.ink
        )
        ax.set(xlim=(-112, 112), ylim=(0, 1.02), xticks=[-90, -30, 0, 30, 90])
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("probability")
    fig.tight_layout()
    save(fig, __file__, "games")


def kurtosis_figure():
    z = np.linspace(-7, 7, 1401)
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.2))
    root = np.sqrt(3)
    for x, color, name, a, b in (
        (stats.uniform(-root, 2 * root), C.aqua, "uniform", (-2.0, 0.33), (0, 1.75, "uniform\narea 1.8")),
        (stats.norm(), C.blue, "normal", (1.95, 0.12), (-3.4, 1.0, "normal\narea 3")),
        (
            stats.laplace(scale=1 / np.sqrt(2)),
            C.orange,
            "Laplace",
            (0.42, 0.48),
            (5.6, 0.75, "Laplace\narea 6"),
        ),
    ):
        left.plot(z, x.pdf(z), color=color)
        right.plot(z, z**4 * x.pdf(z), color=color)
        left.text(*a, name, color=color, weight="bold", ha="right" if name == "uniform" else "left")
        right.text(b[0], b[1], b[2], color=color, weight="bold", ha="center")
    left.set(
        title="Three densities with the same variance",
        xlabel="z",
        ylabel="f(z)",
        xlim=(-4.5, 4.5),
        ylim=(0, 0.75),
    )
    right.set(
        title="Where their fourth moments come from",
        xlabel="z",
        ylabel="z⁴ f(z)",
        xlim=(-7, 7),
        ylim=(0, 2.7),
    )
    fig.tight_layout()
    save(fig, __file__, "kurtosis")


def samples_figure():
    rng = np.random.default_rng(8)
    sizes = np.array([10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10_000])
    normal = sample_skewness_bands(rng.standard_normal, sizes)
    skewed = sample_skewness_bands(lambda size: np.exp(rng.standard_normal(size)), sizes)
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.3), sharex=True)
    truth = float(LOGNORMAL.stats("s"))
    for ax, bands, color, true in ((axes[0], normal, C.blue, 0), (axes[1], skewed, C.orange, truth)):
        ax.fill_between(sizes, bands[:, 0], bands[:, 2], color=color, alpha=0.22, lw=0)
        ax.semilogx(sizes, bands[:, 1], "o-", ms=4.5, color=color)
        ax.axhline(true, color=C.ink, lw=1.2, ls="--")
        ax.set_xlabel("sample size")
        ax.set_xticks([10, 100, 1000, 10_000], ["10", "100", "1,000", "10,000"])
    axes[0].set(ylabel="skewness of the sample", ylim=(-1.6, 1.6), title="normal population")
    axes[0].text(10_000, 0.12, "true value 0", ha="right")
    n = np.linspace(10, 110, 100)
    axes[1].plot(n, (n - 2) / np.sqrt(n - 1), color=C.gray, lw=1.4)
    axes[1].text(105, 10.6, "largest value a\nsample can have", color=C.gray, ha="right", va="bottom")
    axes[1].text(10_000, truth + 0.25, f"true value {truth:.2f}", ha="right")
    axes[1].set(ylim=(-0.3, 12.6), title="log-normal population")
    fig.tight_layout()
    save(fig, __file__, "samples")
    return dict(zip(sizes.tolist(), np.round(skewed, 2).tolist(), strict=True))


def mgf_figure():
    rng = np.random.default_rng(4)
    t = np.linspace(-1.5, 0.93, 244)
    fig, ax = plt.subplots(figsize=(8, 4.6))
    for _ in range(12):
        ax.plot(t, mgf_estimate(rng.exponential(size=10_000), t), color=C.orange, lw=0.9, alpha=0.8)
    ax.plot(t, 1 / (1 - t), color=C.blue, lw=2.4)
    near = np.array([-0.75, 1.0])
    ax.plot(near, 1 + near, color=C.gray, ls="--", lw=1.3)
    ax.plot(0, 1, "o", color=C.blue)
    ax.text(-0.9, 1.7, "slope at 0 is\nthe mean, 1", color=C.gray)
    ax.text(0.77, 10.2, "exact: 1/(1 − t)", color=C.blue, ha="right", weight="bold")
    ax.text(
        0.77,
        8.9,
        "twelve estimates, each\nfrom 10,000 draws",
        color=C.orange,
        ha="right",
        weight="bold",
        va="top",
    )
    ax.set(
        xlabel="t",
        ylabel="M(t)",
        ylim=(0, 12),
        xlim=(-1.5, 1),
        title="The moment-generating function of an exponential variable",
    )
    save(fig, __file__, "mgf")


def main():
    use_style()
    for name, game in GAMES.items():
        moments = [central(game, k) for k in (2, 3, 4)]
        skew, kurt = shape(game)
        print(f"{name:8} mean {raw(game, 1)}, central moments {[str(m) for m in moments]}, {skew} {kurt}")
    prize = {0: F(9, 10), 100: F(1, 10)}
    print("prize without the price, raw moments:", [int(raw(prize, k)) for k in (1, 2, 3)])
    flat = 0.99 / 3 + 0.01 * 100, 0.99 / 5 + 0.01 * 10_000
    print(f"flat top with rare values at +-10: kurtosis {flat[1] / flat[0] ** 2:.1f}")

    d = DELIVERIES - DELIVERIES.mean()
    print("deliveries: means of powers", [float((d**k).mean()) for k in (2, 3, 4)])
    print("largest share of the fourth powers:", (d**4).max() / (d**4).sum())
    print("g1, kurtosis:", np.round(sample_shape(DELIVERIES), 2))
    print("corrected:", stats.skew(DELIVERIES, bias=False), stats.kurtosis(DELIVERIES, bias=False))
    print("log-normal skewness, excess:", LOGNORMAL.stats("sk"))

    rng = np.random.default_rng(12)
    at = np.array([mgf_estimate(rng.exponential(size=10_000), np.array([0.3, 0.9])) for _ in range(2000)])
    print("M(0.3) =", 1 / 0.7, "estimates 5-50-95%:", np.quantile(at[:, 0], [0.05, 0.5, 0.95]))
    print("M(0.9) = 10, estimates 5-50-95%:", np.quantile(at[:, 1], [0.05, 0.5, 0.95]))
    print("share of the estimates below 10:", (at[:, 1] < 10).mean())

    games_figure()
    kurtosis_figure()
    print("sample skewness, 5-50-95%:", samples_figure())
    mgf_figure()


if __name__ == "__main__":
    main()
