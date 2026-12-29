"""Numbers and figures for notes/probability/probability_tree.md.

python scripts/probability/probability_tree.py
"""

import sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

SET = F(6, 10)  # probability that player A wins a set or a point

# A tree is a list of branches (name, probability given the node, subtree). A leaf has the subtree [].


def marbles(red, green, draws):
    """Drawing without replacement."""
    if draws == 0:
        return []
    total = red + green
    branches = [("R", F(red, total), (red - 1, green)), ("G", F(green, total), (red, green - 1))]
    return [(name, p, marbles(*rest, draws - 1)) for name, p, rest in branches if p]


def match(needed, p=SET, a=0, b=0):
    """Sets are played until one player has won the needed number."""
    if needed in (a, b):
        return []
    return [("A", p, match(needed, p, a + 1, b)), ("B", 1 - p, match(needed, p, a, b + 1))]


def paths(tree, names=(), p=F(1)):
    """All leaves as (names along the path, product of the branches)."""
    if not tree:
        yield names, p
    for name, branch, subtree in tree:
        yield from paths(subtree, (*names, name), p * branch)


def chance(tree, event):
    return sum(p for names, p in paths(tree) if event(names))


def draw(ax, tree, color, branch=str, leaf=None, gap=0.17):
    """Draw a tree from left to right; leaves are one unit apart.

    ``branch`` formats a branch probability, ``leaf(names, p)`` returns the text and the color
    at the end of a path, ``color(names)`` the color of a node.
    """
    leaves = 0

    def place(subtree, names, p):
        nonlocal leaves
        x = len(names)
        if not subtree:
            y = -leaves
            leaves += 1
        else:
            children = [(place(s, (*names, n), p * q), q) for n, q, s in subtree]
            y = sum(c for c, _ in children) / len(children)
            for cy, q in children:
                ax.plot([x, x + 1], [y, cy], color=C.light, lw=2, zorder=1)
                ax.text(
                    x + 0.52, y + 0.52 * (cy - y), branch(q), ha="center", va="center", fontsize=11.5,
                    bbox={"fc": "white", "ec": "none", "pad": 1.5}, zorder=2,
                )  # fmt: skip
        if names:
            ax.text(
                x, y, names[-1], ha="center", va="center", color="white", weight="bold", zorder=4,
                bbox={"boxstyle": "round,pad=0.35", "fc": color(names), "ec": "white", "lw": 2},
            )  # fmt: skip
        else:
            ax.plot(x, y, "o", color=C.ink, ms=8, zorder=4)
        if not subtree and leaf:
            words, shade = leaf(names, p)
            ax.text(x + gap, y, words, va="center", color=shade, fontsize=11.5)
        return y

    place(tree, (), F(1))
    ax.set_axis_off()
    return leaves


def marbles_figure():
    fig, ax = plt.subplots(figsize=(8.6, 4.4))
    colors = {"R": C.red, "G": C.green}

    def leaf(names, p):
        mixed = len(set(names)) == 2
        return f"{p * 90} of 90", C.ink if mixed else C.gray

    def branch(p):
        whole = 10 if p in (F(6, 10), F(4, 10)) else 9
        return f"{p * whole}/{whole}"

    draw(ax, marbles(6, 4, 2), lambda n: colors[n[-1]], branch, leaf)
    ax.annotate("", (2.62, -0.72), (2.62, -2.28), arrowprops={"arrowstyle": "-", "color": C.orange, "lw": 2})
    ax.text(2.67, -1.5, "different colors:\n48 of 90", color=C.orange, va="center", weight="bold")
    for x, text in [(0.5, "first marble"), (1.5, "second marble"), (2.38, "whole path")]:
        ax.text(x, 0.62, text, ha="center", color=C.gray)
    ax.set(xlim=(-0.1, 3.35), ylim=(-3.5, 0.9))
    save(fig, __file__, "marbles")


def match_figure():
    fig, ax = plt.subplots(figsize=(9.4, 5.6))

    def leaf(names, p):
        winner = "A" if names.count("A") == 2 else "B"
        return f"{float(p):.3f}  {winner} wins", C.blue if winner == "A" else C.orange

    tree = match(2)
    draw(ax, tree, lambda n: C.blue if n[-1] == "A" else C.orange, lambda q: f"{float(q):.1f}", leaf)
    for x, text in [(0.5, "set 1"), (1.5, "set 2"), (2.5, "set 3")]:
        ax.text(x, 0.55, text, ha="center", color=C.gray)
    ax.set(xlim=(-0.1, 3.9), ylim=(-5.5, 0.85))
    save(fig, __file__, "match")


