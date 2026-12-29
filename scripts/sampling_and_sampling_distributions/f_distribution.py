"""Numbers and figures for notes/sampling_and_sampling_distributions/f_distribution.md.

python scripts/sampling_and_sampling_distributions/f_distribution.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Weights in grams of bags of coffee filled by two made-up machines.
OLD_MACHINE = (251, 248, 254, 247, 250, 256)
NEW_MACHINE = (250, 249, 252, 250, 249)
# Made-up yields of three varieties on three plots each.
GROUPS = ((1, 3, 5), (4, 5, 6), (5, 8, 8))


def variance_ratio(x, y):
    """Ratio of the sample variances with its two degrees of freedom."""
    return np.var(x, ddof=1) / np.var(y, ddof=1), len(x) - 1, len(y) - 1


def two_sided(ratio, d1, d2):
    law = stats.f(d1, d2)
    return min(1.0, 2 * min(law.cdf(ratio), law.sf(ratio)))


def ratio_interval(ratio, d1, d2, level=0.95):
    """Confidence interval for sigma_1^2 / sigma_2^2 from normal data."""
    law = stats.f(d1, d2)
    return ratio / law.ppf((1 + level) / 2), ratio / law.ppf((1 - level) / 2)


def anova(groups):
    """Between and within sums of squares and the F statistic."""
    means = np.array([np.mean(g) for g in groups])
    sizes = np.array([len(g) for g in groups])
    grand = np.average(means, weights=sizes)
    between = np.sum(sizes * (means - grand) ** 2)
    within = sum(np.sum((np.asarray(g) - m) ** 2) for g, m in zip(groups, means, strict=True))
    k, total = len(groups), sizes.sum()
    return between, within, (between / (k - 1)) / (within / (total - k))


def false_alarms(rng, draw, n, repetitions=20_000):
    """How often a 5% test rejects although all groups are equal: variance ratio, then ANOVA of three."""
    x = draw(rng, (3, repetitions, n))
    variances, means = x.var(axis=2, ddof=1), x.mean(axis=2)
    low, high = stats.f(n - 1, n - 1).ppf([0.025, 0.975])
    ratio = variances[0] / variances[1]
    f = n * means.var(axis=0, ddof=1) / variances.mean(axis=0)
    return np.mean((ratio < low) | (ratio > high)), np.mean(f > stats.f(2, 3 * n - 3).ppf(0.95))


def figure_machines():
    law, x = stats.f(5, 4), np.linspace(0.001, 12, 1200)
    low, high = law.ppf([0.025, 0.975])
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(x, law.pdf(x), color=C.blue)
    for part in (x <= low, x >= high):
        ax.fill_between(x[part], law.pdf(x[part]), color=C.red, lw=0)
    ax.plot([8, 8], [0, 0.09], color=C.ink, lw=1.5)
    ax.text(8, 0.1, "our machines: 8", ha="center", color=C.ink)
    ax.plot([2, 2], [0, law.pdf(2)], color=C.gray, lw=1.2, ls="--")
    ax.text(2.1, 0.03, "mean 2", color=C.gray)
    ax.text(0.3, 0.06, "below 0.14", color=C.red)
    ax.annotate(
        "beyond 9.36",
        (9.7, 0.012),
        (10.6, 0.055),
        ha="center",
        color=C.red,
        arrowprops={"arrowstyle": "->", "color": C.red},
    )
    ax.set(xlabel="ratio of the two sample variances", ylabel="density", xlim=(0, 12), ylim=(0, 0.66))
    save(fig, __file__, "machines")


def figure_densities():
    x = np.linspace(0.001, 4, 800)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    for (d1, d2), color, place in (
        ((2, 6), C.red, (0.05, 1.02)),
        ((5, 4), C.blue, (2.85, 0.115)),
        ((5, 50), C.aqua, (0.21, 0.79)),
        ((50, 50), C.violet, (1.2, 1.15)),
    ):
        ax.plot(x, stats.f(d1, d2).pdf(x), color=color)
        ax.text(*place, f"$F({d1},{d2})$", color=color, fontsize=12)
    ax.axvline(1, color=C.gray, lw=1, ls="--", zorder=0)
    ax.set(xlabel="ratio", ylabel="density", xlim=(0, 4), ylim=(0, 1.5))
    save(fig, __file__, "densities")


def figure_groups():
    fig, ax = plt.subplots(figsize=(8, 3.4))
    grand = np.mean(GROUPS)
    ax.axvline(grand, color=C.gray, lw=1.2, ls="--", zorder=0)
    ax.text(grand + 0.08, 2.62, "overall mean 5", color=C.gray, va="center")
    for row, (group, name, color) in enumerate(zip(GROUPS, "ABC", (C.blue, C.orange, C.aqua), strict=True)):
        y = 2 - row
        for value, lift in zip(group, (0, 0, 0.16 if group[1] == group[2] else 0), strict=True):
            ax.plot(value, y + lift, "o", color=color, ms=9)
        ax.plot([np.mean(group)] * 2, [y - 0.25, y + 0.3], color=color, lw=2.5)
        ax.text(0.35, y, f"variety {name}", color=color, va="center", ha="right")
    ax.set(xlim=(0.5, 8.7), ylim=(-0.4, 2.8), yticks=[], xlabel="yield")
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    save(fig, __file__, "groups")


def figure_false_alarms(rng):
    sizes = (5, 10, 20, 50, 100, 200)
    rates = np.array([false_alarms(rng, lambda r, size: r.exponential(size=size), n) for n in sizes]) * 100
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.semilogx(sizes, rates[:, 0], "o-", color=C.red)
    ax.semilogx(sizes, rates[:, 1], "o-", color=C.blue)
    ax.axhline(5, color=C.gray, lw=1.2, ls="--")
    ax.text(20, 21.5, "ratio of two variances", color=C.red)
    ax.text(20, 1.6, "analysis of variance, three means", color=C.blue)
    ax.text(5, 6, "promised: 5%", color=C.gray)
    ax.set(xlabel="observations per group", ylabel="false alarms in %", ylim=(0, 36), xlim=(4.7, 215))
    ax.set_xticks(sizes, [str(n) for n in sizes])
    ax.minorticks_off()
    save(fig, __file__, "false_alarms")
    print("false alarms, exponential data:", dict(zip(sizes, rates.round(1).tolist(), strict=True)))


def main():
    use_style()
    ratio, d1, d2 = variance_ratio(OLD_MACHINE, NEW_MACHINE)
    law = stats.f(d1, d2)
    print(
        f"variances {np.var(OLD_MACHINE, ddof=1)}, {np.var(NEW_MACHINE, ddof=1)}, ratio {ratio}, df {d1}, {d2}"
    )
    print(f"P(F >= 8) = {law.sf(ratio):.4f}, two-sided {two_sided(ratio, d1, d2):.4f}")
    print(
        "quantiles",
        law.ppf([0.025, 0.975]).round(3),
        "reversed",
        stats.f(d2, d1).ppf([0.025, 0.975]).round(3),
    )
    print("interval for the variance ratio", np.round(ratio_interval(ratio, d1, d2), 2))
    print("interval for the ratio of SDs", np.sqrt(ratio_interval(ratio, d1, d2)).round(2))
    print(f"share of the squares {60 / 66:.4f}, Beta tail {stats.beta(2.5, 2).sf(60 / 66):.4f}")
    for observed in (2, 4, 8):
        needed = next(n for n in range(3, 200) if two_sided(observed, n - 1, n - 1) < 0.05)
        print(f"a ratio of {observed} is significant from {needed} bags per machine")
    between, within, f = anova(GROUPS)
    print(f"SSB {between}, SSW {within}, F {f}, p {stats.f(2, 6).sf(f):.4f}, by hand {2.5**-3}")
    print(
        f"normal data, 30 per group: {false_alarms(np.random.default_rng(1), lambda r, s: r.normal(size=s), 30)}"
    )
    print(f"limit for the variance ratio: {2 * stats.norm.sf(1.959964 / 2):.3f}")
    print(
        f"fields: p {two_sided(20 / 30, 14, 11):.3f}, interval {np.round(ratio_interval(20 / 30, 14, 11), 2)}"
    )
    print(f"known variance 1.5: chi2 = 40, p {stats.chi2(5).sf(40):.1e}")
    figure_machines()
    figure_densities()
    figure_groups()
    figure_false_alarms(np.random.default_rng(13))


if __name__ == "__main__":
    main()
