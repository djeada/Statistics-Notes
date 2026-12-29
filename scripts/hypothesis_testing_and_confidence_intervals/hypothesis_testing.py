"""Numbers and figures for notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md.

python scripts/hypothesis_testing_and_confidence_intervals/hypothesis_testing.py
"""

import sys
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Made-up yields (tonnes per hectare) of eight fields; half of each field got the new fertilizer.
OLD = np.array([5.1, 6.8, 4.4, 7.2, 5.9, 6.3, 4.9, 7.8])
NEW = np.array([5.5, 6.9, 4.9, 7.1, 6.2, 6.9, 4.9, 8.0])
WORTH_IT = 0.15  # extra yield that pays for the more expensive fertilizer


def one_sample_t(x, mu0=0.0):
    """t statistic, two-sided p-value and 95% interval for the mean of x."""
    n, mean, se = len(x), x.mean(), x.std(ddof=1) / np.sqrt(len(x))
    t, arm = (mean - mu0) / se, stats.t.ppf(0.975, n - 1) * se
    return t, 2 * stats.t.sf(abs(t), n - 1), (mean - arm, mean + arm)


def welch(a, b):
    """The same for the difference of the means of two independent samples; also returns the SE and df."""
    va, vb = a.var(ddof=1) / len(a), b.var(ddof=1) / len(b)
    se = np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va**2 / (len(a) - 1) + vb**2 / (len(b) - 1))
    difference = a.mean() - b.mean()
    t, arm = difference / se, stats.t.ppf(0.975, df) * se
    return t, 2 * stats.t.sf(abs(t), df), (difference - arm, difference + arm), se, df


def flipped_t(d):
    """t statistics of all 2^n ways in which the coins could have fallen."""
    x = np.array(list(product([1, -1], repeat=len(d)))) * d
    return x.mean(axis=1) / (x.std(axis=1, ddof=1) / np.sqrt(len(d)))


def pooled_sd(a, b):
    df = len(a) + len(b) - 2
    return np.sqrt(((len(a) - 1) * a.var(ddof=1) + (len(b) - 1) * b.var(ddof=1)) / df)


def false_alarms(ratio, equal_var, n1=10, n2=40, repeats=20_000, seed=6):
    """Simulated rejection rate at level 0.05 for equal means and sigma_1 / sigma_2 = ratio."""
    rng = np.random.default_rng(seed)
    a, b = rng.normal(0, ratio, (repeats, n1)), rng.normal(0, 1, (repeats, n2))
    return np.mean(stats.ttest_ind(a, b, axis=1, equal_var=equal_var).pvalue <= 0.05)


def draw_fields():
    d = NEW - OLD
    low, high = one_sample_t(d)[2]
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.4), width_ratios=[1.15, 1])
    ax = axes[0]
    for a, b in zip(OLD, NEW, strict=True):
        ax.plot([0, 1], [a, b], color=C.light, lw=1.6, zorder=1)
    ax.scatter(np.zeros(8), OLD, color=C.blue, zorder=2)
    ax.scatter(np.ones(8), NEW, color=C.orange, zorder=2)
    ax.set(
        title="Eight fields, two halves each",
        ylabel="yield (tonnes per hectare)",
        xlim=(-0.4, 1.4),
        ylim=(3.9, 8.5),
    )
    ax.set_xticks([0, 1], ["old fertilizer", "new fertilizer"])
    ax.grid(axis="x", visible=False)
    ax = axes[1]
    ax.scatter(np.full(8, 0.0) + 0.05 * np.arange(-3.5, 4), d, color=C.gray)
    ax.plot([0.55, 0.55], [low, high], color=C.orange, lw=3)
    ax.plot(0.55, d.mean(), "o", color=C.orange, ms=9)
    ax.text(0.62, d.mean(), "mean with\n95% interval", color=C.orange, va="center")
    ax.axhline(0, color=C.ink, lw=1.2)
    ax.axhline(WORTH_IT, color=C.gray, lw=1.2, ls="--")
    ax.text(1.18, WORTH_IT + 0.01, "pays off", color=C.gray, va="bottom", ha="right")
    ax.set(title="New minus old", ylabel="difference (tonnes per hectare)", xlim=(-0.35, 1.2), xticks=[])
    fig.tight_layout()
    save(fig, __file__, "fields")


