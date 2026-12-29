"""Numbers and figures for notes/random_variables_and_distributions/continuous/exponential_distribution.md.

python scripts/random_variables_and_distributions/exponential_distribution.py
"""

import sys
from math import exp, log
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

RATE = 0.1  # customers per minute in a made-up shop: one every ten minutes, six per hour
BUSY, QUIET = 12 / 60, 2 / 60  # rates on two kinds of days


def survival(t, rate=RATE):
    """P(X > t)."""
    return np.exp(-rate * np.asarray(t, float))


def density(t, rate=RATE):
    return rate * survival(t, rate)


def arrivals(rng, minutes, rate=RATE):
    """Times of the customers: running sums of exponential gaps."""
    n = int(rate * minutes + 10 * np.sqrt(rate * minutes) + 20)
    times = np.cumsum(rng.exponential(1 / rate, n))
    return times[times < minutes]


def quiet_after(t):
    """P(quiet day | nobody for t minutes), if both kinds of days are equally common."""
    busy, quiet = exp(-BUSY * t), exp(-QUIET * t)
    return quiet / (busy + quiet)


def remaining_wait(t):
    """Mean further wait after t minutes without a customer on a day of unknown kind."""
    q = quiet_after(t)
    return q / QUIET + (1 - q) / BUSY


def memory_figure():
    t = np.linspace(0, 60, 400)
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.2))
    axes[0].plot(t, survival(t), color=C.blue)
    late = t[t >= 20]
    axes[0].fill_between(late, survival(late), color=C.orange, alpha=0.4, lw=0)
    axes[0].plot([20, 20], [0, survival(20)], color=C.orange)
    axes[0].annotate(
        "13.5% of all waits\nlast longer than 20 minutes", (24, 0.06), (24, 0.32), color=C.orange, weight="bold",
        arrowprops={"arrowstyle": "->", "color": C.orange},
    )  # fmt: skip
    axes[0].set(
        title="From the start", xlabel="minutes since the last customer", ylabel="share still waiting"
    )
    axes[1].fill_between(late, survival(late) / survival(20), color=C.orange, alpha=0.4, lw=0)
    axes[1].plot(late, survival(late) / survival(20), color=C.orange)
    axes[1].plot(late[::20], survival(late[::20] - 20), "o", color=C.blue, ms=6)
    axes[1].text(23.5, 0.95, "orange: the rest, scaled to 1", color=C.orange, weight="bold")
    axes[1].text(23.5, 0.87, "blue: first curve, started at 20", color=C.blue, weight="bold")
    axes[1].set(title="Only those who have waited 20 minutes", xlabel="minutes since the last customer")
    for ax in axes:
        ax.set(xlim=(0, 60), ylim=(0, 1.04), xticks=range(0, 61, 10))
    fig.tight_layout()
    save(fig, __file__, "memory")


def rates_figure():
    t = np.linspace(0, 45, 500)
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.1))
    for rate, color, spot in (
        (0.2, C.orange, (1.9, 0.165)),
        (0.1, C.blue, (7, 0.062)),
        (0.05, C.violet, (21, 0.023)),
    ):
        axes[0].plot(t, density(t, rate), color=color)
        axes[1].plot(t, 1 - survival(t, rate), color=color)
        axes[0].text(*spot, f"λ = {rate}, mean {1 / rate:.0f}", color=color, weight="bold")
        axes[1].plot(1 / rate, 1 - exp(-1), "o", color=color)
    axes[1].axhline(1 - exp(-1), color=C.gray, ls="--", lw=1.1, zorder=0)
    axes[1].text(44.5, 0.6, "63% at the mean", color=C.gray, ha="right", va="top")
    axes[0].set(
        title="Densities", xlabel="minutes", ylabel="density per minute", ylim=(0, 0.21), xlim=(0, 45)
    )
    axes[1].set(title="Distribution functions", xlabel="minutes", ylabel="F(t)", ylim=(0, 1.02), xlim=(0, 45))
    fig.tight_layout()
    save(fig, __file__, "rates")


