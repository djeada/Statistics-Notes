"""Numbers and figures for notes/probability/bayes_theorem.md.

python scripts/probability/bayes_theorem.py
"""

import sys
from fractions import Fraction as F
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up test for a made-up disease.
PREVALENCE = F(2, 100)
SENSITIVITY = F(95, 100)
FALSE_POSITIVE = F(5, 100)


def posterior(prior, if_true, if_false):
    """Bayes' theorem in the odds form."""
    odds = prior / (1 - prior) * if_true / if_false
    return odds / (1 + odds)


def table(people):
    """Expected numbers of people: (sick +, sick -, healthy +, healthy -)."""
    sick = people * PREVALENCE
    healthy = people - sick
    return (
        sick * SENSITIVITY,
        sick * (1 - SENSITIVITY),
        healthy * FALSE_POSITIVE,
        healthy * (1 - FALSE_POSITIVE),
    )


def two_positives(systematic, error=F(5, 100)):
    """P(++ | sick) and P(++ | healthy) if part of the 5% errors belongs to the person.

    A share c = systematic * error of the people always gets the wrong result. For the others
    each test errs independently with probability r, such that c + (1 - c) r = error.
    """
    c = systematic * error
    r = (error - c) / (1 - c)
    return (1 - c) * (1 - r) ** 2, c + (1 - c) * r**2


def after_two(systematic):
    return posterior(PREVALENCE, *two_positives(systematic))


def people_figure():
    true_pos, missed, false_pos, quiet = (int(x) for x in table(1000))
    kinds = [0] * true_pos + [1] * missed + [2] * false_pos + [3] * quiet
    x, y = np.divmod(np.arange(1000), 25)
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 5.2), width_ratios=[2.6, 1])
    styles = {
        0: {"color": C.blue},
        1: {"facecolor": "white", "edgecolor": C.blue, "linewidth": 1.4},
        2: {"color": C.orange},
        3: {"color": "#dcdcdc"},
    }
    for kind, style in styles.items():
        where = np.array(kinds) == kind
        ax.scatter(x[where], -y[where], s=34, **style)
    ax.set_title("1,000 people")
    ax.text(-0.5, 1.2, f"{true_pos} sick, positive", color=C.blue, weight="bold")
    ax.text(-0.5, -25.4, f"{missed} sick, negative (open circle)", color=C.blue, va="top")
    ax.text(12, 1.2, f"{false_pos} healthy, positive", color=C.orange, weight="bold")
    ax.text(28, 1.2, f"{quiet} healthy, negative", color=C.gray)
    positives = true_pos + false_pos
    px, py = np.divmod(np.arange(positives), 10)
    colors = [C.blue] * true_pos + [C.orange] * false_pos
    right.scatter(px * 1.6, -py * 1.6, s=70, color=colors)
    right.set_title(f"The {positives} positive ones")
    right.text(
        -0.6,
        1.2,
        f"{true_pos} of {positives} are sick: {true_pos / positives:.0%}",
        color=C.blue,
        weight="bold",
    )
    for a, xlim in ((ax, (-0.8, 39.8)), (right, (-0.8, 13))):
        a.set(xlim=xlim, ylim=(-26.8, 2.8))
        a.set_axis_off()
    save(fig, __file__, "people")


def prior_figure():
    prior = np.logspace(-4, np.log10(0.9), 400)
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    for ratio, color, text, spot in [
        (361, C.violet, "two positive tests\n(independent)", (0.00012, 0.5)),
        (19, C.blue, "one positive\ntest", (0.0055, 0.4)),
        (1 / 19, C.aqua, "one negative\ntest", (1.02, 0.28)),
    ]:
        ax.semilogx(prior, posterior(prior, ratio, 1), color=color)
        ax.text(*spot, text, color=color)
    ax.plot(prior, prior, color=C.gray, lw=1.2, ls="--")
    ax.text(1.02, 0.88, "no test", color=C.gray)
    for p in (0.02, 0.2):
        q = float(posterior(p, 19, 1))
        ax.plot(p, q, "o", color=C.blue)
        ax.text(p * 0.88, q + 0.02, f"{q:.0%}", color=C.blue, ha="right", weight="bold")
    ax.set_xticks(
        [0.0001, 0.001, 0.01, 0.02, 0.05, 0.2, 0.9], ["0.01%", "0.1%", "1%", "2%", "5%", "20%", "90%"]
    )
    ax.minorticks_off()
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set(xlabel="probability before the test", ylabel="probability after the test", ylim=(-0.02, 1.03))
    ax.set_title("The same result, a different meaning")
    save(fig, __file__, "prior")


