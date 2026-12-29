"""Numbers and figures for notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md.

python scripts/hypothesis_testing_and_confidence_intervals/confidence_intervals.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Ten made-up weights (in grams) of coffee bags that are labelled 250 g.
BAGS = np.array([249.6, 246.2, 251.0, 248.2, 243.8, 250.3, 247.4, 251.6, 246.1, 249.8])
LABEL = 250.0
# The machine of the simulations: normal weights with this mean and standard deviation.
MU, SIGMA = 249.0, 2.5


def t_interval(x, level=0.95):
    """Interval for the mean, with the standard deviation estimated from the data."""
    n = len(x)
    arm = stats.t.ppf((1 + level) / 2, n - 1) * x.std(ddof=1) / np.sqrt(n)
    return x.mean() - arm, x.mean() + arm


def prediction_interval(x, level=0.95):
    """Interval for one further observation from the same normal population."""
    n = len(x)
    arm = stats.t.ppf((1 + level) / 2, n - 1) * x.std(ddof=1) * np.sqrt(1 + 1 / n)
    return x.mean() - arm, x.mean() + arm


def sigma_interval(x, level=0.95):
    """Interval for the standard deviation of a normal population."""
    df, tail = len(x) - 1, (1 - level) / 2
    return tuple(np.sqrt(df * x.var(ddof=1) / stats.chi2.ppf([1 - tail, tail], df)))


def wald(k, n, level=0.95):
    p, z = k / n, stats.norm.ppf((1 + level) / 2)
    arm = z * np.sqrt(p * (1 - p) / n)
    return p - arm, p + arm


def wilson(k, n, level=0.95):
    """All p0 whose z test, with the standard error computed from p0, does not reject."""
    p, z = k / n, stats.norm.ppf((1 + level) / 2)
    middle = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    arm = z / (1 + z**2 / n) * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2))
    return middle - arm, middle + arm


def proportion_coverage(method, n, p):
    """Exact chance that the interval contains p, summed over all counts 0, ..., n."""
    k = np.arange(n + 1)
    low, high = method(k, n)
    p = np.atleast_1d(p)[:, None]
    return np.sum(stats.binom.pmf(k, n, p) * ((low <= p) & (p <= high)), axis=1)


def z_with_s_coverage(n):
    """Exact coverage of mean +- 1.96 s / sqrt(n) for normal data."""
    return 2 * stats.t.cdf(stats.norm.ppf(0.975), n - 1) - 1


def skewed_coverage(n, repeats=40_000, seed=3):
    """Simulated coverage of the t interval when the population is exponential with mean 1."""
    x = np.random.default_rng(seed).exponential(1, (repeats, n))
    arm = stats.t.ppf(0.975, n - 1) * x.std(axis=1, ddof=1) / np.sqrt(n)
    return np.mean(np.abs(x.mean(axis=1) - 1) <= arm)


def biased_coverage(n, bias=1.0, sigma=SIGMA):
    """Exact coverage of the t interval when every measurement is too high by ``bias``."""
    q, shift = stats.t.ppf(0.975, n - 1), bias * np.sqrt(n) / sigma
    return stats.nct.cdf(q, n - 1, shift) - stats.nct.cdf(-q, n - 1, shift)


def simulated_intervals(repeats=100, n=10, seed=7):
    """Lower and upper ends of the t intervals from repeated samples of the machine."""
    x = np.random.default_rng(seed).normal(MU, SIGMA, (repeats, n))
    arm = stats.t.ppf(0.975, n - 1) * x.std(axis=1, ddof=1) / np.sqrt(n)
    return x.mean(axis=1) - arm, x.mean(axis=1) + arm


def simulated_coverage(n=10, repeats=100_000, seed=11):
    """Share of simulated t intervals that contain the mean of the machine."""
    low, high = simulated_intervals(repeats, n, seed)
    return np.mean((low <= MU) & (MU <= high))


def bags_needed(arm, sigma):
    """Smallest n for which t * sigma / sqrt(n) is at most ``arm``."""
    n = 2
    while stats.t.ppf(0.975, n - 1) * sigma / np.sqrt(n) > arm:
        n += 1
    return n


def p_value(x, mu0):
    """Two-sided p-value of the one-sample t test, for one or many values mu0."""
    n = len(x)
    t = (x.mean() - np.asarray(mu0)) / (x.std(ddof=1) / np.sqrt(n))
    return 2 * stats.t.sf(np.abs(t), n - 1)


def draw_reach():
    se = SIGMA / np.sqrt(10)
    arm = 1.96 * se
    fig, ax = plt.subplots(figsize=(7.6, 4.8))
    x = np.linspace(MU - 3.6 * se, MU + 3.6 * se, 400)
    density = stats.norm.pdf(x, MU, se)
    ax.plot(x, density, color=C.gray)
    middle = np.abs(x - MU) <= arm
    ax.fill_between(x[middle], density[middle], color=C.gray, alpha=0.18, lw=0)
    ax.annotate(
        "95% of all\nsample means", (249.7, 0.2), (250.75, 0.36), color=C.gray, va="center",
        arrowprops={"arrowstyle": "-", "color": C.gray},
    )  # fmt: skip
    ax.axvline(MU, color=C.ink, lw=1.2, ls="--")
    ax.text(MU + 0.06, 0.55, r"$\mu$", fontsize=14, color=C.ink)
    for y, mean, note in [
        (-0.09, 248.1, "contains μ"),
        (-0.19, 250.2, "contains μ"),
        (-0.29, 251.2, "misses μ"),
    ]:
        color = C.blue if abs(mean - MU) <= arm else C.red
        ax.plot([mean - arm, mean + arm], [y, y], color=color, lw=2.5, solid_capstyle="butt")
        ax.plot(mean, y, "o", color=color)
        ax.text(mean, y + 0.022, note, ha="center", va="bottom", fontsize=9.5, color=color)
    ax.set(
        title="The interval contains μ exactly when the mean is in the gray part",
        xlabel="mean weight of ten bags (g)",
        ylim=(-0.34, 0.6),
        yticks=[],
    )
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    save(fig, __file__, "reach")


def draw_coverage():
    low, high = simulated_intervals()
    hit = (low <= MU) & (MU <= high)
    fig, ax = plt.subplots(figsize=(9.2, 4.2))
    for i in range(len(low)):
        ax.plot([i + 1, i + 1], [low[i], high[i]], color=C.blue if hit[i] else C.red, lw=2)
    ax.axhline(MU, color=C.ink, lw=1.2, ls="--")
    ax.text(101.5, MU, r"$\mu=249$", va="center", color=C.ink)
    ax.set(
        title=f"100 samples of ten bags: {hit.sum()} intervals contain μ, {np.sum(~hit)} miss it",
        xlabel="sample",
        ylabel="95% interval (g)",
        xlim=(0, 101),
    )
    ax.grid(axis="x", visible=False)
    save(fig, __file__, "coverage")
    return hit.sum()


def draw_quantiles():
    n = np.array([3, 4, 5, 6, 8, 10, 15, 20, 30, 40, 60, 80, 100])
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.axhline(95, color=C.blue)
    ax.plot(n, 100 * z_with_s_coverage(n), "o-", color=C.orange, ms=5)
    ax.plot(n, [100 * skewed_coverage(k) for k in n], "o-", color=C.violet, ms=5)
    ax.text(100, 95.4, "normal data, t quantile", ha="right", color=C.blue)
    ax.text(5.6, 87.0, "normal data, 1.96", color=C.orange, va="center")
    ax.text(27, 91.3, "skewed data, t quantile", color=C.violet, va="center")
    ax.set(
        title="How often a “95%” interval really covers",
        xlabel="sample size $n$",
        ylabel="coverage in percent",
        xscale="log",
        ylim=(80, 97),
    )
    ax.set_xticks([3, 5, 10, 20, 50, 100], ["3", "5", "10", "20", "50", "100"])
    ax.minorticks_off()
    save(fig, __file__, "quantiles")


def draw_p_values():
    low, high = t_interval(BAGS)
    mu0 = np.linspace(245, 252, 600)
    p = p_value(BAGS, mu0)
    inside = (mu0 >= low) & (mu0 <= high)
    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.plot(mu0, p, color=C.blue)
    ax.fill_between(mu0[inside], p[inside], 0.05, color=C.blue, alpha=0.12, lw=0)
    ax.axhline(0.05, color=C.red, lw=1.4)
    ax.text(245.05, 0.075, "level 0.05", color=C.red)
    ax.plot([low, high], [0.05, 0.05], "o", color=C.blue)
    ax.text(low - 0.1, 0.13, f"{low:.2f}", ha="right", color=C.blue)
    ax.text(high + 0.12, 0.13, f"{high:.2f}", color=C.blue)
    ax.text(BAGS.mean(), 0.16, "values that a test\ndoes not reject", ha="center", color=C.blue)
    ax.set(
        title="The interval collects the means that survive a test",
        xlabel=r"claimed mean $\mu_0$ (g)",
        ylabel="two-sided p-value",
        ylim=(0, 1.05),
        xlim=(245, 252),
    )
    save(fig, __file__, "p_values")


def draw_proportions(n=40):
    p = np.linspace(0.005, 0.995, 991)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9), sharey=True)
    for ax, method, name, color in [
        (axes[0], wald, "Estimate ± 1.96 standard errors", C.orange),
        (axes[1], wilson, "Wilson interval", C.blue),
    ]:
        ax.plot(p, 100 * proportion_coverage(method, n, p), color=color, lw=1.1)
        ax.axhline(95, color=C.gray, lw=1.2, ls="--")
        ax.set(title=name, xlabel="true proportion $p$", ylim=(60, 101), xlim=(0, 1))
    axes[0].set_ylabel(f"coverage in percent, $n={n}$")
    fig.tight_layout()
    save(fig, __file__, "proportions")


def main():
    use_style()
    n, mean, s = len(BAGS), BAGS.mean(), BAGS.std(ddof=1)
    print(f"mean {mean:.4f}, s {s:.4f}, estimated SE {s / np.sqrt(n):.4f}")
    print("t quantile", stats.t.ppf(0.975, n - 1), "interval", t_interval(BAGS))
    z_arm = 1.96 * s / np.sqrt(n)
    print("with 1.96:", mean - z_arm, mean + z_arm)
    for level in (0.90, 0.99):
        print(f"{level:.0%}: t {stats.t.ppf((1 + level) / 2, n - 1):.4f}, interval", t_interval(BAGS, level))
    print("t for the label", (mean - LABEL) / (s / np.sqrt(n)), "p-value", p_value(BAGS, LABEL))
    print("prediction interval", prediction_interval(BAGS))
    print("interval for sigma", sigma_interval(BAGS))
    print("coverage with 1.96, n=10, 30:", z_with_s_coverage(10), z_with_s_coverage(30))
    print("skewed population, n=10, 40, 100:", [skewed_coverage(k) for k in (10, 40, 100)])
    print("scale 1 g too high, n=10, 40, 100:", [biased_coverage(k) for k in (10, 40, 100)])
    print("n for +-0.5 g:", (1.96 * SIGMA / 0.5) ** 2, "with t:", bags_needed(0.5, SIGMA))
    print("coverage in 100,000 samples of ten bags:", simulated_coverage())
    print("poll, 720 of 1200:", wald(720, 1200), wilson(720, 1200))
    print("0 of 10:", wald(0, 10), wilson(0, 10), "exact", 1 - 0.025 ** (1 / 10))
    print("coverage for p=0.05, n=40:", *(proportion_coverage(m, 40, 0.05) for m in (wald, wilson)))
    draw_reach()
    print("of 100 intervals cover:", draw_coverage())
    draw_quantiles()
    draw_p_values()
    draw_proportions()


if __name__ == "__main__":
    main()
