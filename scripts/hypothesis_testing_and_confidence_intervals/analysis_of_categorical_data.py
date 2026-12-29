"""Numbers and figures for notes/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md.

python scripts/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import DIVERGING, C, save, use_style

# Made-up trial against seasickness. Rows: ginger, placebo. Columns: sick, well.
FERRY = np.array([[18, 42], [30, 30]])
# The 48 sick passengers by the part of the ship in which they sat: bow, middle, stern.
SEATS = np.array([22, 10, 16])
# A smaller made-up trial with eight passengers per group.
SMALL = np.array([[1, 7], [6, 2]])
# Fair (1978), statsmodels.datasets.fair. Rows: marriage rated 1 (very poor) to 5 (very good).
# Columns: no affair, at least one affair.
MARRIAGE = np.array([[25, 74], [127, 221], [446, 547], [1518, 724], [2197, 487]])
# Liu (1992), Beijing, statsmodels.datasets.china_smoking. Rows: smoker, non-smoker. Columns: cancer, control.
BEIJING = np.array([[126, 100], [35, 61]])


def expected(table):
    """Counts under independence: row total times column total divided by the grand total."""
    return np.outer(table.sum(axis=1), table.sum(axis=0)) / table.sum()


def chi_square(table, correction=0.0):
    """Statistic and p-value; ``correction`` = 0.5 gives Yates' version for 2 x 2 tables."""
    e = expected(table)
    statistic = np.sum(np.maximum(np.abs(table - e) - correction, 0) ** 2 / e)
    df = (table.shape[0] - 1) * (table.shape[1] - 1)
    return statistic, stats.chi2.sf(statistic, df)


def fisher(table):
    """Two-sided exact p-value: all tables with these margins that are at most as probable."""
    a, total = table[0, 0], table.sum()
    counts = np.arange(total + 1)
    pmf = stats.hypergeom.pmf(counts, total, table[:, 0].sum(), table[0].sum())
    return pmf[pmf <= pmf[a] * (1 + 1e-9)].sum()


def effect_sizes(table):
    """Risk difference, risk ratio and odds ratio (first row against second), each with a 95% interval."""
    (a, b), (c, d) = table
    p1, p2, z = a / (a + b), c / (c + d), stats.norm.ppf(0.975)
    se = np.sqrt(p1 * (1 - p1) / (a + b) + p2 * (1 - p2) / (c + d))
    se_ratio = np.sqrt(1 / a - 1 / (a + b) + 1 / c - 1 / (c + d))
    se_odds = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    ratio, odds = p1 / p2, a * d / (b * c)
    return {
        "risk difference": (p1 - p2, p1 - p2 - z * se, p1 - p2 + z * se),
        "risk ratio": (ratio, ratio * np.exp(-z * se_ratio), ratio * np.exp(z * se_ratio)),
        "odds ratio": (odds, odds * np.exp(-z * se_odds), odds * np.exp(z * se_odds)),
    }


def risk_ratio_from_odds_ratio(odds_ratio, baseline):
    return odds_ratio / (1 - baseline + baseline * odds_ratio)


def shuffled_counts(repeats=200_000, seed=12):
    """Number of sick passengers in the ginger group when the labels are dealt out at random."""
    sick = np.tile(np.repeat(np.array([1, 0], dtype=np.int8), [48, 72]), (repeats, 1))
    return np.random.default_rng(seed).permuted(sick, axis=1)[:, :60].sum(axis=1)


def false_alarms(p, n=8):
    """Exact rejection rates at level 0.05 for two groups of n with the same risk p."""
    rates = {"chi-square": 0.0, "Yates": 0.0, "Fisher": 0.0}
    pmf = stats.binom.pmf(np.arange(n + 1), n, np.atleast_1d(p)[:, None])
    for a in range(n + 1):
        for c in range(n + 1):
            if not 0 < a + c < 2 * n:
                continue  # everybody sick or everybody well: nothing to test
            table = np.array([[a, n - a], [c, n - c]])
            chance = pmf[:, a] * pmf[:, c]
            rates["chi-square"] += chance * (chi_square(table)[1] <= 0.05)
            rates["Yates"] += chance * (chi_square(table, 0.5)[1] <= 0.05)
            rates["Fisher"] += chance * (fisher(table) <= 0.05)
    return rates


def mcnemar(b, c):
    """Statistic for paired yes-no data from the two kinds of pairs that disagree."""
    statistic = (b - c) ** 2 / (b + c)
    return statistic, stats.chi2.sf(statistic, 1)