def draw_reference():
    t = flipped_t(NEW - OLD)
    observed = one_sample_t(NEW - OLD)[0]
    critical = stats.t.ppf(0.975, 7)
    fig, ax = plt.subplots(figsize=(7.8, 4.4))
    ax.hist(t, bins=np.arange(-5.25, 5.3, 0.5), density=True, color=C.light, edgecolor="white")
    x = np.linspace(-5.2, 5.2, 600)
    y = stats.t.pdf(x, 7)
    ax.plot(x, y, color=C.gray)
    for side in (x <= -critical, x >= critical):
        ax.fill_between(x[side], y[side], color=C.red, alpha=0.6, lw=0)
    ax.axvline(observed, ymax=0.55, color=C.blue)
    ax.text(observed + 0.1, 0.2, f"observed\n$t={observed:.2f}$", color=C.blue)
    ax.text(-3.9, 0.075, "rejected: 2.5%\non each side", color=C.red, ha="center")
    ax.text(1.35, 0.3, "curve: t distribution, 7 df", color=C.gray)
    ax.text(-1.5, 0.3, "bars: all 256\ncoin patterns", color=C.gray, ha="right")
    ax.set(title="The statistic when the fertilizer does nothing", xlabel="$t$", yticks=[], xlim=(-5.2, 5.2))
    ax.spines["left"].set_visible(False)
    ax.grid(False)
    save(fig, __file__, "reference")


def draw_false_alarms():
    ratios = np.array([0.25, 0.35, 0.5, 0.71, 1, 1.41, 2, 2.83, 4])
    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    for equal_var, color, label, at in [
        (True, C.red, "pooled variance", (2.2, 25)),
        (False, C.blue, "Welch", (2.2, 6.3)),
    ]:
        rates = [100 * false_alarms(r, equal_var) for r in ratios]
        ax.plot(ratios, rates, "o-", color=color, ms=5)
        ax.text(*at, label, color=color, ha="right" if equal_var else "left")
    ax.axhline(5, color=C.gray, lw=1.2, ls="--")
    ax.set(
        title="False alarms of two t tests at the level 0.05",
        xlabel="standard deviation of the small group / of the large group",
        ylabel="equal means rejected, percent",
        xscale="log",
        ylim=(0, 31),
    )
    ax.set_xticks([0.25, 0.5, 1, 2, 4], ["1/4", "1/2", "1", "2", "4"])
    ax.minorticks_off()
    save(fig, __file__, "false_alarms")


def main():
    use_style()
    d = NEW - OLD
    s = d.std(ddof=1)
    print("differences", d.round(1), "mean", d.mean(), "sd", s, "SE", s / np.sqrt(8))
    print("squared deviations", np.sum((d - d.mean()) ** 2))
    print("paired test", one_sample_t(d), "one-sided p", one_sample_t(d)[1] / 2)
    print("critical value", stats.t.ppf(0.975, 7))
    t = flipped_t(d)
    print("coin patterns at least as extreme:", np.sum(np.abs(t) >= one_sample_t(d)[0] - 1e-9), "of", len(t))
    print("means", OLD.mean(), NEW.mean(), "sd", OLD.std(ddof=1), NEW.std(ddof=1))
    print("correlation of the halves", np.corrcoef(OLD, NEW)[0, 1])
    print("as two independent groups (t, p, interval, SE, df)", welch(NEW, OLD))
    print("d with pooled sd", d.mean() / pooled_sd(NEW, OLD), "with sd of the differences", d.mean() / s)
    big = 0.02 / (s / np.sqrt(1000))
    print("1,000 fields, mean difference 0.02: t", big, "p", 2 * stats.t.sf(big, 999))
    for ratio in (0.25, 1, 4):
        print(
            f"sd ratio {ratio}: pooled {false_alarms(ratio, True):.3f}, Welch {false_alarms(ratio, False):.3f}"
        )
    draw_fields()
    draw_reference()
    draw_false_alarms()


if __name__ == "__main__":
    main()
