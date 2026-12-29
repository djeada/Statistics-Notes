"""Numbers and figures for notes/time_series/stochastic_processes_and_white_noise.md.

python scripts/time_series/stochastic_processes_and_white_noise.py
"""

import sys
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import nile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

START = 0.3  # first value of the sequence made by the rule y -> 2y^2 - 1


def histories(days=3):
    """All equally likely sequences of daily errors of +1 or -1 euro, one per row."""
    return np.array(list(product([1, -1], repeat=days)))


def balances(errors):
    return np.cumsum(errors, axis=1)


def independent_noise(n, rng):
    return rng.normal(size=n)


def product_noise(n, rng):
    """z_t z_{t-1}: the sign is unpredictable, the size is not."""
    z = rng.normal(size=n + 1)
    return z[1:] * z[:-1]


def rule_noise(n, start=START):
    """y_t = 2 y_{t-1}^2 - 1: no chance at all, and still uncorrelated."""
    y = np.empty(n)
    y[0] = start
    for t in range(1, n):
        y[t] = 2 * y[t - 1] ** 2 - 1
    return y


def autocorrelations(x, lags):
    d = x - x.mean()
    return np.array([(d[h:] * d[: len(d) - h]).sum() for h in range(1, lags + 1)]) / (d * d).sum()


def outside_band(maker, n=500, repetitions=4000, seed=3):
    """How often does the first autocorrelation leave the usual band of 1.96/sqrt(n)?"""
    rng = np.random.default_rng(seed)
    r = np.array([autocorrelations(maker(n, rng), 1)[0] for _ in range(repetitions)])
    return np.mean(np.abs(r) > 1.96 / np.sqrt(n))


def histories_figure():
    fig, (left, right) = plt.subplots(1, 2, figsize=(11, 4.6), width_ratios=[1, 1.45])
    paths = np.column_stack([np.zeros(8), balances(histories())])
    for i, path in enumerate(paths):
        left.plot(range(4), path + (3.5 - i) * 0.035, color="#b5b5b5", lw=1.4)
    left.plot(range(4), paths[1], color=C.blue, marker="o")
    left.text(3.08, 1.0, "what we saw", color=C.blue, va="center")
    left.set(xticks=range(4), yticks=[-3, -2, -1, 0, 1, 2, 3], xlim=(-0.1, 4.05), xlabel="day")
    left.set_ylabel("balance (euro)")
    left.set_title("All 8 histories of three days")
    rng = np.random.default_rng(12)
    t = np.arange(101)
    many = np.column_stack([np.zeros(40), np.cumsum(rng.choice([1, -1], size=(40, 100)), axis=1)])
    right.plot(t, many.T, color="#c4c4c4", lw=0.9)
    right.plot(t, many[3], color=C.blue)
    right.plot(t, 2 * np.sqrt(t), color=C.orange)
    right.plot(t, -2 * np.sqrt(t), color=C.orange)
    right.text(62, 21.5, "two standard deviations", color=C.orange, ha="center", va="center")
    right.set(xlabel="day", ylim=(-28, 28))
    right.set_title("40 of the possible histories of 100 days")
    fig.tight_layout()
    save(fig, __file__, "histories")


def noises():
    rng = np.random.default_rng(5)
    return [
        ("independent", independent_noise(2000, rng), C.blue),
        ("product: size predictable", product_noise(2000, rng), C.violet),
        ("rule: everything predictable", rule_noise(2000), C.red),
    ]


def noises_figure():
    fig, axes = plt.subplots(2, 3, figsize=(11.5, 6.4), height_ratios=[1, 1.75])
    for (name, x, color), top, bottom in zip(noises(), axes[0], axes[1], strict=True):
        top.plot(x[:100], color=color, lw=1)
        top.set_title(name)
        top.set_xlabel("t")
        bottom.plot(x[:-1][:900], x[1:][:900], ".", color=color, ms=3)
        bottom.set_xlabel("value at time t − 1")
        reach = 1.1 if name.startswith("rule") else 3.6
        bottom.set(xlim=(-reach, reach), ylim=(-reach, reach), aspect="equal")
    axes[1, 0].set_ylabel("value at time t")
    fig.tight_layout()
    save(fig, __file__, "noises")


def squares_figure():
    names = ["independent", "product", "rule"]
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.9), sharey=True)
    for i, (name, (_, x, color)) in enumerate(zip(names, noises(), strict=True)):
        for ax, series in ((axes[0], x), (axes[1], x**2)):
            ax.bar(np.arange(1, 7) + (i - 1) * 0.26, autocorrelations(series, 6), 0.22, color=color)
        axes[1].text(6.4, 0.26 - 0.035 * i, name, color=color, ha="right", va="center")
    for ax, title in zip(axes, ("the values", "their squares"), strict=True):
        ax.axhspan(-1.96 / np.sqrt(2000), 1.96 / np.sqrt(2000), color="#e8e8e8", lw=0, zorder=0)
        ax.axhline(0, color=C.gray, lw=0.8)
        ax.set(title=f"Autocorrelation of {title}", xlabel="lag", xticks=range(1, 7), ylim=(-0.15, 0.32))
    fig.tight_layout()
    save(fig, __file__, "squares")


def main():
    use_style()
    errors, balance = histories(), balances(histories())
    for e, b in zip(errors, balance, strict=True):
        print(e, b)
    print("ensemble mean", balance.mean(axis=0), "variance", balance.var(axis=0))
    print("covariance of day 2 and 3:", np.mean(balance[:, 1] * balance[:, 2]))
    seen = balance[1]
    print("seen:", seen, "time average", round(seen.mean(), 2))
    after = balance[(balance[:, 0] == 1) & (balance[:, 1] == 2), 2]
    print("day 3 after balances 1, 2:", after, "mean", after.mean())
    print("rule:", np.round(rule_noise(6), 3))
    print("E of squared neighbours of the product: 3, covariance 2, correlation", 2 / 8)
    for name, x, _ in noises():
        print(
            f"{name}: values {autocorrelations(x, 3).round(2)}, squares {autocorrelations(x**2, 3).round(2)}"
        )
    print("first autocorrelation outside the band:")
    print("  independent", outside_band(independent_noise), "product", outside_band(product_noise))
    data = nile.load_pandas().data
    late = data["volume"].to_numpy()[data["year"] >= 1899]
    print("Nile from 1899:", len(late), "years,", autocorrelations(late, 10).round(2))
    print("band", round(1.96 / np.sqrt(len(late)), 2))
    histories_figure()
    noises_figure()
    squares_figure()


if __name__ == "__main__":
    main()
