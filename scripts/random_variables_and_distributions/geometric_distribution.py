"""Numbers and figures for notes/random_variables_and_distributions/discrete/geometric_distribution.md.

python scripts/random_variables_and_distributions/geometric_distribution.py
"""

import sys
from fractions import Fraction as F
from math import ceil, log, log1p
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

SIX = F(1, 6)
# Made-up applicants: half of them succeed with 0.30 in each attempt, half with 0.05.
STRONG, WEAK = 0.30, 0.05
# Made-up waiting times of five players. The last one gave up after 12 turns without a six.
WAITS, UNFINISHED = (3, 1, 9, 5), 12


def pmf(k, p):
    return (1 - p) ** (k - 1) * p


def beyond(k, p):
    """P(X > k): the first k trials all fail."""
    return (1 - p) ** k


def quantile(q, p):
    """The smallest k with P(X <= k) >= q."""
    return ceil(log(1 - q) / log1p(-p) - 1e-12)


def mixed_rate(k):
    """Share that succeeds in attempt k + 1 among the applicants with k failures behind them."""
    strong, weak = beyond(k, STRONG), beyond(k, WEAK)
    return (strong * STRONG + weak * WEAK) / (strong + weak)


def learning_rate(k):
    """An applicant who gains two percentage points with every failure."""
    return 0.175 + 0.02 * k


def waits_figure():
    k = np.arange(1, 25)
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(
        k, [float(pmf(int(i), SIX)) for i in k], color=[C.red if i > 12 else C.blue for i in k], width=0.85
    )
    for x, height, text in [
        (1, 0.182, "most probable:\nturn 1"),
        (4, 0.155, "half of all players\nhave started by turn 4"),
        (6, 0.115, "mean: 6 turns"),
    ]:
        top = float(pmf(x, SIX))
        ax.annotate(
            text, (x, top), (x + 0.9, height), va="center",
            arrowprops={"arrowstyle": "-", "color": C.gray, "shrinkA": 2, "shrinkB": 1},
        )  # fmt: skip
    ax.text(18, 0.035, f"later than turn 12: {float(beyond(12, SIX)):.3f}", color=C.red, ha="center")
    ax.set(xlabel="turn of the first six", ylabel="probability", ylim=(0, 0.2), xticks=range(1, 25, 2))
    save(fig, __file__, "waits")


def memory_figure():
    k = np.arange(1, 25)
    p = np.array([float(pmf(int(i), SIX)) for i in k])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), sharey=True)
    axes[0].bar(k, p, color=[C.light if i <= 10 else C.blue for i in k], width=0.85)
    axes[0].set_title("At the start")
    axes[0].text(10.8, 0.062, "the part after\nten failures", color=C.blue)
    axes[1].bar(k[k > 10], p[k > 10] / float(beyond(10, SIX)), color=C.blue, width=0.85)
    axes[1].set_title("After ten failures")
    axes[1].text(5.5, 0.075, "these turns\nare over", color=C.gray, ha="center")
    for ax in axes:
        ax.set(xlabel="turn of the first six", xticks=range(1, 25, 2), xlim=(0.2, 24.8))
    axes[0].set_ylabel("probability")
    fig.tight_layout()
    save(fig, __file__, "memory")


def tails_figure():
    fig, ax = plt.subplots(figsize=(8, 4.4))
    k = np.arange(61)
    for p, color, text, spot in [
        (1 / 2, C.aqua, "$p=1/2$", (9.6, 0.0032)),
        (1 / 6, C.blue, "$p=1/6$", (24, 0.017)),
        (1 / 20, C.orange, "$p=1/20$", (45, 0.13)),
    ]:
        ax.semilogy(k, beyond(k, p), "o", ms=3.5, color=color)
        ax.text(*spot, text, color=color, fontsize=12.5)
    ax.axhline(0.05, color=C.gray, ls="--", lw=1.2)
    ax.text(33, 0.053, "5%", color=C.gray, va="bottom")
    ax.set_yticks([1, 0.1, 0.01, 0.001], ["1", "0.1", "0.01", "0.001"])
    ax.minorticks_off()
    ax.set(xlabel="$k$", ylabel="probability of waiting longer than $k$", ylim=(0.001, 1.3), xlim=(-1, 61))
    save(fig, __file__, "tails")


def rate_figure():
    k = np.arange(21)
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.plot(k[:13], learning_rate(k[:13]), "o-", ms=4, color=C.aqua)
    ax.text(6.6, 0.345, "everybody learns", color=C.aqua, ha="right")
    ax.plot(k, np.full(21, 0.175), "o-", ms=4, color=C.gray)
    ax.text(20, 0.19, "geometric: always 17.5%", color=C.gray, ha="right")
    ax.plot(k, mixed_rate(k), "o-", ms=4, color=C.orange)
    ax.text(11, 0.075, "two kinds of applicants,\nnobody changes", color=C.orange)
    ax.set(xlabel="failures so far", ylabel="share that succeeds in the next attempt", ylim=(0, 0.45))
    ax.set_xticks(range(0, 21, 5))
    ax.set_yticks([0, 0.1, 0.2, 0.3, 0.4], ["0%", "10%", "20%", "30%", "40%"])
    save(fig, __file__, "rate")


def main():
    use_style()
    print("first turns:", [round(float(pmf(k, SIX)), 3) for k in range(1, 6)])
    print("P(X <= 3), P(X <= 4), P(X <= 6):", [round(float(1 - beyond(k, SIX)), 3) for k in (3, 4, 6)])
    print(
        "P(X > 10), P(X > 12), P(X > 16), P(X > 17):",
        [round(float(beyond(k, SIX)), 4) for k in (10, 12, 16, 17)],
    )
    for p in (1 / 2, 1 / 6, 1 / 20, 1 / 100):
        sd = (1 - p) ** 0.5 / p
        print(f"p {p:.3f}: mean {1 / p:.0f}, sd {sd:.1f}, median {quantile(0.5, p)}, 95% {quantile(0.95, p)}")
    print(
        "success rate of the mixed group after 0, 5, 10, 20 failures:",
        [round(mixed_rate(k), 4) for k in (0, 5, 10, 20)],
    )
    print(
        "share of strong after 5 and 10:",
        [beyond(k, STRONG) / (beyond(k, STRONG) + beyond(k, WEAK)) for k in (5, 10)],
    )
    print("estimates:", len(WAITS) / sum(WAITS), len(WAITS) / (sum(WAITS) + UNFINISHED))
    print("all six numbers:", float(sum(F(6, i) for i in range(1, 7))))
    rng = np.random.default_rng(5)
    u = 1 - rng.random(1_000_000)  # between 0 (excluded) and 1
    x = np.ceil(np.log(u) / np.log(5 / 6))
    print(f"simulated: mean {x.mean():.2f}, later than turn 12 {np.mean(x > 12):.3f}")
    waits_figure()
    memory_figure()
    tails_figure()
    rate_figure()


if __name__ == "__main__":
    main()
