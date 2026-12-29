"""Numbers and figures for notes/resampling_and_model_assessment/resampling.md (about 15 seconds).

Twelve made-up repairs in a bicycle shop: days until the owner got the bicycle back.
"""

import sys
from itertools import combinations, product
from math import sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

ANN = np.array([1, 2, 2, 3, 4, 6])
BEN = np.array([3, 5, 8, 11, 17, 34])
DAYS = np.sort(np.concatenate([ANN, BEN]))
B = 100_000
Z = stats.norm.ppf(0.975)


def resample(x, repetitions, rng):
    """One bootstrap sample per row."""
    return x[rng.integers(0, len(x), (repetitions, len(x)))]


def percentile(boot, estimate):
    return np.quantile(boot, [0.025, 0.975])


def basic(boot, estimate):
    low, high = np.quantile(boot, [0.025, 0.975])
    return np.array([2 * estimate - high, 2 * estimate - low])


def bca(boot, estimate, x, statistic=np.mean):
    """Interval and the two corrected probabilities; ties with the estimate count half."""
    z0 = stats.norm.ppf(np.mean(boot < estimate) + np.mean(boot == estimate) / 2)
    left_out = np.array([statistic(np.delete(x, i)) for i in range(len(x))])
    d = left_out.mean() - left_out
    a = np.sum(d**3) / (6 * np.sum(d**2) ** 1.5)
    z = z0 + np.array([-Z, Z])
    p = stats.norm.cdf(z0 + z / (1 - a * z))
    return np.quantile(boot, p), p, z0, a


def bootstrap_t(x, repetitions, rng):
    """Interval for the mean from the bootstrap distribution of the t statistic."""
    r = resample(x, repetitions, rng)
    n = len(x)
    t = (r.mean(1) - x.mean()) / (r.std(1, ddof=1) / sqrt(n))
    return x.mean() - np.quantile(t, [0.975, 0.025]) * x.std(ddof=1) / sqrt(n)


def splits():
    """Ben's mean minus Ann's mean for all 924 ways to give six of the bicycles to Ann."""
    ann = np.array([DAYS[list(c)].sum() for c in combinations(range(12), 6)])
    return (DAYS.sum() - 2 * ann) / 6


def coverage(draw, truth, n, rng, repetitions=6000, boots=999, chunk=200):
    """How often five nominal 95% intervals for a mean contain the truth."""
    hits = np.zeros(5)
    for _ in range(repetitions // chunk):
        y = draw((chunk, n))
        r = np.take_along_axis(y[:, None, :], rng.integers(0, n, (chunk, boots, n)), 2)
        m = r.mean(2)
        s = np.sqrt(np.maximum((r**2).mean(2) - m**2, 1e-18) * n / (n - 1))
        est, se = y.mean(1), y.std(1, ddof=1) / sqrt(n)
        half = stats.t.ppf(0.975, n - 1) * se
        low, high = np.quantile(m, [0.025, 0.975], axis=1)
        t_low, t_high = np.quantile((m - est[:, None]) / (s / sqrt(n)), [0.025, 0.975], axis=1)
        d = y - est[:, None]
        a = (d**3).sum(1) / (6 * (d**2).sum(1) ** 1.5)
        z0 = stats.norm.ppf(np.clip((m < est[:, None]).mean(1), 1 / boots, 1 - 1 / boots))
        m.sort(axis=1)
        ends = []
        for z in (z0 - Z, z0 + Z):
            k = stats.norm.cdf(z0 + z / (1 - a * z)) * (boots - 1)
            ends.append(m[np.arange(chunk), np.rint(k).astype(int)])
        intervals = (
            (est - half, est + half),
            (low, high),
            (2 * est - high, 2 * est - low),
            ends,
            (est - t_high * se, est - t_low * se),
        )
        hits += [np.sum((lo <= truth) & (truth <= hi)) for lo, hi in intervals]
    return hits / repetitions


def serial_dependence(rng, phi=0.7, n=100, block=10, repetitions=4000):
    """Standard error of the mean of an AR(1) series: truth, plain bootstrap, block bootstrap."""
    w = rng.normal(size=(repetitions, n))
    x = np.empty_like(w)
    x[:, 0] = w[:, 0] / sqrt(1 - phi**2)
    for t in range(1, n):
        x[:, t] = phi * x[:, t - 1] + w[:, t]
    lags = np.arange(1, n)
    truth = sqrt((1 + 2 * np.sum((1 - lags / n) * phi**lags)) / (1 - phi**2) / n)
    plain = x.std(1) / sqrt(n)  # what the bootstrap converges to
    sums = np.cumsum(np.c_[np.zeros(repetitions), x], axis=1)
    means = (sums[:, block:] - sums[:, :-block]) / block  # all overlapping blocks
    blocks = means.std(1) / sqrt(n / block)
    cover = [np.mean(np.abs(x.mean(1)) <= Z * se) for se in (truth, plain, blocks)]
    return (truth, plain.mean(), blocks.mean()), cover


def regression(rng, growing, repetitions=400, boots=200):
    """Standard error of a slope: truth, classical formula, bootstrap of residuals, cases, wild."""
    x = np.linspace(1, 7, 50) ** 2
    n = len(x)
    sigma = 0.3 * x if growing else np.full(n, 5.0)
    d = x - x.mean()
    sxx = d @ d
    truth = sqrt(np.sum(d**2 * sigma**2)) / sxx
    y = 3 + 2 * x + sigma * rng.normal(size=(repetitions, n))
    slope = y @ d / sxx
    e = y - y.mean(1, keepdims=True) - slope[:, None] * d
    classical = np.sqrt((e**2).sum(1) / (n - 2) / sxx)
    index = rng.integers(0, n, (repetitions, boots, n))
    residual = np.take_along_axis(e[:, None, :], index, 2) @ d / sxx
    wild = (e[:, None, :] * rng.choice([-1.0, 1.0], index.shape)) @ d / sxx
    xs, ys = x[index], np.take_along_axis(y[:, None, :], index, 2)
    dx = xs - xs.mean(2, keepdims=True)
    cases = (dx * ys).sum(2) / (dx**2).sum(2)
    return truth, classical.mean(), *(b.std(1, ddof=1).mean() for b in (residual, cases, wild))


def figure_distributions(r):
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.9))
    share = {"weights": np.full(len(r), 100 / len(r))}
    axes[0].hist(r.mean(1), bins=np.arange(1.875, 22, 0.25), color=C.blue, **share)
    values, counts = np.unique(np.median(r, 1), return_counts=True)
    axes[1].bar(values, 100 * counts / len(r), width=0.32, color=C.blue)
    for ax, estimate, name in zip(axes, (8, 4.5), ("mean", "median")):
        ax.axvline(estimate, color=C.orange, lw=1.8)
        ax.text(estimate + 0.3, ax.get_ylim()[1] * 1.03, f"{name} of the sample: {estimate}", color=C.orange)
        ax.set(xlabel=f"{name} of a resample, in days", xlim=(0, 19), ylabel="percent of resamples")
        ax.set_ylim(0, ax.get_ylim()[1] * 1.12)
        ax.grid(axis="x", visible=False)
        ax.set_title(f"The {name}")
    fig.tight_layout()
    save(fig, __file__, "distributions")