def process_figure():
    rng = np.random.default_rng(14)
    fig = plt.figure(figsize=(10.6, 6))
    grid = fig.add_gridspec(2, 2, height_ratios=[1, 1.9])
    top, left, right = fig.add_subplot(grid[0, :]), fig.add_subplot(grid[1, 0]), fig.add_subplot(grid[1, 1])
    counts = []
    for hour in range(4):
        times = arrivals(rng, 60)
        counts.append(len(times))
        top.plot([0, 60], [-hour, -hour], color=C.light, lw=1.2, zorder=0)
        top.plot(times, np.full(len(times), -hour), "o", color=C.blue, ms=7)
        top.text(61, -hour, f"{len(times)} customers", va="center", color=C.orange, weight="bold")
    top.set(
        yticks=[0, -1, -2, -3], yticklabels=[f"hour {i}" for i in range(1, 5)], xlim=(0, 60), ylim=(-3.5, 0.5)
    )
    top.set(xlabel="minute", title="Four simulated hours")
    top.grid(False)
    times = arrivals(rng, 60 * 3000)
    t = np.linspace(0, 50, 300)
    left.hist(
        np.diff(times),
        bins=np.arange(0, 51, 2.5),
        color=C.blue,
        alpha=0.4,
        weights=np.full(len(times) - 1, 1 / (2.5 * len(times))),
    )
    left.plot(t, density(t), color=C.blue)
    left.set(
        title="Gaps: exponential", xlabel="minutes between two customers", ylabel="density", xlim=(0, 50)
    )
    per_hour = np.histogram(times, bins=np.arange(3001) * 60)[0]
    k = np.arange(0, 17)
    right.bar(k, [(per_hour == i).mean() for i in k], color=C.orange, alpha=0.5)
    right.plot(k, stats.poisson(6).pmf(k), "o", color=C.orange, ms=6)
    right.set(
        title="Counts: Poisson",
        xlabel="customers in one hour",
        ylabel="share of the hours",
        xticks=range(0, 17, 2),
    )
    fig.tight_layout()
    save(fig, __file__, "process")
    return counts


def ageing_figure():
    t = np.linspace(0, 40, 400)
    ageing = stats.weibull_min(2, scale=10 / stats.weibull_min(2).mean())
    p, fast, slow = 0.8, 0.2, 0.2 / 6  # mixture with mean 0.8 * 5 + 0.2 * 30 = 10
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    ax.semilogy(t, survival(t), color=C.blue)
    ax.semilogy(t, ageing.sf(t), color=C.orange)
    ax.semilogy(t, p * survival(t, fast) + (1 - p) * survival(t, slow), color=C.violet)
    ax.text(29, 0.017, "constant rate:\na straight line", color=C.blue, weight="bold", va="top")
    ax.text(15.6, 0.0135, "ageing: the end\nbecomes due", color=C.orange, weight="bold", ha="right", va="top")
    ax.text(
        25,
        0.125,
        "mixture of fast and slow:\nwho has waited long will wait longer",
        color=C.violet,
        weight="bold",
    )
    ax.set_yticks([1, 0.1, 0.01], ["100%", "10%", "1%"])
    ax.set(xlabel="minutes", ylabel="share still waiting", ylim=(0.005, 1.15), xlim=(0, 48))
    ax.set_title("Three waits with a mean of 10 minutes")
    save(fig, __file__, "ageing")


def main():
    use_style()
    print("still waiting after 10, 20, 30 minutes:", survival([10, 20, 30]).round(4))
    print("another 10 minutes after 20:", exp(-3) / exp(-2))
    print("median:", log(2) / RATE, " shorter than the mean:", 1 - exp(-1))
    print("empty for 20 minutes, steps of a minute and a second:", 0.9**20, (1 - RATE / 60) ** 1200)
    print("pump with mean 5 years: < 1 year", 1 - exp(-0.2), ", > 10 years", exp(-2))
    print("carbon-14: mean life", 5730 / log(2), ", 10% left after", 5730 * log(10) / log(2))
    for t in (0, 20):
        print(
            f"empty for {t} min: P(quiet day) = {quiet_after(t):.3f}, further wait {remaining_wait(t):.1f} min"
        )

    rng = np.random.default_rng(3)
    gaps = rng.exponential(1 / RATE, 1_000_000)
    print(f"mean {gaps.mean():.2f}, sd {gaps.std():.2f}, median {np.median(gaps):.2f}")
    print(f"after 20 minutes: {(gaps[gaps > 20] - 20).mean():.1f} more")
    buses = np.cumsum(gaps)
    you = rng.uniform(0, buses[-1], 200_000)
    following = np.searchsorted(buses, you)
    print(
        f"wait for a bus: {(buses[following] - you).mean():.1f}, length of the gap: {gaps[following].mean():.1f}"
    )

    memory_figure()
    rates_figure()
    print("customers in the four hours:", process_figure())
    ageing_figure()


if __name__ == "__main__":
    main()
