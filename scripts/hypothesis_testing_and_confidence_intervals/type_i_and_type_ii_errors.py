"""Numbers and figures for notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md.

python scripts/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up drug trial: reduction of blood pressure in mmHg, two groups of equal size.
SIGMA, DELTA = 10.0, 5.0


def z(q):
    return stats.norm.ppf(q)


def standard_error(n, sigma=SIGMA):
    """Standard error of the difference of two means with n observations each."""
    return sigma * np.sqrt(2 / n)


def power(delta, n, alpha=0.05, sigma=SIGMA):
    """Power of the two-sided z test for two groups of size n; at delta = 0 it equals alpha."""
    shift = np.asarray(delta) / standard_error(n, sigma)
    return stats.norm.cdf(shift - z(1 - alpha / 2)) + stats.norm.cdf(-shift - z(1 - alpha / 2))


def t_power(delta, n, alpha=0.05, sigma=SIGMA):
    """The same for the t test, in which sigma is estimated."""
    shift, df = delta / standard_error(n, sigma), 2 * n - 2
    critical = stats.t.ppf(1 - alpha / 2, df)
    return stats.nct.sf(critical, df, shift) + stats.nct.cdf(-critical, df, shift)


def sample_size(delta, goal=0.8, alpha=0.05, sigma=SIGMA):
    """Observations per group from the formula, not rounded."""
    return 2 * (z(1 - alpha / 2) + z(goal)) ** 2 * (sigma / delta) ** 2


def t_sample_size(delta, goal=0.8, alpha=0.05, sigma=SIGMA):
    n = 2
    while t_power(delta, n, alpha, sigma) < goal:
        n += 1
    return n


def mean_if_significant(delta, n):
    """Expected estimate among the studies that find a significant positive difference."""
    se = standard_error(n)
    cut = 1.96 - delta / se
    return delta + se * stats.norm.pdf(cut) / stats.norm.sf(cut)


def peeking(looks, repeats=200_000, seed=9):
    """Share of studies without any effect that are significant at one of the first k looks, k = 1..looks."""
    steps = np.random.default_rng(seed).normal(size=(repeats, looks))
    statistic = np.cumsum(steps, axis=1) / np.sqrt(np.arange(1, looks + 1))
    return np.maximum.accumulate(np.abs(statistic) > z(0.975), axis=1).mean(axis=0)


def draw_distributions():
    fig, axes = plt.subplots(2, 1, figsize=(8, 5.6), sharex=True)
    x = np.linspace(-9, 15, 1200)
    for ax, n in zip(axes, (20, 63), strict=True):
        se = standard_error(n)
        cut = 1.96 * se
        null, true = stats.norm.pdf(x, 0, se), stats.norm.pdf(x, DELTA, se)
        ax.fill_between(x[x > cut], true[x > cut], color=C.blue, alpha=0.2, lw=0)
        ax.fill_between(x[x <= cut], true[x <= cut], color=C.orange, alpha=0.25, lw=0)
        for side in (x <= -cut, x >= cut):
            ax.fill_between(x[side], null[side], color=C.red, alpha=0.8, lw=0)
        ax.plot(x, null, color=C.gray)
        ax.plot(x, true, color=C.blue)
        ax.axvline(cut, color=C.ink, lw=1.2, ls="--")
        top = null.max()
        ax.text(cut + 0.15, 1.13 * top, f"rejected from {cut:.1f} on", color=C.ink, va="center", fontsize=10)
        ax.text(-1.2 * se - 0.4, 0.8 * top, "no difference", color=C.gray, ha="right")
        ax.text(
            DELTA + 1.2 * se + 0.4, 0.6 * top, f"true difference 5\npower {power(DELTA, n):.0%}", color=C.blue
        )
        ax.set(ylim=(0, 1.25 * top), yticks=[], title=f"{n} patients per group")
        ax.grid(False)
        ax.spines["left"].set_visible(False)
    axes[0].text(3.4, 0.028, "missed", color="#b34a12", ha="center")
    axes[1].text(2.35, 0.012, "missed", color="#b34a12", ha="center", fontsize=9)
    axes[1].set_xlabel("observed difference of the group means (mmHg)")
    fig.tight_layout()
    save(fig, __file__, "distributions")


def draw_power():
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.3))
    ax = axes[0]
    delta = np.linspace(-10, 10, 500)
    for n, color, at in [(20, C.orange, (7.4, 48)), (63, C.blue, (4.6, 66)), (200, C.violet, (0.2, 88))]:
        ax.plot(delta, 100 * power(delta, n), color=color)
        ax.text(*at, f"$n={n}$", color=color, ha="center" if n == 200 else "left")
    ax.axhline(5, color=C.red, lw=1.2, ls="--")
    ax.text(-9.9, 7, r"$\alpha$", color=C.red)
    ax.set(
        title="Power depends on the truth",
        xlabel="true difference (mmHg)",
        ylabel="chance of rejecting, percent",
        ylim=(0, 102),
    )
    ax = axes[1]
    alpha = np.linspace(0.0005, 0.3, 400)
    for n, color, at in [
        (20, C.orange, (0.09, 0.55)),
        (40, C.aqua, (0.07, 0.35)),
        (63, C.blue, (0.055, 0.06)),
    ]:
        ax.plot(alpha, 1 - power(DELTA, n, alpha), color=color)
        ax.text(*at, f"$n={n}$", color=color)
    ax.plot(0.05, 1 - power(DELTA, 63), "o", color=C.blue)
    ax.annotate(
        "usual target",
        (0.053, 0.2),
        (0.17, 0.265),
        color=C.gray,
        arrowprops={"arrowstyle": "->", "color": C.gray},
    )
    ax.set(
        title="One error is traded for the other",
        xlabel=r"level $\alpha$",
        ylabel=r"$\beta$ for a true difference of 5",
        xlim=(0, 0.3),
        ylim=(0, 1),
    )
    fig.tight_layout()
    save(fig, __file__, "power")


def draw_exaggeration():
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9), sharex=True, sharey=True)
    bins = np.arange(-8, 19, 0.5)
    for ax, n in zip(axes, (20, 63), strict=True):
        se = standard_error(n)
        found = np.random.default_rng(n).normal(DELTA, se, 10_000)
        significant = np.abs(found) > 1.96 * se
        ax.hist(found, bins, color=C.light)
        ax.hist(found[significant], bins, color=C.blue)
        ax.axvline(DELTA, color=C.ink, lw=1.3, ls="--")
        mean = found[significant].mean()
        ax.axvline(mean, color=C.red, lw=1.6)
        side = "left"
        ax.text(
            mean + 0.3, 1130, f"mean of the\nsignificant ones: {mean:.1f}", color=C.red, ha=side, va="center"
        )
        ax.text(DELTA - 0.3, 1200, "truth: 5", ha="right", va="center", color=C.ink)
        ax.set(title=f"{n} patients per group", xlabel="observed difference (mmHg)", xlim=(-8, 18))
        print(f"n={n}: {significant.mean():.3f} of 10,000 studies significant, their mean {mean:.2f}")
    axes[0].set(ylabel="simulated studies", ylim=(0, 1290))
    fig.tight_layout()
    save(fig, __file__, "exaggeration")


def draw_peeking():
    rate = 100 * peeking(20)
    looks = np.arange(1, 21)
    fig, ax = plt.subplots(figsize=(7.2, 4))
    ax.plot(looks, rate, "o-", color=C.red, ms=5)
    ax.axhline(5, color=C.gray, lw=1.2, ls="--")
    ax.text(20, 5.5, "promised: 5%", color=C.gray, ha="right")
    for k in (1, 5, 10, 20):
        ax.text(k + 0.1, rate[k - 1] - 1.7, f"{rate[k - 1]:.0f}%", color=C.red, ha="left")
    ax.set(
        title="Stopping at the first significant look",
        xlabel="number of equally spaced looks",
        ylabel="false alarms in percent",
        ylim=(0, 28),
        xticks=[1, 5, 10, 15, 20],
    )
    save(fig, __file__, "peeking")


def main():
    use_style()
    for n in (20, 63):
        se = standard_error(n)
        print(f"n={n}: SE {se:.4f}, threshold {1.96 * se:.4f}, distance {1.96 - DELTA / se:.4f}")
        print(f"   power {power(DELTA, n):.4f}, with t {t_power(DELTA, n):.4f}")
        print(
            f"   other tail {stats.norm.cdf(-1.96 - DELTA / se):.5f}, mean if significant {mean_if_significant(5, n):.3f}"
        )
    print("quantiles", z(0.975), z(0.8), z(0.9), z(0.95), "squared sum", (z(0.975) + z(0.8)) ** 2)
    for delta in (10, 5, 2.5):
        print(
            delta,
            [
                (goal, round(sample_size(delta, goal), 2), t_sample_size(delta, goal))
                for goal in (0.8, 0.9, 0.95)
            ],
        )
    print("one sample", sample_size(5) / 2, "one-sided", 2 * (z(0.95) + z(0.8)) ** 2 * 4)
    for alpha in (0.001, 0.01, 0.10):
        print(f"n=20, alpha={alpha}: power {power(5, 20, alpha):.4f}")
    print("sigma=12, n=63:", power(5, 63, sigma=12))
    print("cross-over with correlation 0.6: sd", 10 * np.sqrt(0.8), "n", (z(0.975) + z(0.8)) ** 2 * 80 / 25)
    print("clusters of 10, correlation 0.05: factor", 1 + 9 * 0.05, "n", 1.45 * sample_size(5))
    rate = peeking(20)
    print("peeking, 1, 2, 5, 10, 20 looks:", rate[[0, 1, 4, 9, 19]])
    draw_distributions()
    draw_power()
    draw_exaggeration()
    draw_peeking()


if __name__ == "__main__":
    main()