def figure_intervals(intervals):
    fig, ax = plt.subplots(figsize=(8.2, 3.6))
    ax.axvline(DAYS.mean(), color=C.gray, lw=1.2, ls="--")
    for k, (name, (low, high)) in enumerate(intervals.items()):
        color = C.gray if name == "t interval" else C.orange
        ax.plot([low, high], [-k, -k], lw=5, color=color, solid_capstyle="butt")
        ax.plot(DAYS.mean(), -k, "o", color=C.ink, ms=6)
        ax.text(low - 0.3, -k, f"{low:.1f}", ha="right", va="center", color=color)
        ax.text(high + 0.3, -k, f"{high:.1f}" if high < 20 else f"{high:.0f}", va="center", color=color)
        ax.text(-1.2, -k, name, ha="right", va="center", color=C.ink)
    ax.text(8.2, 0.5, "sample mean 8", color=C.gray, fontsize=10)
    ax.set(yticks=[], xlim=(-1, 28), ylim=(-4.6, 0.95), xlabel="mean repair time in days")
    ax.spines["left"].set_visible(False)
    ax.grid(axis="y", visible=False)
    ax.set_title("Five 95% intervals from the same twelve numbers")
    save(fig, __file__, "intervals")


def figure_permutation():
    d = splits()
    values, counts = np.unique(d.round(6), return_counts=True)
    fig, ax = plt.subplots(figsize=(8, 3.9))
    far = np.abs(values) >= 10 - 1e-6
    ax.bar(values[~far], counts[~far], width=0.27, color=C.blue)
    ax.bar(values[far], counts[far], width=0.27, color=C.red)
    for sign, text in ((1, "10 or more:\n9 of 924"), (-1, "−10 or less:\n9 of 924")):
        ax.text(sign * 12.5, 7, text, ha="center", color=C.red)
    ax.plot([10, 10], [0, 17], color=C.ink, lw=1.2, ls="--")
    ax.text(10, 17.6, "observed: 10", ha="center", fontsize=10)
    ax.set(xlabel="Ben's mean minus Ann's mean, in days", ylabel="number of divisions", xlim=(-15, 15))
    ax.set_title("All 924 ways to divide the bicycles")
    ax.grid(axis="x", visible=False)
    save(fig, __file__, "permutation")


def waits(rng, n=50, theta=10):
    return rng.uniform(0, theta, n)


