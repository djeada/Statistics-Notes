"""Numbers and figures for notes/probability/total_probability.md.

python scripts/probability/total_probability.py
"""

import sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Made-up commuters: weather -> (share of the days, probability of being late on such a day).
ANNA = {"dry": (F(60, 100), F(5, 100)), "rain": (F(30, 100), F(20, 100)), "snow": (F(10, 100), F(50, 100))}
BEN = {"dry": (F(90, 100), F(6, 100)), "rain": (F(8, 100), F(25, 100)), "snow": (F(2, 100), F(60, 100))}
DELAY = {"dry": 2, "rain": 5, "snow": 20}  # Anna's mean delay in minutes

TWO_DICE = {s: F(6 - abs(s - 7), 36) for s in range(2, 13)}


def total(cases):
    """Law of total probability for cases {name: (weight, rate)}."""
    if sum(w for w, _ in cases.values()) != 1:
        raise ValueError("the cases are not a partition: their probabilities do not add up to 1")
    return sum(w * rate for w, rate in cases.values())


def craps(first):
    """Probability of winning craps after the first throw."""
    if first in (7, 11):
        return F(1)
    if first in (2, 3, 12):
        return F(0)
    return TWO_DICE[first] / (TWO_DICE[first] + TWO_DICE[7])


def urns(n, draws):
    """P(all draws white, with replacement) when one of n + 1 urns with white shares 0, 1/n, ..., 1 is picked."""
    return sum(F(i, n) ** draws for i in range(n + 1)) / (n + 1)


def draw_partition(ax, cases, colors):
    """Columns as wide as the probability of the case and filled up to the rate."""
    left = 0
    for (weight, rate), color in zip(cases.values(), colors, strict=True):
        ax.add_patch(plt.Rectangle((left, 0), float(weight), 1, fc="#f4f4f4", ec="white", lw=2))
        ax.add_patch(plt.Rectangle((left, 0), float(weight), float(rate), fc=color, ec="white", lw=2))
        left += float(weight)
    ax.grid(False)


def weather(cases, name, title, reference=None):
    fig, ax = plt.subplots(figsize=(8, 4.6))
    draw_partition(ax, cases, (C.blue, C.aqua, C.violet))
    left, level = 0, float(total(cases))
    for (kind, (weight, rate)), color in zip(cases.items(), (C.blue, C.aqua, C.violet), strict=True):
        middle, low = left + float(weight) / 2, rate < level
        ax.text(
            # The narrow last column carries its name on the right.
            middle if weight > F(5, 100) else 1.015, -0.02, f"{kind} {float(weight):.0%}", va="top",
            ha="center" if weight > F(5, 100) else "left", color=color, weight="bold",
        )  # fmt: skip
        ax.text(
            middle, float(rate) / 2 - 0.002 if low else float(rate) + 0.012, f"{float(rate):.0%}", ha="center",
            va="center" if low else "bottom", color="white" if low else color, weight="bold",
        )  # fmt: skip
        left += float(weight)
    ax.plot([0, 1], [level, level], color=C.orange, lw=2, ls="--")
    ax.text(1.01, level, f"late on\n{100 * float(level):.3g}%\nof all days", color=C.orange, va="center")
    if reference is not None:
        ax.plot([0, 1], [float(reference)] * 2, color=C.gray, lw=1.3, ls=":")
        ax.text(0.01, float(reference) + 0.01, f"Anna: {float(reference):.0%}", color=C.gray, va="bottom")
    ax.set(xlim=(0, 1), ylim=(0, 0.68), title=title, ylabel="probability of being late")
    ax.set_yticks([0, 0.2, 0.4, 0.6], ["0%", "20%", "40%", "60%"])
    ax.set_xticks([])
    save(fig, __file__, name)


def craps_figure():
    order = (7, 11, 6, 8, 5, 9, 4, 10, 2, 3, 12)
    cases = {s: (TWO_DICE[s], craps(s)) for s in order}
    fig, ax = plt.subplots(figsize=(9.4, 4.6))
    groups = {7: C.blue, 11: C.blue, 6: C.aqua, 8: C.aqua, 5: C.aqua, 9: C.aqua, 4: C.aqua, 10: C.aqua}
    draw_partition(ax, cases, [groups.get(s, C.gray) for s in order])
    left = 0
    for s, (weight, rate) in cases.items():
        middle = left + float(weight) / 2
        ax.text(middle, -0.02, s, ha="center", va="top", color=C.ink, weight="bold")
        if 0 < rate < 1:
            ax.text(middle, float(rate) - 0.03, rate, ha="center", va="top", color="white", weight="bold")
        left += float(weight)
    level = float(total(cases))
    ax.plot([0, 1], [level, level], color=C.orange, ls="--")
    ax.text(1.01, level, f"win with\nprobability\n{level:.3f}", color=C.orange, va="center")
    ax.text(3 / 36, 0.85, "wins\nat once", ha="center", color="white", weight="bold")
    ax.text(20 / 36, 0.7, "game goes on: this number again before a 7?", ha="center", color=C.aqua)
    ax.text(34 / 36, 0.7, "loses\nat once", ha="center", color=C.gray)
    ax.set(xlim=(0, 1), ylim=(0, 1), ylabel="probability of winning")
    ax.set_xticks([])
    ax.set_xlabel("sum of the first throw, width = probability", labelpad=20)
    ax.set_title("Craps, divided by the first throw")
    save(fig, __file__, "craps")


def main():
    use_style()
    for name, person in (("Anna", ANNA), ("Ben", BEN)):
        parts = {k: float(w * r) for k, (w, r) in person.items()}
        print(
            name,
            parts,
            "total",
            float(total(person)),
            "plain mean",
            float(sum(r for _, r in person.values()) / 3),
        )
    moved = {k: (BEN[k][0], ANNA[k][1]) for k in ANNA}
    print("Anna in Ben's town:", float(total(moved)))
    print("Anna's mean delay:", float(sum(ANNA[k][0] * DELAY[k] for k in ANNA)))
    print("snow, given late:", float(ANNA["snow"][0] * ANNA["snow"][1] / total(ANNA)))
    game = sum(TWO_DICE[s] * craps(s) for s in TWO_DICE)
    print(
        "craps:",
        {s: str(craps(s)) for s in TWO_DICE},
        game,
        float(game),
        "loss per dollar",
        float(1 - 2 * game),
    )
    for n in (2, 10, 1000):
        print(
            f"{n + 1} urns: white {urns(n, 1)}, twice {float(urns(n, 2)):.4f}, again {float(2 * urns(n, 2)):.4f}"
        )
    weather(ANNA, "anna", "Anna's days, divided by the weather")
    weather(BEN, "ben", "Ben's days: worse in any weather, late less often", total(ANNA))
    craps_figure()


if __name__ == "__main__":
    main()
