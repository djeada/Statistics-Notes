"""Numbers and figures for notes/foundations/introduction_to_statistics.md.

A made-up gym with 4,000 members: how often does a member train in a week?
"""

import sys
from itertools import combinations
from math import sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

VISITS = np.arange(6)
BASIC = np.array([1400, 700, 200, 60, 20, 20])  # members with the cheap contract
PREMIUM = np.array([200, 300, 400, 340, 180, 180])
MEMBERS = BASIC + PREMIUM  # members who train 0, 1, ..., 5 times a week
SIZES = (10, 40, 160)
REPETITIONS = 20_000

# Eight members: visits in four weeks without the training plan. The plan adds two visits.
WITHOUT_PLAN = np.array([1, 2, 3, 4, 6, 8, 10, 14])
EFFECT = 2


def mean_and_variance(counts):
    """Mean and variance (divided by N) of a population given as counts per value."""
    mean = VISITS @ counts / counts.sum()
    return mean, VISITS**2 @ counts / counts.sum() - mean**2


def door_counts():
    """How often a person with x visits is met at the door in a week: x times."""
    return VISITS * MEMBERS


def surveys(counts, n, rng):
    """Means of many samples of n, drawn without replacement."""
    return rng.multivariate_hypergeometric(counts, n, size=REPETITIONS) @ VISITS / n


def differences():
    """Mean with the plan minus mean without it, for each way to give it to four of eight."""
    out = []
    for chosen in combinations(range(8), 4):
        plan = np.isin(np.arange(8), chosen)
        out.append((WITHOUT_PLAN[plan] + EFFECT).mean() - WITHOUT_PLAN[~plan].mean())
    return np.array(out)


def figure_door():
    fig, ax = plt.subplots(figsize=(7.6, 4.2))
    door = door_counts()
    for shift, counts, color in ((-0.2, MEMBERS, C.blue), (0.2, door, C.orange)):
        share = 100 * counts / counts.sum()
        ax.bar(VISITS + shift, share, width=0.38, color=color)
        for x, s in zip(VISITS, share):
            ax.text(x + shift, s + 0.7, f"{s:.0f}%", ha="center", fontsize=9.5, color=color)
    ax.text(0.45, 37, "all members, mean 1.3", color=C.blue)
    ax.text(2.6, 26.5, "people met at the door, mean 2.9", color=C.orange)
    ax.set(xlabel="visits per week", ylabel="share in percent", ylim=(0, 44))
    ax.set_title("The door does not show the members as they are")
    ax.grid(axis="x", visible=False)
    save(fig, __file__, "door")


def figure_surveys(rng):
    fig, axes = plt.subplots(3, 1, figsize=(7.6, 5.6), sharex=True)
    for ax, n in zip(axes, SIZES):
        for counts, color in ((MEMBERS, C.blue), (door_counts(), C.orange)):
            means = surveys(counts, n, rng)
            step = max(1 / n, 0.05)
            bins = np.arange(-0.5 / n, 5, step)
            ax.hist(means, bins=bins, color=color, alpha=0.85, density=True)
        ax.axvline(1.3, color=C.ink, lw=1.2, ls="--")
        ax.set_yticks([])
        ax.spines["left"].set_visible(False)
        ax.text(4.6, ax.get_ylim()[1] * 0.6, f"n = {n}", ha="right", color=C.ink)
        ax.grid(axis="y", visible=False)
    top = axes[0].get_ylim()[1]
    axes[0].set_ylim(0, top * 1.25)
    axes[0].text(0.03, top * 0.98, "names from the list", color=C.blue)
    axes[0].text(3.2, top * 0.98, "interviews at the door", color=C.orange)
    axes[0].text(1.36, top * 1.12, "truth 1.3", color=C.ink, fontsize=10)
    axes[-1].set(xlabel="mean number of visits found by one survey", xlim=(0, 4.7))
    axes[0].set_title("Larger samples reduce the spread, not the bias")
    fig.tight_layout()
    save(fig, __file__, "surveys")


def figure_assignment():
    d = differences()
    values, counts = np.unique(d, return_counts=True)
    fig, ax = plt.subplots(figsize=(7.6, 3.8))
    ax.bar(values, counts, width=0.38, color=C.blue)
    ax.bar(d.max(), 1, width=0.38, color=C.red)
    ax.axvline(EFFECT, color=C.ink, lw=1.2, ls="--")
    ax.text(EFFECT + 0.15, counts.max() + 0.55, "true effect 2", fontsize=10)
    ax.annotate(
        "the keenest four\nsign up themselves",
        (d.max(), 1.1), (d.max(), 3.0), ha="center", color=C.red,
        arrowprops={"arrowstyle": "->", "color": C.red},
    )  # fmt: skip
    ax.set(xlabel="mean with the plan minus mean without it", ylabel="number of assignments")
    ax.set(ylim=(0, counts.max() + 1.3), xlim=(-6, 10.8))
    ax.set_title("All 70 ways to give the plan to four of eight members")
    ax.grid(axis="x", visible=False)
    save(fig, __file__, "assignment")


def main():
    use_style()
    rng = np.random.default_rng(1)
    N = MEMBERS.sum()
    mu, var = mean_and_variance(MEMBERS)
    print(f"{N} members, {VISITS @ MEMBERS} visits, mean {mu:.4f}, variance {var:.4f}, sd {sqrt(var):.4f}")
    door = door_counts()
    door_mean, door_var = mean_and_variance(door)
    print("met at the door:", door, f"mean {door_mean:.4f}, sd {sqrt(door_var):.4f}")
    print(f"mu + var/mu = {mu + var / mu:.4f}; bill {N * door_mean:.0f} visits")
    came = door[1:] / VISITS[1:]
    print(f"weights 1/x: {door.sum()} / {came.sum():.0f} = {door.sum() / came.sum():.4f}")

    print("three samples of ten names:")
    population = np.repeat(VISITS, MEMBERS)
    for _ in range(3):
        sample = rng.choice(population, 10, replace=False)
        print("  ", sample, sample.mean())
    for n in SIZES:
        a, b = surveys(MEMBERS, n, rng), surveys(door, n, rng)
        print(
            f"n={n:3d}: list {a.mean():.3f} sd {a.std():.3f} (formula {sqrt(var / n):.3f}),"
            f" door {b.mean():.3f} sd {b.std():.3f} (formula {sqrt(door_var / n):.3f})"
        )

    answer = np.where(VISITS > 0, 0.8, 0.3) * MEMBERS
    print(
        f"with non-response: {VISITS @ answer:.0f} / {answer.sum():.0f} = {VISITS @ answer / answer.sum():.4f}"
    )

    (m1, v1), (m2, v2) = mean_and_variance(BASIC), mean_and_variance(PREMIUM)
    within = (BASIC.sum() * v1 + PREMIUM.sum() * v2) / N
    print(
        f"strata: means {m1:.3f} {m2:.3f}, within variance {within:.4f}, sd for 40: {sqrt(within / 40):.4f}"
    )
    print(f"equivalent simple random sample: {40 * var / within:.1f}")

    d = differences()
    print(f"{len(d)} assignments: mean {d.mean():.4f}, sd {d.std():.3f}, from {d.min()} to {d.max()}")

    figure_door()
    figure_surveys(rng)
    figure_assignment()


if __name__ == "__main__":
    main()
