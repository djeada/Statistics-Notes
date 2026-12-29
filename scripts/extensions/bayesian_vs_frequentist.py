"""Numbers and figures for notes/extensions/bayesian_vs_frequentist.md.

A basketball player hits 9 of 12 free throws (made up). What is his hit rate p?
"""

import sys
from math import comb
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import beta, binom, binomtest, nbinom, norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

HITS, SHOTS = 9, 12
FLAT, CLUB = (1, 1), (12, 12)  # Beta priors: every rate alike; the other players of the club
CANDIDATES = np.array([0.4, 0.5, 0.6, 0.7, 0.8])
WEIGHTS = np.array([0.25, 0.30, 0.25, 0.15, 0.05])  # share of players with these rates


def posterior(prior, hits=HITS, shots=SHOTS):
    return beta(prior[0] + hits, prior[1] + shots - hits)


def credible(prior, hits=HITS, shots=SHOTS):
    return posterior(prior, hits, shots).ppf([0.025, 0.975])


def exact(hits, shots):
    """Clopper-Pearson 95% confidence interval."""
    low = beta.ppf(0.025, hits, shots - hits + 1) if hits else 0.0
    high = beta.ppf(0.975, hits + 1, shots - hits) if hits < shots else 1.0
    return np.array([low, high])


def coverage(p, interval, shots=SHOTS):
    """Exact probability that the interval contains p, for a player whose rate is p."""
    ends = np.array([interval(k, shots) for k in range(shots + 1)])
    inside = (ends[:, 0] <= np.asarray(p)[..., None]) & (np.asarray(p)[..., None] <= ends[:, 1])
    return np.sum(inside * binom.pmf(np.arange(shots + 1), shots, np.asarray(p)[..., None]), axis=-1)


def figure_update():
    p = np.linspace(0, 1, 501)
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.2), sharey=True)
    likelihood = beta.pdf(p, HITS + 1, SHOTS - HITS + 1)  # scaled to area 1
    for ax, prior, title in zip(
        axes, (FLAT, CLUB), ("Every rate alike before the shots", "Knowing the club")
    ):
        ax.plot(p, beta.pdf(p, *prior), color=C.gray, ls="--")
        if prior == CLUB:
            ax.plot(p, likelihood, color=C.blue)
        ax.plot(p, posterior(prior).pdf(p), color=C.orange, lw=2.6)
        low, high = credible(prior)
        inside = (p >= low) & (p <= high)
        ax.fill_between(p[inside], posterior(prior).pdf(p[inside]), color=C.orange, alpha=0.15, lw=0)
        ax.set(xlabel="hit rate p", xlim=(0, 1), ylim=(0, 5.6), title=title)
    axes[0].text(0.03, 1.12, "prior", color=C.gray)
    axes[0].text(
        0.52, 3.4, "posterior,\nsame shape as\nthe likelihood", color=C.orange, ha="right", va="center"
    )
    axes[1].text(0.38, 3.6, "prior:\nother players", color=C.gray, ha="right", va="center")
    axes[1].text(0.9, 3.0, "likelihood:\n9 of 12", color=C.blue, va="center", ha="center")
    axes[1].text(0.59, 5.0, "posterior", color=C.orange, ha="center")
    axes[0].set_ylabel("density")
    fig.tight_layout()
    save(fig, __file__, "update")


def figure_meaning(rng):
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.8))
    ax, p = axes[0], 0.6
    missed = 0
    for i, k in enumerate(np.random.default_rng(6).binomial(SHOTS, p, 50)):
        low, high = exact(k, SHOTS)
        hit = low <= p <= high
        missed += not hit
        ax.plot([low, high], [i, i], color=C.blue if hit else C.red, lw=2)
        ax.plot(k / SHOTS, i, "o", ms=3, color=C.blue if hit else C.red)
    ax.plot([p, p], [-1, 50.5], color=C.ink, lw=1.4)
    ax.text(p, 51.5, "one player, p = 0.6", ha="center")
    ax.set(xlim=(0, 1), ylim=(-1, 55), yticks=[], xlabel="hit rate", title="Fixed p, many series of shots")
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    players = rng.beta(*CLUB, 400_000)
    same = players[rng.binomial(SHOTS, players) == HITS]
    ax = axes[1]
    ax.hist(same, bins=np.arange(0, 1.001, 0.02), density=True, color=C.orange, alpha=0.45)
    x = np.linspace(0, 1, 401)
    ax.plot(x, posterior(CLUB).pdf(x), color=C.orange)
    low, high = credible(CLUB)
    ax.plot([low, high], [-0.13, -0.13], color=C.ink, lw=4, solid_capstyle="butt")
    ax.text((low + high) / 2, 5.25, "95% of them lie between 0.42 and 0.74", ha="center", fontsize=10)
    ax.text(0.76, 3.3, "posterior", color=C.orange)
    ax.set(xlim=(0, 1), ylim=(-0.25, 5.7), xlabel="hit rate", title="Fixed result, many players", yticks=[])
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    save(fig, __file__, "meaning")
    return missed, len(same), np.mean((same >= low) & (same <= high)), np.mean(same <= 0.5)