def flipped_figure():
    sick, sensitivity, false_alarm = F(2, 100), F(95, 100), F(5, 100)
    positive = sick * sensitivity + (1 - sick) * false_alarm
    ill, well = "ill", "healthy"
    by_disease = [
        (ill, sick, [("+", sensitivity, []), ("−", 1 - sensitivity, [])]),
        (well, 1 - sick, [("+", false_alarm, []), ("−", 1 - false_alarm, [])]),
    ]
    ill_plus, ill_minus = sick * sensitivity / positive, sick * (1 - sensitivity) / (1 - positive)
    by_test = [
        ("+", positive, [(ill, ill_plus, []), (well, 1 - ill_plus, [])]),
        ("−", 1 - positive, [(ill, ill_minus, []), (well, 1 - ill_minus, [])]),
    ]
    shade = {ill: C.blue, well: C.aqua, "+": C.orange, "−": C.gray}
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.2))
    for ax, tree, title in [
        (axes[0], by_disease, "Asking for the disease first"),
        (axes[1], by_test, "Asking for the test first"),
    ]:
        draw(
            ax, tree, lambda n: shade[n[-1]], lambda q: f"{float(q):.3g}",
            lambda n, p: (f"{float(p):.3f}", C.blue if set(n) == {ill, "+"} else C.gray), gap=0.27,
        )  # fmt: skip
        ax.set(xlim=(-0.1, 2.7), ylim=(-3.5, 0.5))
        ax.set_title(title)
    fig.tight_layout(w_pad=2)
    save(fig, __file__, "flipped")
    return by_disease, by_test


def deuce_figure():
    fig, ax = plt.subplots(figsize=(8.8, 4.3))
    nodes = {
        "deuce": (0, 0, C.ink), "advantage A": (1.5, 1, C.blue), "advantage B": (1.5, -1, C.orange),
        "A wins": (3.2, 1, C.blue), "B wins": (3.2, -1, C.orange),
    }  # fmt: skip
    arrows = [
        ("deuce", "advantage A", "0.6", 0.18, (0.62, 0.72)), ("advantage A", "deuce", "0.4", 0.18, (0.92, 0.3)),
        ("deuce", "advantage B", "0.4", -0.18, (0.62, -0.72)), ("advantage B", "deuce", "0.6", -0.18, (0.92, -0.3)),
        ("advantage A", "A wins", "0.6", 0, (2.42, 1)), ("advantage B", "B wins", "0.4", 0, (2.42, -1)),
    ]  # fmt: skip
    for start, end, text, bend, spot in arrows:
        (x0, y0, _), (x1, y1, _) = nodes[start], nodes[end]
        ax.annotate(
            "", (x1, y1), (x0, y0),
            arrowprops={
                "arrowstyle": "-|>", "color": C.gray, "lw": 1.6, "shrinkA": 36, "shrinkB": 40 if end == "deuce" or "wins" in end else 56,
                "connectionstyle": f"arc3,rad={-bend}",
            },
        )  # fmt: skip
        ax.text(
            *spot, text, ha="center", va="center", fontsize=12, bbox={"fc": "white", "ec": "none", "pad": 2}
        )
    for name, (x, y, color) in nodes.items():
        ax.text(
            x, y, name, ha="center", va="center", color="white", weight="bold",
            bbox={"boxstyle": "round,pad=0.5", "fc": color, "ec": "none"},
        )  # fmt: skip
    ax.set(xlim=(-0.4, 3.6), ylim=(-1.4, 1.4))
    ax.set_axis_off()
    save(fig, __file__, "deuce")


def deuce(p=SET):
    """Probability that A wins from deuce: two points in a row before B gets two in a row ahead."""
    return p**2 / (p**2 + (1 - p) ** 2)


def main():
    use_style()
    two = marbles(6, 4, 2)
    print("marbles:", {"".join(n): f"{p * 90}/90" for n, p in paths(two)})
    print("different:", chance(two, lambda n: len(set(n)) == 2))
    print("second green:", chance(two, lambda n: n[1] == "G"))
    three = marbles(6, 4, 3)
    print(
        "three draws, two red:",
        chance(three, lambda n: n.count("R") == 2),
        "| three red:",
        chance(three, lambda n: "G" not in n),
    )
    for needed in (1, 2, 3, 4, 10):
        print(
            f"first to {needed}: A wins with {float(chance(match(needed), lambda n, k=needed: n.count('A') == k)):.4f}"
        )
    best3 = match(2)
    print("paths:", {"".join(n): float(p) for n, p in paths(best3)})
    print("three sets:", float(chance(best3, lambda n: len(n) == 3)))
    print("deuce:", deuce(), float(deuce()), "| points on average:", float(2 / (1 - 2 * SET * (1 - SET))))
    marbles_figure()
    match_figure()
    flipped_figure()
    deuce_figure()


if __name__ == "__main__":
    main()