def odds_figure():
    fig, ax = plt.subplots(figsize=(9.6, 3.9))
    start, step = np.log(1 / 49), np.log(19)
    names = ["negative", "before the test", "one positive", "two positives"]
    places = start + step * np.arange(-1, 3)
    for x, name in zip(places, names, strict=True):
        p = 1 / (1 + np.exp(-x))
        ax.plot(x, 0, "o", ms=11, color=C.gray if name.startswith("before") else C.blue)
        ax.text(x, 0.3, f"{p:.1%}", ha="center", weight="bold", fontsize=12.5)
        ax.text(x, -0.36, name, ha="center", va="top", color=C.gray)
    for a, b in [(1, 0), (1, 2), (2, 3)]:
        ax.annotate(
            "", (places[b], 0.75), (places[a], 0.75),
            arrowprops={"arrowstyle": "->", "color": C.orange, "lw": 2, "shrinkA": 4, "shrinkB": 4},
        )  # fmt: skip
        text = r"$\times\thinspace 19$" if b > a else r"$\div\thinspace 19$"
        ax.text((places[a] + places[b]) / 2, 0.88, text, ha="center", color=C.orange, fontsize=14)
    ticks = [0.001, 0.01, 0.1, 0.5, 0.9, 0.99]
    ax.set_xticks([np.log(t / (1 - t)) for t in ticks], ["1:999", "1:99", "1:9", "1:1", "9:1", "99:1"])
    ax.set(
        ylim=(-0.85, 1.3),
        xlim=(-7.6, 5),
        yticks=[],
        xlabel="odds, on a scale where equal factors are equal steps",
    )
    ax.spines["left"].set_visible(False)
    ax.set_title("Each result moves the odds by a fixed factor")
    save(fig, __file__, "odds")


def dependence_figure():
    share = np.linspace(0, 1, 101)
    after = [float(after_two(F(int(100 * s + 0.5), 100))) for s in share]
    one = float(posterior(PREVALENCE, SENSITIVITY, FALSE_POSITIVE))
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.axhline(one, color=C.gray, ls="--", lw=1.2)
    ax.text(0.01, one - 0.02, "after the first test: 28%", color=C.gray, va="top")
    ax.plot(share, after, color=C.blue)
    for s, dy in ((0, 0.0), (0.2, 0.03), (0.8, 0.045)):
        q = float(after_two(F(int(10 * s), 10)))
        ax.plot(s, q, "o", color=C.blue)
        ax.text(s + 0.025, q + dy, f"{q:.0%}", color=C.blue, weight="bold", va="center")
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1], ["0%", "20%", "40%", "60%", "80%", "100%"])
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1], ["0%", "25%", "50%", "75%", "100%"])
    ax.set(xlabel="share of the errors that would be repeated in every test", ylabel="probability of disease")
    ax.set(ylim=(0, 1), title="After two positive tests")
    save(fig, __file__, "dependence")


def main():
    use_style()
    print("per 10,000:", [int(x) for x in table(10_000)])
    after = posterior(PREVALENCE, SENSITIVITY, FALSE_POSITIVE)
    print("after +:", after, float(after))
    negative = posterior(PREVALENCE, 1 - SENSITIVITY, 1 - FALSE_POSITIVE)
    print("after -:", negative, float(negative))
    print("prior 20%:", float(posterior(F(1, 5), SENSITIVITY, FALSE_POSITIVE)))
    for d in (F(0), F(1, 5), F(4, 5), F(1)):
        sick, healthy = two_positives(d)
        again = (PREVALENCE * sick + (1 - PREVALENCE) * healthy) / F(68, 1000)
        print(
            f"systematic {float(d):.0%}: P(++|sick) {float(sick):.6f}, P(++|healthy) {float(healthy):.6f},",
            f"ratio {float(sick / healthy):.2f}, disease {float(after_two(d)):.4f}, positive again {float(again):.3f}",
        )
    people_figure()
    prior_figure()
    odds_figure()
    dependence_figure()


if __name__ == "__main__":
    main()