def figure_coverage():
    p = np.linspace(0.001, 0.999, 1997)
    fig, ax = plt.subplots(figsize=(8.2, 4.5))
    density = beta.pdf(p, *CLUB)
    ax.fill_between(p, 35 * density / density.max(), color=C.light, alpha=0.6, lw=0)
    ax.text(0.5, 9, "where the players\nof the club are", ha="center", va="center", color=C.gray, fontsize=10)
    for interval, color in ((exact, C.blue), (lambda k, n: credible(CLUB, k, n), C.orange)):
        ax.plot(p, 100 * coverage(p, interval), color=color, lw=1.8)
    ax.axhline(95, color=C.ink, ls="--", lw=1.2)
    ax.text(0.02, 102.5, "exact confidence interval: never below 95%", color=C.blue, fontsize=10.5)
    ax.text(0.79, 60, "credible interval\nwith the club prior", color=C.orange, fontsize=10.5)
    ax.set(
        ylim=(0, 110),
        xlim=(0, 1),
        xlabel="true hit rate p of the player",
        ylabel="intervals that contain p, in percent",
    )
    ax.set_title("What each interval promises")
    save(fig, __file__, "coverage")


def main():
    use_style()
    likelihood = binom.pmf(HITS, SHOTS, CANDIDATES)
    product = WEIGHTS * likelihood
    for row in zip(CANDIDATES, WEIGHTS, likelihood, product, product / product.sum()):
        print(" ".join(f"{v:8.4f}" for v in row))
    print("sum of products", product.sum())

    print(
        "confidence interval, exact",
        exact(HITS, SHOTS),
        "Wilson",
        binomtest(HITS, SHOTS).proportion_ci(method="wilson"),
    )
    for name, prior in (("flat", FLAT), ("club", CLUB), ("Jeffreys", (0.5, 0.5))):
        d = posterior(prior)
        print(f"{name}: prior sd {beta.std(*prior):.3f}, posterior Beta{d.args}, mean {d.mean():.4f},"
              f" interval {credible(prior).round(3)}, P(p <= 0.5) {d.cdf(0.5):.4f}")  # fmt: skip

    print("p-value, twelve shots planned", binom.sf(HITS - 1, SHOTS, 0.5))
    print("p-value, shooting until the third miss", nbinom.sf(HITS - 1, 3, 0.5))
    factor = binom.pmf(HITS, SHOTS, 0.5) * (SHOTS + 1)
    print(
        f"p = 0.5 against a flat alternative: ratio {factor:.4f}, probability of p = 0.5: {factor / (1 + factor):.4f}"
    )
    print("combinations", comb(12, 9))

    for shots in (12, 120, 1200):
        hits = 3 * shots // 4
        print(shots, "exact", exact(hits, shots).round(3), "flat", credible(FLAT, hits, shots).round(3),
              "club", credible(CLUB, hits, shots).round(3), "means", posterior(FLAT, hits, shots).mean().round(3),
              posterior(CLUB, hits, shots).mean().round(3))  # fmt: skip

    def club(k, n):
        return credible(CLUB, k, n)

    grid = np.linspace(0.001, 0.999, 1997)
    print("lowest coverage of the exact interval", coverage(grid, exact).min())
    for p in (0.5, 0.6, 0.75, 0.9):
        print(f"coverage at p={p}: exact {coverage(p, exact):.3f}, club {coverage(p, club):.3f}")
    weights = beta.pdf(grid, *CLUB)
    print("club interval, averaged over the club", np.average(coverage(grid, club), weights=weights))

    mean, n, sigma = 4.79, 100, 2
    precision = 1 + n / sigma**2
    post = (5 + n / sigma**2 * mean) / precision
    print("mean: posterior", post, precision**-0.5, norm.interval(0.95, post, precision**-0.5),
          "confidence", norm.interval(0.95, mean, sigma / n**0.5))  # fmt: skip

    missed, players, inside, below = figure_meaning(np.random.default_rng(4))
    print(
        f"{missed} of 50 intervals miss; {players} simulated players with 9 of 12, {inside:.3f} inside, {below:.3f} below one half"
    )
    figure_update()
    figure_coverage()


if __name__ == "__main__":
    main()
