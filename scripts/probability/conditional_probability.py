"""Numbers and figures for notes/probability/conditional_probability.md.

python scripts/probability/conditional_probability.py
"""

import sys
from fractions import Fraction as F
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

DICE = list(product(range(1, 7), repeat=2))
FAIR, BENT = F(1, 2), F(9, 10)  # P(heads) of the two coins


def given(event, condition, outcomes=DICE):
    """P(event | condition) for equally likely outcomes: count inside the condition."""
    inside = [o for o in outcomes if condition(o)]
    return F(sum(map(event, inside)), len(inside))


def shared_birthday(n, days=365):
    different = F(1)
    for k in range(n):
        different *= F(days - k, days)
    return 1 - different


def matches_mine(n, days=365):
    """Somebody among the other n - 1 people in a group of n shares my birthday."""
    return 1 - F(days - 1, days) ** (n - 1)


def monty_hall(host_knows=True, prefers_three=F(1, 2)):
    """We picked door 1. P(car, opened door) for all cases, as {(car, opened): p}."""
    third = F(1, 3)
    if host_knows:
        return {
            (1, 2): third * (1 - prefers_three),
            (1, 3): third * prefers_three,
            (2, 3): third,
            (3, 2): third,
        }
    return {(car, opened): third / 2 for car in (1, 2, 3) for opened in (2, 3)}


def switching_wins(cases):
    """P(car behind 2 | door 3 opened and no car there)."""
    seen = {car: p for (car, opened), p in cases.items() if opened == 3 and car != 3}
    return seen[2] / sum(seen.values())


def restrict():
    fig, axes = plt.subplots(1, 2, figsize=(10, 5))
    for ax, total, color in [(axes[0], 8, C.orange), (axes[1], 7, C.blue)]:
        for first, second in DICE:
            inside, hit = first == 3, first + second == total
            ax.add_patch(
                plt.Rectangle(
                    (second - 0.46, first - 0.46), 0.92, 0.92, fc=color if hit else "#ececec",
                    alpha=1 if inside else 0.45, ec="none",
                )
            )  # fmt: skip
            ax.text(
                second, first, f"{first},{second}", ha="center", va="center", fontsize=10,
                color="white" if hit and inside else C.ink, alpha=1 if inside else 0.5,
            )  # fmt: skip
        ax.add_patch(plt.Rectangle((0.48, 2.48), 6.04, 1.04, fill=False, ec=C.ink, lw=2.2))
        before = given(lambda o, t=total: sum(o) == t, lambda o: True)
        after = given(lambda o, t=total: sum(o) == t, lambda o: o[0] == 3)
        ax.set(xlim=(0.4, 6.6), ylim=(0.4, 6.6), xlabel="second die", ylabel="first die")
        ax.set_title(f"Sum {total}: before {before.numerator * 36 // before.denominator}/36, after {after}")
        ax.set_aspect("equal")
        ax.grid(False)
        ax.set_xticks(range(1, 7))
        ax.set_yticks(range(1, 7))
        for side in ("left", "bottom"):
            ax.spines[side].set_visible(False)
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "restrict")


def birthday():
    n = np.arange(1, 81)
    pair = [float(shared_birthday(int(k))) for k in n]
    mine = [float(matches_mine(int(k))) for k in n]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.axhline(0.5, color=C.gray, ls="--", lw=1)
    ax.plot(n, pair, color=C.blue)
    ax.plot(n, mine, color=C.orange)
    ax.plot(23, pair[22], "o", color=C.blue)
    ax.text(24.5, 0.46, "23 people: 50.7%", color=C.blue)
    ax.text(46, 0.76, "any two people\nshare a birthday", color=C.blue)
    ax.text(50, 0.23, "somebody shares my birthday", color=C.orange, ha="center")
    ax.set(xlabel="people in the room", ylabel="probability", ylim=(0, 1.03), xlim=(0, 80))
    ax.set_title("Birthdays: any pair, or a pair with me")
    save(fig, __file__, "birthday")


def doors():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    titles = ["The host knows and avoids the car", "The host opens 2 or 3 blindly"]
    for ax, title, knows in zip(axes, titles, (True, False), strict=True):
        for (car, opened), p in monty_hall(knows).items():
            seen = opened == 3 and car != 3
            height = float(3 * p)
            bottom = 0 if opened == 3 else 1 - height
            face = (C.blue if car == 1 else C.orange) if seen else "#ececec"
            ax.add_patch(plt.Rectangle(((car - 1) / 3, bottom), 1 / 3, height, fc=face, ec="white", lw=3))
            text = f"opens {opened}"
            if opened == car:
                text += "\nand shows the car"
            ax.text(
                (car - 0.5) / 3, bottom + height / 2, f"{text}\n{p}", ha="center", va="center",
                color="white" if seen else C.gray, weight="bold" if seen else "normal",
            )  # fmt: skip
        odds = switching_wins(monty_hall(knows))
        ax.set_title(f"{title}: switching wins {odds}", fontsize=11.5)
        ax.set_xticks([1 / 6, 1 / 2, 5 / 6], ["car behind 1\n(our door)", "car behind 2", "car behind 3"])
        ax.set(xlim=(0, 1), ylim=(0, 1), yticks=[])
        ax.grid(False)
        for side in ("left", "bottom"):
            ax.spines[side].set_visible(False)
        ax.tick_params(length=0)
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "doors")


def main():
    use_style()
    for total in (8, 7):
        is_sum = lambda o, t=total: sum(o) == t
        first_three = lambda o: o[0] == 3
        print(
            f"sum {total}: P = {given(is_sum, lambda o: True)}, given first 3: {given(is_sum, first_three)},",
            f"first 3 given the sum: {given(first_three, is_sum)}",
        )
    for n in (2, 3, 4, 10, 23, 30, 50):
        print(f"birthday {n}: {float(shared_birthday(n)):.4f}, mine {float(matches_mine(n)):.4f}")
    print("first group size above one half:", next(n for n in range(1, 400) if shared_birthday(n) > F(1, 2)))
    print("the same for my birthday:", next(n for n in range(1, 400) if matches_mine(n) > F(1, 2)))
    heads = (FAIR + BENT) / 2
    both = (FAIR**2 + BENT**2) / 2
    print(
        "coins: P(H) =", heads, "P(HH) =", both, float(both), "P(H2|H1) =", both / heads, float(both / heads)
    )
    for knows in (True, False):
        print("host knows:", knows, "switching wins", switching_wins(monty_hall(knows)))
    print(
        "host prefers 3 with q:",
        {str(q): str(switching_wins(monty_hall(True, q))) for q in (F(0), F(1, 2), F(1))},
    )
    restrict()
    birthday()
    doors()


if __name__ == "__main__":
    main()
