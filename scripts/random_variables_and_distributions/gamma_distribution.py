"""Numbers and figures for notes/random_variables_and_distributions/continuous/gamma_distribution.md.

python scripts/random_variables_and_distributions/gamma_distribution.py

The lengths of 62 strikes in question 4 are from Kennan (1985), as shipped with statsmodels.
"""

import sys
from math import exp, factorial, log, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import gamma, lognorm, poisson
from statsmodels.datasets import strikes

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up ferry: it leaves when three more cars have come, one every five minutes on average.
CARS, RATE = 3, 0.2


def longer(t, k=CARS, rate=RATE):
    """P(T > t): fewer than k events have happened by the time t."""
    return exp(-rate * t) * sum((rate * t) ** j / factorial(j) for j in range(k))


def density(t, k=CARS, rate=RATE):
    return rate**k * t ** (k - 1) * np.exp(-rate * t) / factorial(k - 1)


def hazard(t):
    """Departures per minute among the ferries that are still waiting at the time t."""
    return density(t) / longer(t)


def remaining(t):
    """Expected further wait if the ferry has not left at the time t."""
    weights = [exp(-RATE * t) * (RATE * t) ** j / factorial(j) for j in range(CARS)]
    return sum(w * (CARS - j) / RATE for j, w in enumerate(weights)) / sum(weights)


def lognormal_twin():
    """The log-normal distribution with the mean and the standard deviation of the ferry."""
    mean, variance = CARS / RATE, CARS / RATE**2
    s2 = log(1 + variance / mean**2)
    return lognorm(sqrt(s2), scale=mean * exp(-s2 / 2))


def by_moments(x):
    mean, variance = np.mean(x), np.var(x, ddof=1)
    return mean**2 / variance, mean / variance


def ferry_figure():
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.2))
    k = np.arange(13)
    ax.bar(k, poisson.pmf(k, 4), color=[C.red if i < CARS else C.light for i in k], width=0.85)
    ax.text(-0.4, 0.21, "fewer than three:\n0.238", color=C.red)
    ax.set(title="Cars that come within 20 minutes", xlabel="cars", ylabel="probability", ylim=(0, 0.25))
    t = np.linspace(0, 60, 600)
    right.plot(t, density(t), color=C.blue)
    right.fill_between(t, density(t), where=t >= 20, color=C.red, alpha=0.35, lw=0)
    right.text(27, 0.023, "later than 20 minutes:\n0.238", color=C.red)
    right.set(
        title="Time until the third car", xlabel="minutes", ylabel="density", ylim=(0, 0.06), xlim=(0, 60)
    )
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "ferry")


def parameters_figure():
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.2))
    t = np.linspace(0.01, 14, 800)
    for a, color, spot in [
        (0.5, C.violet, (0.4, 1.05)),
        (1, C.aqua, (0.6, 0.68)),
        (3, C.blue, (2.7, 0.28)),
        (7, C.orange, (6.8, 0.18)),
    ]:
        ax.plot(t, gamma.pdf(t, a), color=color)
        ax.text(*spot, rf"$\alpha={a}$", color=color, fontsize=12.5)
    ax.set(title=r"The shape, with $\lambda=1$", xlabel="$x$", ylabel="density", ylim=(0, 1.2), xlim=(0, 14))
    t = np.linspace(0, 60, 800)
    for rate, color, spot in [
        (0.1, C.aqua, (40, 0.018)),
        (0.2, C.blue, (16, 0.046)),
        (0.4, C.orange, (8.3, 0.097)),
    ]:
        right.plot(t, density(t, rate=rate), color=color)
        right.text(*spot, rf"$\lambda={rate}$", color=color, fontsize=12.5)
    right.set(
        title=r"The rate, with $\alpha=3$", xlabel="$x$", ylabel="density", ylim=(0, 0.12), xlim=(0, 60)
    )
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "parameters")


def hazard_figure():
    t = np.linspace(0.01, 60, 500)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(t, [hazard(x) for x in t], color=C.blue)
    ax.axhline(RATE, color=C.gray, ls="--", lw=1.3)
    ax.text(1, 0.206, "one car missing: 0.2 per minute", color=C.gray)
    ax.plot(20, hazard(20), "o", color=C.blue)
    ax.text(21.5, hazard(20) - 0.004, "after 20 minutes: 0.123", color=C.blue, va="top")
    ax.set(xlabel="minutes waited so far", ylabel="departures per minute", ylim=(0, 0.23), xlim=(0, 60))
    save(fig, __file__, "hazard")


def tails_figure():
    twin = lognormal_twin()
    t = np.linspace(0.05, 100, 1000)
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.2))
    ax.plot(t, density(t), color=C.blue)
    ax.plot(t, twin.pdf(t), color=C.orange)
    ax.text(16.3, 0.051, "gamma", color=C.blue)
    ax.text(13.6, 0.063, "log-normal", color=C.orange)
    ax.set(
        title="Mean 15, standard deviation 8.7", xlabel="$x$", ylabel="density", xlim=(0, 60), ylim=(0, 0.075)
    )
    right.semilogy(t, [longer(x) for x in t], color=C.blue)
    right.semilogy(t, twin.sf(t), color=C.orange)
    right.text(56, 5e-5, "gamma", color=C.blue, ha="right")
    right.text(70, 2.2e-3, "log-normal", color=C.orange)
    right.set(
        title="The far tail",
        xlabel="$x$",
        ylabel="probability of a larger value",
        xlim=(0, 100),
        ylim=(1e-6, 1.5),
    )
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "tails")


def main():
    use_style()
    wait = gamma(CARS, scale=1 / RATE)
    print("P(T > 20):", longer(20), " by scipy:", wait.sf(20))
    print(f"mean {wait.mean()}, sd {wait.std():.2f}, median {wait.median():.1f}, 95%: {wait.ppf(0.95):.1f}")
    print("mistaken gamma(3, 0.2): mean", gamma(CARS, RATE).mean())
    rng = np.random.default_rng(4)
    total = rng.exponential(1 / RATE, size=(200_000, CARS)).sum(axis=1)
    print(f"simulated: mean {total.mean():.1f}, P(T > 20) {np.mean(total > 20):.3f}")
    print("remaining after 0 and 20 minutes:", remaining(0), remaining(20), " hazard after 20:", hazard(20))
    twin = lognormal_twin()
    for t in (20, 30, 60, 90):
        print(
            f"P(X > {t}): gamma {longer(t):.3g}, log-normal {twin.sf(t):.3g}, ratio {twin.sf(t) / longer(t):.1f}"
        )
    print("floods: P(X <= 6) =", 1 - longer(6, 2, 1 / 3))
    days = strikes.load_pandas().data["duration"].to_numpy()
    print(
        f"strikes: n {len(days)}, mean {days.mean():.1f}, s {days.std(ddof=1):.1f}, by moments",
        by_moments(days),
    )
    print("  maximum likelihood: shape", gamma.fit(days, floc=0)[0])
    ferry_figure()
    parameters_figure()
    hazard_figure()
    tails_figure()


if __name__ == "__main__":
    main()
