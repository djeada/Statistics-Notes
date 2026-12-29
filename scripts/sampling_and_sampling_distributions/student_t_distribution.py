"""Numbers and figures for notes/sampling_and_sampling_distributions/student_t_distribution.md.

python scripts/sampling_and_sampling_distributions/student_t_distribution.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Made-up braking distances in metres of five cars, first with the old and then with the new tyres.
OLD = (41, 52, 38, 47, 57)
NEW = (40, 48, 36, 48, 53)
Z975 = stats.norm.ppf(0.975)


def one_sample(d):
    """Mean, s, estimated standard error and t statistic (against 0) of the numbers d."""
    d = np.asarray(d, dtype=float)
    s = d.std(ddof=1)
    se = s / np.sqrt(len(d))
    return d.mean(), s, se, d.mean() / se


def interval(d, quantile):
    mean, _, se, _ = one_sample(d)
    return mean - quantile * se, mean + quantile * se


def coverage_with_z(n):
    """How often x-bar +- 1.96 s/sqrt(n) contains mu when the data are normal."""
    return 1 - 2 * stats.t(n - 1).sf(Z975)


def welch(s1, n1, s2, n2, difference):
    """Welch's statistic, its approximate degrees of freedom and the standard error."""
    a, b = s1**2 / n1, s2**2 / n2
    df = (a + b) ** 2 / (a**2 / (n1 - 1) + b**2 / (n2 - 1))
    return difference / np.sqrt(a + b), df, np.sqrt(a + b)


def simulated_coverage(rng, n, repetitions=20_000):
    """Share of 95% t intervals that contain the mean 1 of exponential data."""
    x = rng.exponential(size=(repetitions, n))
    t = (x.mean(axis=1) - 1) / (x.std(axis=1, ddof=1) / np.sqrt(n))
    return np.mean(np.abs(t) <= stats.t(n - 1).ppf(0.975))


def figure_cone(rng):
    x = rng.normal(size=(2000, 5))
    mean, s = np.sqrt(5) * x.mean(axis=1), x.std(axis=1, ddof=1)
    miss = np.abs(mean) > Z975 * s
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(mean[~miss], s[~miss], "o", color=C.blue, ms=3, alpha=0.3)
    ax.plot(mean[miss], s[miss], "o", color=C.red, ms=3.5, alpha=0.8)
    top = 2.3
    for sign in (-1, 1):
        ax.plot([0, sign * Z975 * top], [0, top], color=C.ink, lw=1.4)
        ax.plot([0, sign * 2.776 * top], [0, top], color=C.gray, lw=1.4, ls="--")
    ax.axhline(1, color=C.gray, lw=0.9, ls=":")
    ax.text(-4.6, 1.03, "true $\\sigma$", color=C.gray)
    ax.text(3.72, 2.02, "1.96", color=C.ink, ha="right")
    ax.text(4.75, 1.62, "2.776", color=C.gray, ha="left")
    ax.set(
        xlabel="error of the mean, in units of $\\sigma/\\sqrt{n}$",
        ylabel="$s$, in units of $\\sigma$",
        xlim=(-4.7, 5.3),
        ylim=(0, 2.3),
    )
    save(fig, __file__, "cone")
    print(
        f"simulated misses {100 * miss.mean():.1f}%, with s below sigma {100 * np.mean(s[miss] < 1):.0f}% of them"
    )


def figure_densities():
    laws = [(stats.norm, C.gray, "normal"), (stats.t(4), C.blue, "$\\nu=4$"), (stats.t(1), C.red, "$\\nu=1$")]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.2))
    x = np.linspace(-6, 6, 600)
    for law, color, _ in laws:
        left.plot(x, law.pdf(x), color=color)
        right.semilogy(x[x >= 0], law.pdf(x[x >= 0]), color=color)
    left.text(0.75, 0.37, "normal", color=C.gray)
    left.text(-1.0, 0.345, "$\\nu=4$", color=C.blue, ha="right", fontsize=12)
    left.text(2.7, 0.055, "$\\nu=1$", color=C.red, fontsize=12)
    right.text(3.75, 1.2e-4, "normal", color=C.gray, ha="right")
    right.text(4.6, 5.5e-3, "$\\nu=4$", color=C.blue, fontsize=12)
    right.text(4.6, 2.1e-2, "$\\nu=1$", color=C.red, fontsize=12)
    left.set(title="Density", xlabel="t", xlim=(-6, 6), ylim=(0, 0.42))
    right.set(title="Right half, logarithmic scale", xlabel="t", xlim=(0, 6), ylim=(1e-6, 1))
    fig.tight_layout()
    save(fig, __file__, "densities")