def draw_ferry():
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.3), width_ratios=[1, 1.45])
    ax = axes[0]
    share = 100 * FERRY[:, 0] / FERRY.sum(axis=1)
    ax.bar([0, 1], share, color=C.orange, width=0.6)
    ax.bar([0, 1], 100 - share, bottom=share, color="#cfe3fa", width=0.6)
    for x, row, s in zip([0, 1], FERRY, share, strict=True):
        ax.text(x, s / 2, f"{row[0]} sick", ha="center", va="center", color="white")
        ax.text(x, s + (100 - s) / 2, f"{row[1]} well", ha="center", va="center", color=C.ink)
    ax.axhline(40, color=C.ink, lw=1.3, ls="--")
    ax.text(1.36, 41.5, "both\n40%", color=C.ink, va="bottom")
    ax.set(title="Two groups of 60", ylabel="percent of the group", xlim=(-0.5, 1.75))
    ax.set_xticks([0, 1], ["ginger", "placebo"])
    ax.grid(axis="x", visible=False)
    ax = axes[1]
    values, counts = np.unique(shuffled_counts(), return_counts=True)
    percent = 100 * counts / counts.sum()
    extreme = np.abs(values - 24) >= 6
    ax.bar(values, percent, width=1, color=np.where(extreme, C.red, C.light), edgecolor="white")
    x = np.linspace(14, 34, 400)
    ax.plot(x, 100 * stats.norm.pdf(x, 24, np.sqrt(7.2)), color=C.gray)
    ax.annotate(
        "observed: 18", (18, 1.5), (16.4, 7), color=C.red, ha="center",
        arrowprops={"arrowstyle": "->", "color": C.red},
    )  # fmt: skip
    ax.text(31.8, 3, f"{percent[extreme].sum():.1f}% are at\nleast 6 away", color=C.red, ha="center")
    ax.text(27, 12, "normal curve behind\nthe chi-square test", color=C.gray)
    ax.set(
        title="If ginger does nothing",
        xlabel="sick passengers in the ginger group, labels shuffled",
        ylabel="percent of the shuffles",
        xlim=(13.5, 34.5),
        xticks=range(14, 35, 2),
    )
    ax.grid(axis="x", visible=False)
    fig.tight_layout()
    save(fig, __file__, "ferry")
    return percent[extreme].sum()


def draw_odds():
    baseline = np.linspace(0, 1, 400)
    odds_ratio = effect_sizes(FERRY)["odds ratio"][0]
    fig, ax = plt.subplots(figsize=(7.2, 4.1))
    ax.plot(100 * baseline, risk_ratio_from_odds_ratio(odds_ratio, baseline), color=C.blue)
    ax.axhline(odds_ratio, color=C.orange, lw=1.6, ls="--")
    ax.plot(50, 0.6, "o", color=C.blue)
    ax.text(48, 0.62, "the ferry: 0.60", color=C.blue, ha="right")
    ax.text(99, odds_ratio - 0.02, "odds ratio 0.43", color=C.orange, ha="right", va="top")
    ax.text(78, 0.83, "risk ratio", color=C.blue, ha="right")
    ax.set(
        title="The same odds ratio stands for many risk ratios",
        xlabel="risk in the placebo group, percent",
        ylabel="ginger against placebo",
        ylim=(0.3, 1.02),
        xlim=(0, 100),
    )
    save(fig, __file__, "odds")


def draw_marriage():
    names = ["very poor", "poor", "fair", "good", "very good"]
    share = 100 * MARRIAGE[:, 1] / MARRIAGE.sum(axis=1)
    e = expected(MARRIAGE)
    residual = (MARRIAGE - e) / np.sqrt(e)
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9), width_ratios=[1.2, 1], sharey=True)
    ax = axes[0]
    y = np.arange(5)
    ax.barh(y, share, color=C.blue, height=0.65)
    for i in y:
        ax.text(share[i] - 1, i, f"{share[i]:.0f}%", va="center", ha="right", color="white")
    overall = 100 * MARRIAGE[:, 1].sum() / MARRIAGE.sum()
    ax.axvline(overall, color=C.ink, lw=1.2, ls="--")
    ax.text(overall + 1, 4, f"all women: {overall:.0f}%", va="center", color=C.ink)
    ax.set(title="Women with an affair", xlabel="percent of the women with this rating", xlim=(0, 80))
    ax.set_yticks(y, [f"{name} ({n:,})" for name, n in zip(names, MARRIAGE.sum(axis=1), strict=True)])
    ax.grid(axis="y", visible=False)
    ax = axes[1]
    ax.imshow(residual, cmap=DIVERGING, vmin=-14, vmax=14, aspect="auto")
    for i in y:
        for j in range(2):
            value = residual[i, j]
            text = f"{value:+.1f}".replace("-", "−") if abs(value) >= 0.05 else "0.0"
            ax.text(j, i, text, ha="center", va="center", color="white" if abs(value) > 8 else C.ink)
    ax.set(title="Residual of each count")
    ax.set_xticks([0, 1], ["no affair", "affair"])
    ax.grid(False)
    fig.tight_layout()
    save(fig, __file__, "marriage")


