"""Numbers and figures for notes/random_variables_and_distributions/discrete/binomial_distribution.md.

python scripts/random_variables_and_distributions/binomial_distribution.py
"""

import sys
from itertools import product
from math import comb, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import binom, hypergeom, norm, poisson

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up minibus: 8 seats, 10 tickets sold, each passenger comes with probability 0.8.
SEATS, TICKETS, SHOW = 8, 10, 0.8
# A made-up coach: 100 seats, each passenger comes with probability 0.9.
COACH_SEATS, COACH_SHOW = 100, 0.9
# The two kinds of passengers (or of days) in the section about broken assumptions.
HIGH, LOW = 0.95, 0.65


def pmf(k, n, p):
    return comb(n, k) * p**k * (1 - p) ** (n - k)


def tail(k, n, p):
    """P(X > k)."""
    return sum(pmf(i, n, p) for i in range(k + 1, n + 1))


def best_coach():
    """The largest number of tickets for which the coach is overfull with at most 5%."""
    n = COACH_SEATS
    while tail(COACH_SEATS, n + 1, COACH_SHOW) <= 0.05:
        n += 1
    return n


def unequal(probabilities):
    """Distribution of a count of independent successes with different probabilities."""
    result = np.array([1.0])
    for p in probabilities:
        result = np.convolve(result, [1 - p, p])
    return result


def four_buses():
    """The number of passengers under four models that all have the mean 8."""
    k = np.arange(TICKETS + 1)
    couples = np.zeros(TICKETS + 1)
    couples[::2] = binom.pmf(np.arange(6), 5, SHOW)
    return {
        "independent, all 0.8": binom.pmf(k, TICKETS, SHOW),
        "five with 0.95, five with 0.65": unequal([HIGH] * 5 + [LOW] * 5),
        "five couples": couples,
        "good days 0.95, bad days 0.65": (binom.pmf(k, TICKETS, HIGH) + binom.pmf(k, TICKETS, LOW)) / 2,
    }


def largest_errors(n, p):
    """Largest error of P(X <= k): normal without and with continuity correction, Poisson."""
    k = np.arange(n + 1)
    exact = binom.cdf(k, n, p)
    sd = sqrt(n * p * (1 - p))
    beyond = np.arange(n + 1, 3 * n)  # the Poisson distribution goes on after n
    return (
        np.abs(norm.cdf((k - n * p) / sd) - exact).max(),
        np.abs(norm.cdf((k + 0.5 - n * p) / sd) - exact).max(),
        max(np.abs(poisson.cdf(k, n * p) - exact).max(), poisson.sf(beyond, n * p).max()),
    )


def ways_figure():
    n = 4
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11, 4.6), width_ratios=[1.35, 1])
    for k in range(n + 1):
        strings = [s for s in product("01", repeat=n) if s.count("1") == k]
        for row, s in enumerate(strings):
            for i, c in enumerate(s):
                face = C.blue if c == "1" else "white"
                ax.plot(k + (i - 1.5) * 0.17, row, "o", ms=9.5, mfc=face, mec=C.blue, mew=1.3)
        single = SHOW**k * (1 - SHOW) ** (n - k)
        ax.text(k, -0.95, f"{single:.4f}\neach", ha="center", va="top", color=C.gray)
        right.bar(k, pmf(k, n, SHOW), color=C.blue, width=0.8)
        right.text(
            k,
            pmf(k, n, SHOW) + 0.008,
            f"{len(strings)} ×\n{single:.4f}",
            ha="center",
            color=C.ink,
            fontsize=10,
        )
    ax.set(xlim=(-0.6, 4.6), ylim=(-0.6, 5.7), title="All 16 ways it can go with four tickets", yticks=[])
    ax.set_xticks([])
    ax.grid(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    right.set(xlabel="passengers who come", ylabel="probability", title="Ways times probability")
    right.set(ylim=(0, 0.48), xticks=range(5))
    save(fig, __file__, "ways")


def bus_figure():
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.3), width_ratios=[1.25, 1])
    for k in range(TICKETS + 1):
        p = pmf(k, TICKETS, SHOW)
        color = C.red if k > SEATS else C.blue
        ax.bar(k, p, color=color, width=0.85)
        if p > 0.004:
            ax.text(k, p + 0.005, f"{p:.3f}", ha="center", color=color, fontsize=10)
    ax.text(9.5, 0.315, "too many:\n0.376", color=C.red, ha="center", weight="bold")
    ax.set(xlabel="passengers who come", ylabel="probability", ylim=(0, 0.37), xticks=range(11))
    ax.set_title("Minibus, 10 tickets for 8 seats")
    n = np.arange(100, 117)
    risk = np.array([tail(COACH_SEATS, int(m), COACH_SHOW) for m in n])
    best = best_coach()
    right.axhline(0.05, color=C.gray, ls="--", lw=1.2)
    right.text(100, 0.065, "5%", color=C.gray)
    right.plot(n, risk, "o-", color=C.blue, ms=5)
    right.plot(best, risk[n == best], "o", color=C.orange, ms=9)
    right.annotate(
        f"{best} tickets", (best, risk[n == best][0]), (103.2, 0.32), color=C.orange, weight="bold", ha="center",
        arrowprops={"arrowstyle": "->", "color": C.orange, "shrinkB": 6},
    )  # fmt: skip
    right.set(
        xlabel="tickets sold", ylabel="probability of too many", title="Coach with 100 seats", ylim=(0, 1)
    )
    save(fig, __file__, "bus")


