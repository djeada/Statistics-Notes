"""Numbers and figures for notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md.

python scripts/hypothesis_testing_and_confidence_intervals/multiple_comparisons.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Made-up p-values of a study that compares a supplement with a placebo on ten outcomes.
P_VALUES = {
    "iron level": 0.001,
    "fatigue": 0.004,
    "reaction time": 0.006,
    "grip strength": 0.012,
    "sleep": 0.026,
    "memory": 0.028,
    "mood": 0.041,
    "weight": 0.09,
    "pulse": 0.35,
    "skin": 0.72,
}
ALPHA = 0.05


def bonferroni(p, alpha=ALPHA):
    return p <= alpha / p.shape[-1]


def holm(p, alpha=ALPHA):
    """Rejections for p-values sorted in ascending order along the last axis."""
    m = p.shape[-1]
    passed = p <= alpha / (m - np.arange(m))
    return np.logical_and.accumulate(passed, axis=-1)


def benjamini_hochberg(p, alpha=ALPHA):
    """Rejections for sorted p-values: everything up to the last one below the line."""
    m = p.shape[-1]
    passed = p <= alpha * np.arange(1, m + 1) / m
    return np.logical_or.accumulate(passed[..., ::-1], axis=-1)[..., ::-1]


def adjusted(p):
    """Adjusted p-values of the three methods for sorted p."""
    m = len(p)
    rank = np.arange(1, m + 1)
    return {
        "Bonferroni": np.minimum(1, m * p),
        "Holm": np.minimum(1, np.maximum.accumulate((m - rank + 1) * p)),
        "BH": np.minimum.accumulate((m * p / rank)[::-1])[::-1],
    }


METHODS = {
    "no correction": lambda p: p <= ALPHA,
    "Bonferroni": bonferroni,
    "Holm": holm,
    "Benjamini-Hochberg": benjamini_hochberg,
}


def simulate(repeats=1000, tests=1000, real=100, shift=3.0, seed=2):
    """False and true rejections in each of ``repeats`` studies with many independent z tests."""
    rng = np.random.default_rng(seed)
    is_real = np.arange(tests) < real
    p = 2 * stats.norm.sf(np.abs(rng.normal(size=(repeats, tests)) + shift * is_real))
    order = np.argsort(p, axis=1)
    p, is_real = np.take_along_axis(p, order, axis=1), is_real[order]
    result = {}
    for name, method in METHODS.items():
        rejected = method(p)
        result[name] = (np.sum(rejected & ~is_real, axis=1), np.sum(rejected & is_real, axis=1))
    return result


def any_false_alarm(m, rho, repeats=20_000, seed=5):
    """Simulated chance of a false alarm among m true null hypotheses with equally correlated statistics."""
    rng = np.random.default_rng(seed)
    shared, own = rng.normal(size=(repeats, 1)), rng.normal(size=(repeats, m))
    value = np.sqrt(rho) * shared + np.sqrt(1 - rho) * own
    return np.mean(np.any(np.abs(value) > stats.norm.ppf(1 - ALPHA / 2), axis=1))


def draw_family():
    m = np.arange(1, 51)
    fig, ax = plt.subplots(figsize=(7.4, 4.3))
    ax.plot(m, 100 * (1 - 0.95**m), color=C.red)
    some = np.array([1, 2, 3, 5, 7, 10, 15, 20, 30, 40, 50])
    ax.plot(some, [100 * any_false_alarm(k, 0.5) for k in some], "o-", color=C.violet, ms=4)
    ax.plot(m, 100 * (1 - (1 - 0.05 / m) ** m), color=C.blue)
    for k in (10, 20):
        ax.plot(k, 100 * (1 - 0.95**k), "o", color=C.red)
        ax.text(k - 0.8, 100 * (1 - 0.95**k) + 2, f"{1 - 0.95**k:.0%}", color=C.red, ha="right")
    ax.text(31, 86, "independent tests", color=C.red, ha="right")
    ax.text(50, 40, "correlated tests (0.5)", color=C.violet, ha="right")
    ax.text(50, 8, "independent, each at level $0.05/m$", color=C.blue, ha="right")
    ax.set(
        title="At least one false alarm among m tests",
        xlabel="number of tests $m$, all null hypotheses true",
        ylabel="chance in percent",
        ylim=(0, 100),
        xlim=(0, 51),
    )
    save(fig, __file__, "family")


def draw_thresholds():
    p = np.array(list(P_VALUES.values()))
    m = len(p)
    rank = np.arange(1, m + 1)
    fig, ax = plt.subplots(figsize=(8, 4.8))
    ax.plot(rank, ALPHA * rank / m, color=C.aqua)
    ax.plot(rank, ALPHA / (m - rank + 1), color=C.violet)
    ax.plot(rank, np.full(m, ALPHA / m), color=C.orange)
    ax.axhline(ALPHA, color=C.gray, lw=1.2, ls="--")
    ax.plot(rank[:8], p[:8], "o", color=C.ink, ms=7, zorder=3)
    ax.text(10.1, 0.0515, "no correction", color=C.gray, ha="right", va="bottom")
    ax.text(3.2, 0.0225, "Benjamini-Hochberg", color="#007f66", ha="right", va="center")
    ax.text(7.75, 0.0098, "Holm", color=C.violet, va="center")
    ax.text(10.1, 0.005, "Bonferroni", color=C.orange, va="center")
    ax.text(
        10.5,
        0.079,
        "pulse (0.35) and skin (0.72)\nlie above the picture",
        color=C.gray,
        ha="center",
        va="center",
    )
    ax.set(
        title="Ten p-values and the thresholds of three methods",
        ylabel="p-value or threshold",
        ylim=(0, 0.1),
        xlim=(0.3, 11.6),
    )
    ax.set_xticks(
        rank, [f"{r} {name}" for r, name in zip(rank, P_VALUES, strict=True)], rotation=35, ha="right"
    )
    save(fig, __file__, "thresholds")


def draw_simulation(result):
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4), width_ratios=[1.35, 1])
    ax = axes[0]
    for y, (name, (false, true)) in enumerate(reversed(result.items())):
        ax.barh(y, true.mean(), color=C.blue, height=0.6)
        ax.barh(y, false.mean(), left=true.mean(), color=C.red, height=0.6)
        ax.text(true.mean() / 2, y, f"{true.mean():.0f}", color="white", ha="center", va="center")
        text = f"{false.mean():.0f} false" if false.mean() > 1 else f"{false.mean():.2f} false"
        ax.text(true.mean() + false.mean() + 2, y, text, color=C.red, va="center")
    ax.axvline(100, color=C.ink, lw=1.2, ls="--")
    ax.set_yticks(range(4), list(result)[::-1])
    ax.set(
        title="Rejections, average per study",
        xlabel="number of tests; 100 of 1,000 effects are real",
        xlim=(0, 158),
    )
    ax.grid(axis="y", visible=False)
    ax = axes[1]
    false, true = result["Benjamini-Hochberg"]
    share = 100 * false / np.maximum(false + true, 1)
    ax.hist(share, np.arange(0, 20, 1), color=C.aqua, edgecolor="white")
    ax.axvline(share.mean(), color=C.ink, lw=1.3, ls="--")
    ax.text(share.mean() + 0.4, 166, f"average {share.mean():.1f}%", color=C.ink, va="center")
    ax.set(
        title="Benjamini-Hochberg, study by study",
        xlabel="false ones among the rejected, percent",
        ylabel="number of studies",
        ylim=(0, 178),
    )
    fig.tight_layout()
    save(fig, __file__, "simulation")


def main():
    use_style()
    p = np.array(list(P_VALUES.values()))
    m = len(p)
    print("any false alarm, 10 and 20 tests:", 1 - 0.95**10, 1 - 0.95**20)
    print("10 correlated tests:", any_false_alarm(10, 0.5))
    print("ten independent tests at 0.005:", 1 - 0.995**10, "Sidak level", 1 - 0.95 ** (1 / 10))
    rank = np.arange(1, m + 1)
    print("thresholds: Holm", (ALPHA / (m - rank + 1)).round(5), "BH", (ALPHA * rank / m).round(4))
    for name, method in METHODS.items():
        print(name, "rejects", method(p).sum())
    for name, values in adjusted(p).items():
        print("adjusted,", name, values.round(4))
    harmonic = np.sum(1 / rank)
    print("Benjamini-Yekutieli: factor", harmonic, "rejects", benjamini_hochberg(p, ALPHA / harmonic).sum())
    result = simulate()
    for name, (false, true) in result.items():
        share = false / np.maximum(false + true, 1)
        print(
            f"{name}: true {true.mean():.1f}, false {false.mean():.3f}, any false {np.mean(false > 0):.3f}, "
            f"false share {share.mean():.4f}, share above 5% in {np.mean(share > 0.05):.3f}, max {share.max():.3f}"
        )
    draw_family()
    draw_thresholds()
    draw_simulation(result)


if __name__ == "__main__":
    main()