def draw_small():
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.1))
    ax = axes[0]
    k = np.arange(8)
    pmf = stats.hypergeom.pmf(k, 16, 7, 8)
    extreme = pmf <= pmf[1] * (1 + 1e-9)
    ax.bar(k, 100 * pmf, color=np.where(extreme, C.red, C.light), width=0.85)
    for i in k:
        text = f"{100 * pmf[i]:.2f}" if extreme[i] else f"{100 * pmf[i]:.0f}"
        ax.text(i, 100 * pmf[i] + 0.7, text, ha="center", color=C.red if extreme[i] else C.gray, fontsize=10)
    ax.set(
        title="8 and 8 passengers, 7 of them sick",
        xlabel="sick passengers in the ginger group",
        ylabel="probability in percent",
        ylim=(0, 39),
    )
    ax.grid(axis="x", visible=False)
    ax = axes[1]
    p = np.linspace(0.01, 0.99, 99)
    rates = false_alarms(p)
    ax.plot(100 * p, 100 * rates["chi-square"], color=C.orange)
    ax.plot(100 * p, 100 * rates["Fisher"], color=C.blue)
    ax.axhline(5, color=C.gray, lw=1.2, ls="--")
    ax.text(50, 8, "chi-square", color=C.orange, ha="center")
    ax.text(50, 2.5, "Fisher (and Yates)", color=C.blue, ha="center")
    ax.set(
        title="False alarms at the level 0.05",
        xlabel="risk in both groups, percent",
        ylabel="tables rejected, percent",
        ylim=(0, 10),
        xlim=(0, 100),
    )
    fig.tight_layout()
    save(fig, __file__, "small")


def main():
    use_style()
    print(
        "expected",
        expected(FERRY).tolist(),
        "chi-square, p",
        chi_square(FERRY),
        "Yates",
        chi_square(FERRY, 0.5),
    )
    print("Fisher", fisher(FERRY), "Cramer's V", np.sqrt(chi_square(FERRY)[0] / FERRY.sum()))
    pooled = 48 / 120
    se = np.sqrt(pooled * (1 - pooled) * 2 / 60)
    print("two proportions: SE", se, "z", (18 / 60 - 30 / 60) / se)
    for name, values in effect_sizes(FERRY).items():
        print(name, np.round(values, 4))
    print(
        "risk ratio for odds ratio 0.43 at 5% and 90%:",
        risk_ratio_from_odds_ratio(3 / 7, np.array([0.05, 0.9])),
    )
    print("Beijing odds ratio", effect_sizes(BEIJING)["odds ratio"])
    e = SEATS.sum() / 3
    print("seats", np.sum((SEATS - e) ** 2 / e), "p", np.exp(-np.sum((SEATS - e) ** 2 / e) / 2))
    x2, p = chi_square(MARRIAGE)
    print("marriage", x2, p, "V", np.sqrt(x2 / MARRIAGE.sum()), "n", MARRIAGE.sum())
    print(expected(MARRIAGE).round(1).tolist())
    print("small: chi-square", chi_square(SMALL), "Yates", chi_square(SMALL, 0.5), "Fisher", fisher(SMALL))
    peak = {name: rate.max() for name, rate in false_alarms(np.linspace(0.01, 0.99, 99)).items()}
    print("highest false alarm rates", peak)
    print("percentages instead of counts", chi_square(np.array([[30, 70], [50, 50]])))
    print("McNemar for 20 and 8", mcnemar(20, 8), "exact", stats.binomtest(20, 28).pvalue)
    print("percent of the shuffles at least 6 away:", draw_ferry())
    draw_odds()
    draw_marriage()
    draw_small()


if __name__ == "__main__":
    main()