def figure_maximum(rng):
    x = waits(rng)
    boot = resample(x, 20_000, rng).max(1)
    real = rng.uniform(0, 10, (20_000, 50)).max(1)
    bins = np.arange(0, 1.01, 0.05) - 1e-9
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 3.6), sharey=True)
    weights = np.full(20_000, 100 / 20_000)
    axes[0].hist(10 - real, bins=bins, weights=weights, color=C.blue)
    axes[1].hist(x.max() - boot, bins=bins, weights=weights, color=C.orange)
    axes[0].set(title="Truth: end minus longest wait", ylabel="percent of samples", xlabel="minutes")
    axes[1].set(title="Bootstrap: longest wait minus resampled", xlabel="minutes")
    axes[1].text(
        0.09,
        55,
        "64% of the resamples contain\nthe longest wait itself:\ndistance zero",
        color=C.orange,
        va="center",
    )
    for ax in axes:
        ax.set_xlim(-0.02, 1)
        ax.grid(axis="x", visible=False)
    fig.tight_layout()
    save(fig, __file__, "maximum")
    return x


def main():
    use_style()
    rng = np.random.default_rng(1)
    small = np.array([1, 2, 6])
    means = np.array([np.mean(c) for c in product(small, repeat=3)])
    print(
        len(means), "resamples of 1, 2, 6: mean", means.mean(), "variance", means.var(), "=", small.var() / 3
    )

    n = len(DAYS)
    s = DAYS.std(ddof=1)
    print(
        "days",
        DAYS,
        "mean",
        DAYS.mean(),
        "median",
        np.median(DAYS),
        f"s {s:.3f}, s/sqrt(n) {s / sqrt(n):.3f}",
    )
    print(
        f"exact bootstrap SE of the mean {DAYS.std() / sqrt(n):.3f}; different bicycles {n * (1 - (1 - 1 / n) ** n):.2f}"
    )
    r = resample(DAYS, B, rng)
    mean, median = r.mean(1), np.median(r, 1)
    print(f"bootstrap SE: mean {mean.std(ddof=1):.3f}, median {median.std(ddof=1):.3f}")
    for size in (1000, 10_000):
        ends = [np.quantile(resample(DAYS, size, rng).mean(1), 0.975) for _ in range(200)]
        errors = [resample(DAYS, size, rng).mean(1).std(ddof=1) for _ in range(200)]
        print(
            f"  B={size}: upper end of the percentile interval varies by {np.std(ends):.3f}, SE by {np.std(errors):.3f}"
        )
    print("median: percentile", percentile(median, 4.5), "basic", basic(median, 4.5))
    corrected, p, z0, a = bca(mean, 8, DAYS)
    print(f"BCa: z0 {z0:.4f}, a {a:.4f}, probabilities {p.round(4)}")
    intervals = {
        "t interval": stats.t.interval(0.95, n - 1, 8, s / sqrt(n)),
        "percentile": percentile(mean, 8),
        "basic": basic(mean, 8),
        "BCa": corrected,
        "bootstrap-t": bootstrap_t(DAYS, B, rng),
    }
    for name, (low, high) in intervals.items():
        print(f"  {name:12s} {low:6.2f} {high:6.2f}")

    print("coverage of t, percentile, basic, BCa, bootstrap-t:")
    populations = (
        ("exponential, n=12", lambda size: rng.exponential(1, size), 1, 12),
        ("exponential, n=50", lambda size: rng.exponential(1, size), 1, 50),
        ("normal, n=12", lambda size: rng.normal(0, 1, size), 0, 12),
    )
    for name, draw, truth, size in populations:
        print(f"  {name:20s}", coverage(draw, truth, size, rng).round(3))

    left_out = (DAYS.sum() - DAYS) / (n - 1)
    print("jackknife SE of the mean", sqrt((n - 1) / n * np.sum((left_out - left_out.mean()) ** 2)))
    medians = np.array([np.median(np.delete(DAYS, i)) for i in range(n)])
    print("medians", medians, "jackknife SE", sqrt((n - 1) / n * np.sum((medians - medians.mean()) ** 2)))
    variances = np.array([np.delete(DAYS, i).var() for i in range(n)])
    print(
        "variance / n:",
        DAYS.var(),
        "mean of leave-one-out",
        variances.mean(),
        "bias",
        (n - 1) * (variances.mean() - DAYS.var()),
    )
    print("corrected", n * DAYS.var() - (n - 1) * variances.mean(), "s^2", DAYS.var(ddof=1))

    d = splits()
    far = np.sum(np.abs(d) >= 10 - 1e-9)
    print(f"{far} of {len(d)} divisions at least as far: p = {far / len(d):.4f}")
    print("Welch:", stats.ttest_ind(BEN, ANN, equal_var=False).pvalue)

    x = figure_maximum(np.random.default_rng(1))
    print(f"longest of 50 waits {x.max():.3f}; exact interval up to {x.max() * 0.05 ** (-1 / 50):.3f};"
          f" factor {0.05 ** (-1 / 50):.4f}; P(kept) {1 - 0.98**50:.4f}")  # fmt: skip
    print("AR(1): SE", *(np.round(v, 3) for v in serial_dependence(rng)))
    print("SE of a slope: truth, classical, residuals, cases, wild")
    for growing in (False, True):
        print("  growing noise" if growing else "  equal noise",
              np.mean([regression(rng, growing) for _ in range(5)], axis=0).round(4))  # fmt: skip

    figure_distributions(r)
    figure_intervals(intervals)
    figure_permutation()


if __name__ == "__main__":
    main()
