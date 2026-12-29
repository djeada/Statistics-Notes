"""Numbers and figures for notes/regression/analysis_of_variance.md."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import f, ncf, studentized_range, t

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Examination marks of 15 made-up students, five in each group.
GROUPS = {
    "no homework": np.array([52, 60, 61, 67, 70]),
    "homework": np.array([61, 66, 70, 72, 81]),
    "homework and peer\nassessment": np.array([66, 71, 76, 80, 82]),
}
COLOURS = (C.blue, C.orange, C.aqua)


def anova(groups):
    """SSB, SSW, their degrees of freedom, F and the p-value."""
    values = np.concatenate(groups)
    grand = values.mean()
    ssb = sum(len(g) * (g.mean() - grand) ** 2 for g in groups)
    ssw = sum(np.sum((g - g.mean()) ** 2) for g in groups)
    dfb, dfw = len(groups) - 1, len(values) - len(groups)
    statistic = (ssb / dfb) / (ssw / dfw)
    return ssb, ssw, dfb, dfw, statistic, f.sf(statistic, dfb, dfw)


def with_spread(groups, factor):
    """The same group means with all deviations inside the groups multiplied by a factor."""
    return [g.mean() + factor * (g - g.mean()) for g in groups]


def any_false_alarm(k, df, level=0.05):
    """Probability of at least one rejection among all pairwise t tests when k equal groups have equal means."""
    return studentized_range.sf(np.sqrt(2) * t.ppf(1 - level / 2, df), k, df)


def power(n, means=(62, 70, 75), sigma=7, level=0.05):
    """Probability that F rejects with n observations per group and the given true means."""
    k = len(means)
    df = k * (n - 1)
    noncentrality = n * np.sum((np.array(means) - np.mean(means)) ** 2) / sigma**2
    return ncf.sf(f.ppf(1 - level, k - 1, df), k - 1, df, noncentrality)


def rejection_rates(sizes, sds, repetitions=100_000, seed=1):
    """Share of rejections at the 5% level under equal means: classical F and Welch's version."""
    rng = np.random.default_rng(seed)
    samples = [rng.normal(0, sd, (repetitions, n)) for n, sd in zip(sizes, sds)]
    n = np.array(sizes)[:, None]
    k, total = len(sizes), sum(sizes)
    mean = np.array([s.mean(axis=1) for s in samples])
    variance = np.array([s.var(axis=1, ddof=1) for s in samples])
    grand = np.sum(n * mean, axis=0) / total
    msb = np.sum(n * (mean - grand) ** 2, axis=0) / (k - 1)
    msw = np.sum((n - 1) * variance, axis=0) / (total - k)
    classical = np.mean(f.sf(msb / msw, k - 1, total - k) < 0.05)
    w = n / variance
    centre = np.sum(w * mean, axis=0) / w.sum(axis=0)
    a = np.sum(w * (mean - centre) ** 2, axis=0) / (k - 1)
    h = np.sum((1 - w / w.sum(axis=0)) ** 2 / (n - 1), axis=0)
    welch = a / (1 + 2 * (k - 2) / (k**2 - 1) * h)
    return classical, np.mean(f.sf(welch, k - 1, (k**2 - 1) / (3 * h)) < 0.05)


def draw_groups(ax, groups):
    ax.axhline(np.concatenate(groups).mean(), color=C.gray, linestyle="--", linewidth=1.3)
    for j, (g, colour) in enumerate(zip(groups, COLOURS)):
        ax.plot([j - 0.3, j + 0.3], [g.mean()] * 2, color=C.ink, linewidth=2.5)
        ax.plot(np.full(len(g), j), g, "o", color=colour)


def figure_decomposition():
    groups = list(GROUPS.values())
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.8, 4.8), layout="constrained")
    draw_groups(left, groups)
    left.text(0.5, 68.6, "grand mean 69", color=C.gray, ha="center", va="top")
    for j, g in enumerate(groups):
        left.text(j - 0.34, g.mean(), f"{g.mean():.0f}", ha="right", va="center")
    arrow = {"arrowstyle": "<->", "color": C.red, "linewidth": 1.8, "shrinkA": 0, "shrinkB": 0}
    left.annotate("", (2.2, 82), (2.2, 75), arrowprops=arrow)
    left.annotate("", (2.2, 75), (2.2, 69), arrowprops=arrow)
    left.text(2.27, 78.5, "+7 within", va="center")
    left.text(2.27, 72, "+6 between", va="center")
    left.set(title="82 = 69 + 6 + 7", ylabel="mark", xlim=(-0.6, 2.95), xticks=range(3))
    left.set_xticklabels(GROUPS.keys())
    x = np.linspace(0, 8, 400)
    _, _, dfb, dfw, observed, _ = anova(groups)
    density = f.pdf(x, dfb, dfw)
    critical = f.ppf(0.95, dfb, dfw)
    right.plot(x, density, color=C.gray)
    tail = x >= critical
    right.fill_between(x[tail], density[tail], color=C.red, alpha=0.35, linewidth=0)
    right.axvline(observed, color=C.orange)
    right.text(observed + 0.12, 0.55, f"observed\nF = {observed:.2f}")
    right.annotate(
        f"5% of the area\nbeyond {critical:.2f}",
        (critical + 0.12, 0.012),
        (2.05, 0.30),
        arrowprops={"arrowstyle": "-", "color": C.gray},
    )
    right.set(
        title="F if the three ways are equally good", xlabel="F", ylabel="density", xlim=(0, 8), ylim=(0, 1)
    )
    save(fig, __file__, "decomposition")