def parameters_figure():
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.3))
    k = np.arange(21)
    for p, color, spot in [
        (0.05, C.aqua, (1.7, 0.34)),
        (0.5, C.blue, (10, 0.19)),
        (0.8, C.orange, (16, 0.232)),
    ]:
        ax.vlines(k, 0, binom.pmf(k, 20, p), color=color, lw=6, alpha=0.75)
        ax.text(*spot, f"$p={p}$", color=color, ha="left" if p < 0.1 else "center", fontsize=12.5)
    ax.set(xlabel="successes in 20 trials", ylabel="probability", ylim=(0, 0.4), xticks=range(0, 21, 4))
    ax.set_title("The probability moves and skews")
    for n, color, spot in [(10, C.aqua, (0.36, 2.0)), (100, C.blue, (0.62, 6)), (1000, C.orange, (0.66, 22))]:
        k = np.arange(n + 1)
        right.plot(k / n, binom.pmf(k, n, 0.8) * n, color=color, drawstyle="steps-mid")
        right.text(*spot, f"$n={n:,}$".replace(",", "{,}"), color=color, fontsize=12.5)
    right.set(xlabel="share of successes, $p=0.8$", ylabel="probability per unit of the share", xlim=(0.3, 1))
    right.set(title="More trials narrow the share", ylim=(0, 34))
    save(fig, __file__, "parameters")


def approximations_figure():
    n = 100
    ps = np.logspace(np.log10(0.005), np.log10(0.5), 160)
    errors = np.array([largest_errors(n, p) for p in ps])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.loglog(ps, errors[:, 0], color=C.gray, ls="--", lw=1.4)
    ax.loglog(ps, errors[:, 1], color=C.blue)
    ax.loglog(ps, errors[:, 2], color=C.orange)
    ax.text(0.03, 0.2, "normal, no correction", color=C.gray)
    ax.text(0.0052, 0.045, "normal", color=C.blue, weight="bold")
    ax.text(0.0052, 0.0022, "Poisson", color=C.orange, weight="bold")
    ax.set_xticks(
        [0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5], ["0.005", "0.01", "0.02", "0.05", "0.1", "0.2", "0.5"]
    )
    ax.set_yticks(
        [0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.3],
        ["0.0003", "0.001", "0.003", "0.01", "0.03", "0.1", "0.3"],
    )
    ax.minorticks_off()
    ax.set(xlabel="$p$", ylabel="largest error of $P(X\\leq k)$", title="100 trials", ylim=(0.0002, 0.7))
    save(fig, __file__, "approximations")


def broken_figure():
    fig, axes = plt.subplots(2, 2, figsize=(11, 6.2), sharex=True, sharey=True)
    k = np.arange(TICKETS + 1)
    for ax, (name, probability) in zip(axes.flat, four_buses().items(), strict=True):
        ax.bar(k, probability, color=[C.red if i > SEATS else C.blue for i in k], width=0.85)
        variance = np.sum(probability * (k - 8) ** 2)
        ax.set_title(name[0].upper() + name[1:])
        ax.text(0.2, 0.33, f"variance {variance:.4g}", fontsize=12)
        ax.text(0.2, 0.27, f"too many: {probability[SEATS + 1 :].sum():.2f}", color=C.red, fontsize=12)
        ax.set(ylim=(0, 0.44), xticks=range(11))
    for ax in axes[1]:
        ax.set_xlabel("passengers who come")
    for ax in axes[:, 0]:
        ax.set_ylabel("probability")
    fig.tight_layout()
    save(fig, __file__, "broken")


def main():
    use_style()
    print("four tickets:", [round(pmf(k, 4, SHOW), 4) for k in range(5)])
    print(
        "minibus:",
        [round(pmf(k, TICKETS, SHOW), 4) for k in range(11)],
        "too many:",
        tail(SEATS, TICKETS, SHOW),
    )
    best = best_coach()
    for n in (best, best + 1):
        no_shows = n * (1 - COACH_SHOW)
        sd = sqrt(no_shows * COACH_SHOW)
        few = n - COACH_SEATS - 1  # too many passengers = at most this many stay away
        print(
            f"coach {n}: exact {tail(COACH_SEATS, n, COACH_SHOW):.4f}, mean {n * COACH_SHOW:.1f}, sd {sd:.2f},",
            f"normal {norm.sf((COACH_SEATS + 0.5 - n * COACH_SHOW) / sd):.4f}, Poisson {poisson.cdf(few, no_shows):.4f}",
        )
    print("coach with couples:", tail(COACH_SEATS // 2, best // 2, COACH_SHOW))
    for name, probability in four_buses().items():
        k = np.arange(TICKETS + 1)
        print(
            f"{name}: mean {np.sum(k * probability):.2f}, variance {np.sum((k - 8) ** 2 * probability):.3f},",
            f"too many {probability[SEATS + 1 :].sum():.3f},",
            f"left behind {np.sum(np.maximum(k - SEATS, 0) * probability):.2f}",
        )
    print("errors of P(X <= k): normal, normal with correction, Poisson")
    for n in (20, 100, 1000):
        for p in (0.5, 0.2, 0.1, 0.01):
            skew = (1 - 2 * p) / sqrt(n * p * (1 - p))
            print(n, p, [f"{e:.4f}" for e in largest_errors(n, p)], f"skewness {skew:.3f}")
    print("audit:", pmf(7, 10, 0.9), tail(7, 10, 0.9), 1 - tail(4, 10, 0.9))
    print("cards:", pmf(2, 5, 0.5), hypergeom.pmf(2, 52, 26, 5))
    rng = np.random.default_rng(3)
    print("simulated:", (rng.random((100_000, TICKETS)) < SHOW).sum(axis=1)[:10])
    ways_figure()
    bus_figure()
    parameters_figure()
    approximations_figure()
    broken_figure()


if __name__ == "__main__":
    main()
