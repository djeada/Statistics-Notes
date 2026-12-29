"""Numbers and figures for notes/time_series/series.md.

python scripts/time_series/series.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import BLUES, C, save, use_style

DOSE = 8.0  # mg every morning, a made-up drug
STAYS = 0.6  # share that is still in the body after 24 hours
SHOCK = 1.0  # standard deviation of the daily uptake in mg


def amounts(rest, days):
    """Amount right after the tablet of day 1, 2, ..., if a share rest(k) of a tablet is left after k days."""
    return DOSE * np.cumsum(rest(np.arange(days)))


def geometric(k):
    return STAYS**k


def harmonic(k):
    return 1 / (k + 1)


def squares(k):
    return 1 / (k + 1) ** 2


def first_day_within(tolerance):
    """The first day whose amount is closer than `tolerance` to the limit."""
    limit, amount, day = DOSE / (1 - STAYS), DOSE, 1
    while limit - amount >= tolerance:
        amount, day = STAYS * amount + DOSE, day + 1
    return day


def terms_until(share, ratio):
    """How many terms of a geometric series leave less than `share` of the sum?"""
    n, left = 0, 1.0
    while left >= share:
        n, left = n + 1, left * ratio
    return n


def patients(number, days, rng, start=0.0):
    """Daily amounts with a random uptake: 8 mg plus a normal deviation."""
    x = np.empty((number, days))
    before = np.full(number, start)
    for day in range(days):
        before = STAYS * before + DOSE + rng.normal(0, SHOCK, number)
        x[:, day] = before
    return x


def tablets_figure():
    days = 14
    fig, ax = plt.subplots(figsize=(8.4, 4.6))
    bottom = np.zeros(days)  # the oldest tablet is drawn first, at the bottom
    for tablet in range(days):
        day = np.arange(tablet, days)
        part = DOSE * geometric(day - tablet)
        shade = BLUES(0.25 + 0.75 * tablet / (days - 1))
        ax.bar(day + 1, part, 0.78, bottom=bottom[tablet:], color=shade, edgecolor="white", lw=0.8)
        bottom[tablet:] += part
    ax.axhline(DOSE / (1 - STAYS), color=C.orange, lw=1.6)
    ax.text(0.4, 20.5, "limit 20 mg", color=C.orange)
    for height, text in ((16, "today's"), (9.6, "yesterday's"), (3.6, "older ones")):
        ax.text(days + 0.55, height, text, color=C.gray, va="center")
    ax.text(1, 8.4, "8", ha="center")
    ax.text(2, 13.2, "12.8", ha="center")
    ax.text(3, 16.1, "15.7", ha="center")
    ax.set(
        xlabel="day",
        ylabel="amount in the body (mg)",
        ylim=(0, 23),
        xlim=(0.3, 16.6),
        xticks=range(1, days + 1),
    )
    ax.grid(axis="x", visible=False)
    ax.set_title("What is left of all tablets, right after today's")
    save(fig, __file__, "tablets")


def fates_figure():
    days = np.arange(1, 10_001)
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    for rest, color, text, height in [
        (harmonic, C.red, "1/(k+1) left after k days:\nno limit", 60),
        (geometric, C.blue, "60% per day: limit 20", 22.5),
        (squares, C.aqua, "1/(k+1)² left: limit 13.2", 9.5),
    ]:
        ax.semilogx(days, amounts(rest, len(days)), color=color)
        ax.text(1100 if rest is not harmonic else 28, height, text, color=color, va="center", ha="center")
    ax.set_xticks([1, 10, 100, 1000, 10_000], ["1", "10", "100", "1,000", "10,000"])
    ax.set(xlabel="day (each step is a factor of ten)", ylabel="amount in the body (mg)", ylim=(0, 82))
    ax.set_title("In all three cases the rest of an old tablet goes to zero")
    save(fig, __file__, "fates")


def random_figure():
    days = 40
    x = patients(6, days, np.random.default_rng(6))
    spread = SHOCK * np.sqrt((1 - STAYS ** (2 * np.arange(1, days + 1))) / (1 - STAYS**2))
    centre = amounts(geometric, days)
    t = np.arange(1, days + 1)
    fig, ax = plt.subplots(figsize=(8.4, 4.4))
    ax.fill_between(t, centre - 2 * spread, centre + 2 * spread, color="#fde3d6", lw=0)
    for path in x:
        ax.plot(t, path, color=C.blue, lw=1, alpha=0.75)
    ax.plot(t, centre, color=C.orange)
    ax.text(40.5, 20, "mean", color=C.orange, va="center")
    ax.text(40.5, 17.6, "±2 SD", color=C.orange, va="center")
    ax.set(xlabel="day", ylabel="amount in the body (mg)", xlim=(0, 44), ylim=(0, 25))
    ax.set_title("Six simulated patients whose uptake varies from day to day")
    save(fig, __file__, "random")


def main():
    use_style()
    k = np.arange(5)
    print("left of one tablet:", np.round(DOSE * geometric(k), 4))
    print("amounts:", np.round(amounts(geometric, 5), 4), "limit", DOSE / (1 - STAYS))
    print("within 1 mg from day", first_day_within(1), "| within 0.01 mg from day", first_day_within(0.01))
    print("terms until 1% is left: ratio 0.6:", terms_until(0.01, 0.6), "| 0.99:", terms_until(0.01, 0.99))
    for name, rest in (("harmonic", harmonic), ("squares", squares)):
        print(name, [round(amounts(rest, n)[-1], 2) for n in (100, 1000, 10_000)])
    print("limit of the squares:", round(DOSE * np.pi**2 / 6, 2))
    n = np.arange(1, 1_000_001)
    print("alternating:", round(np.sum((-1.0) ** (n + 1) / n), 4))
    j = np.arange(1, 1_000_001)
    print("in the other order:", round(np.sum(1 / (2 * j - 1) - 1 / (4 * j - 2) - 1 / (4 * j)), 4))
    print("variance of the amount:", SHOCK**2 / (1 - STAYS**2), "SD", SHOCK / np.sqrt(1 - STAYS**2))
    x = patients(20_000, 40, np.random.default_rng(1))[:, -1]
    print(f"20,000 simulated patients on day 40: mean {x.mean():.2f}, SD {x.std():.2f}")
    print(
        "days for 99% of the variance:",
        terms_until(0.01, 0.6**2),
        "| ratio 0.99:",
        terms_until(0.01, 0.99**2),
    )
    half = DOSE / 2 / (1 - np.sqrt(STAYS))
    print(f"4 mg every 12 h: between {half - DOSE / 2:.1f} and {half:.1f} mg")
    tablets_figure()
    fates_figure()
    random_figure()


if __name__ == "__main__":
    main()