def figure_spread():
    fig, axes = plt.subplots(1, 3, figsize=(10.8, 4.1), sharey=True, layout="constrained")
    for ax, (factor, title) in zip(
        axes, ((0.5, "half the spread"), (1, "the data"), (2, "twice the spread"))
    ):
        groups = with_spread(list(GROUPS.values()), factor)
        draw_groups(ax, groups)
        *_, statistic, p_value = anova(groups)
        ax.set_title(title.capitalize())
        digits = 4 if p_value < 0.001 else 3
        ax.text(
            0.03, 0.97, f"F = {statistic:.2f}\np-value {p_value:.{digits}f}", transform=ax.transAxes, va="top"
        )
        ax.set(xticks=range(3), xlim=(-0.6, 2.6), ylim=(38, 106))
        ax.set_xticklabels(["none", "homework", "+ peers"])
    axes[0].set_ylabel("mark")
    save(fig, __file__, "spread")


def figure_pairs():
    groups = list(GROUPS.values())
    _, ssw, _, dfw, _, _ = anova(groups)
    half = studentized_range.ppf(0.95, 3, dfw) * np.sqrt(ssw / dfw / 5)
    fig, ax = plt.subplots(figsize=(8, 2.9), layout="constrained")
    pairs = [("peers − none", 0, 2), ("homework − none", 0, 1), ("peers − homework", 1, 2)]
    for row, (_, i, j) in enumerate(pairs):
        difference = groups[j].mean() - groups[i].mean()
        colour = C.orange if difference > half else C.gray
        ax.plot([difference - half, difference + half], [-row, -row], color=colour, linewidth=3)
        ax.plot(difference, -row, "o", color=colour, markersize=9)
        ax.text(difference, -row + 0.18, f"{difference:.0f}", ha="center", va="bottom")
    ax.axvline(0, color=C.ink, linewidth=1.2)
    ax.set(yticks=(0, -1, -2), ylim=(-2.4, 0.6), xlabel="difference of the mean marks", xlim=(-9, 27))
    ax.set_yticklabels([name for name, *_ in pairs])
    ax.set_title("Tukey's intervals: all three right with 95% confidence")
    save(fig, __file__, "pairs")


def figure_power():
    n = np.arange(2, 21)
    fig, ax = plt.subplots(figsize=(7.4, 4), layout="constrained")
    ax.plot(n, [power(m) for m in n], "o-", color=C.blue, markersize=5)
    ax.plot(5, power(5), "o", color=C.orange, markersize=10)
    ax.text(5.5, power(5) - 0.02, f"5 per group: {power(5):.2f}", va="center")
    ax.axhline(1, color=C.gray, linewidth=1, linestyle="--")
    ax.set(
        xlabel="students per group", ylabel="probability of rejecting", ylim=(0, 1.05), xticks=range(2, 21, 2)
    )
    ax.set_title("True means 62, 70 and 75: how often is it noticed?")
    save(fig, __file__, "power")


def main():
    use_style()
    groups = list(GROUPS.values())
    ssb, ssw, dfb, dfw, statistic, p_value = anova(groups)
    msw = ssw / dfw
    print("means", [g.mean() for g in groups], "sums of squares inside", [g.var() * 5 for g in groups])
    print("standard deviations", [round(g.std(ddof=1), 2) for g in groups])
    print(f"SSB {ssb:.0f} ({dfb} df), SSW {ssw:.0f} ({dfw} df), F {statistic:.2f}, p {p_value:.4f}")
    print(f"critical value {f.ppf(0.95, dfb, dfw):.2f}, eta^2 {ssb / (ssb + ssw):.3f}")
    print(f"omega^2 {(ssb - dfb * msw) / (ssb + ssw + msw):.3f}, eta^2 under equal means {dfb / 14:.3f}")
    se = np.sqrt(msw * 2 / 5)
    for d in (8, 13, 5):
        p = 2 * t.sf(d / se, dfw)
        tukey = studentized_range.sf(np.sqrt(2) * d / se, 3, dfw)
        print(
            f"difference {d}: SE {se:.2f}, t {d / se:.2f}, p {p:.3f}, Bonferroni {3 * p:.3f}, Tukey {tukey:.3f}"
        )
    print(f"half width {studentized_range.ppf(0.95, 3, dfw) * np.sqrt(msw / 5):.1f}")
    contrast_se = np.sqrt(msw * (1 / 5 + 2 / 20))
    print(
        f"homework of any kind - none: 10.5, SE {contrast_se:.2f}, p {2 * t.sf(10.5 / contrast_se, dfw):.3f}"
    )
    print("any false alarm, 3 groups:", any_false_alarm(3, 12), " 10 groups:", any_false_alarm(10, 40))
    for factor in (0.5, 2):
        print("spread times", factor, anova(with_spread(groups, factor))[4:])
    print("power:", {n: round(power(n), 3) for n in (5, 7, 10)})
    print(f"summary table with 41 students: p {f.sf(98.4 / 2 / (723.8 / 38), 2, 38):.3f}")
    for sizes, sds in (((5, 5, 5), (7, 7, 21)), ((5, 10, 20), (21, 7, 7)), ((5, 10, 20), (7, 7, 21))):
        print("sizes", sizes, "sds", sds, "classical, Welch:", rejection_rates(sizes, sds))
    figure_decomposition()
    figure_spread()
    figure_pairs()
    figure_power()


if __name__ == "__main__":
    main()