def figure_coverage(rng):
    n = np.arange(2, 101)
    sizes = np.array([2, 3, 5, 10, 20, 30, 50, 100])
    skewed = [100 * simulated_coverage(rng, size) for size in sizes]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.semilogx(n, np.full(len(n), 95.0), color=C.blue)
    ax.semilogx(n, 100 * coverage_with_z(n), color=C.orange)
    ax.semilogx(sizes, skewed, "o--", color=C.red, lw=1.4, ms=6)
    ax.text(2.1, 96, "normal data, t quantile", color=C.blue)
    ax.text(3.3, 78.5, "normal data, 1.96", color=C.orange)
    ax.text(10.5, 88, "exponential data, t quantile (simulated)", color=C.red)
    ax.set(
        xlabel="sample size", ylabel="intervals containing the mean, in %", xlim=(1.9, 105), ylim=(68, 100)
    )
    ax.set_xticks([2, 3, 5, 10, 20, 30, 50, 100], ["2", "3", "5", "10", "20", "30", "50", "100"])
    ax.minorticks_off()
    save(fig, __file__, "coverage")
    print("exponential data:", dict(zip(sizes.tolist(), np.round(skewed, 1).tolist(), strict=True)))


def main():
    use_style()
    d = np.subtract(OLD, NEW)
    mean, s, se, t = one_sample(d)
    law = stats.t(4)
    print(f"differences {d}, mean {mean}, s {s:.4f}, SE {se:.4f}, t {t:.4f}")
    print(f"p-value: normal {2 * stats.norm.sf(t):.4f}, t {2 * law.sf(t):.4f}")
    print("interval: 1.96", np.round(interval(d, Z975), 2), "t", np.round(interval(d, law.ppf(0.975)), 2))
    print(f"P(S < sigma) for n = 5: {stats.chi2(4).cdf(4):.3f}")
    print("s/sigma, middle 95%:", np.sqrt(stats.chi2(4).ppf([0.025, 0.975]) / 4).round(2))
    for n in (2, 3, 5, 10, 30, 100):
        print(
            f"n = {n:3d}: quantile {stats.t(n - 1).ppf(0.975):.3f}, coverage with 1.96: {coverage_with_z(n):.4f}"
        )
    print(f"P(|T| > 4): normal {2 * stats.norm.sf(4):.6f}, t(4) {2 * law.sf(4):.4f}")
    print("prediction margin", law.ppf(0.975) * s * np.sqrt(1.2))
    old, new = np.array(OLD), np.array(NEW)
    a, b = old.var(ddof=1), new.var(ddof=1)
    print(
        f"unpaired: variances {a}, {b}, SE {np.sqrt((a + b) / 5):.3f}, {stats.ttest_ind(old, new, equal_var=False)}"
    )
    statistic, df, error = welch(8, 20, 10, 25, -10)
    q = stats.t(df).ppf(0.975)
    print(f"diets: SE {error:.3f}, t {statistic:.3f}, df {df:.2f}, p {2 * stats.t(df).sf(-statistic):.5f}")
    print(f"       quantile {q:.3f}, interval {-10 - q * error:.2f} to {-10 + q * error:.2f}")
    t10 = 2 / (s / np.sqrt(10))
    print(
        f"ten cars: t {t10:.3f}, p {2 * stats.t(9).sf(t10):.4f}, margin {stats.t(9).ppf(0.975) * s / np.sqrt(10):.2f}"
    )
    print(
        f"n = 30, level 0.001: z {stats.norm.ppf(0.9995):.2f}, true {2 * stats.t(29).sf(stats.norm.ppf(0.9995)):.4f}"
    )
    figure_cone(np.random.default_rng(11))
    figure_densities()
    figure_coverage(np.random.default_rng(12))


if __name__ == "__main__":
    main()
