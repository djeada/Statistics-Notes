"""Numbers and figures for notes/time_series/backward_shift_operator.md.

python scripts/time_series/backward_shift_operator.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from numpy.polynomial import polynomial as poly
from statsmodels.datasets import co2

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

SMALL = np.array([8, 10, 13, 12, 15])  # made-up series
FIRST = [1, -1]  # coefficients of 1, B, B^2, ...


def seasonal(s):
    """Coefficients of 1 - B^s."""
    return [1] + [0] * (s - 1) + [-1]


def times(*operators):
    """Product of polynomials in B."""
    result = np.array([1.0])
    for operator in operators:
        result = poly.polymul(result, operator)
    return result


def apply(operator, x):
    """The values of operator(B) x_t for all t with enough history."""
    x, k = np.asarray(x, float), len(operator)
    return np.array([np.dot(operator, x[t - k + 1 : t + 1][::-1]) for t in range(k - 1, len(x))])


def inverse(operator, terms):
    """First coefficients of 1 / operator(B), by comparing coefficients in operator * inverse = 1."""
    result = np.zeros(terms)
    result[0] = 1 / operator[0]
    for k in range(1, terms):
        known = sum(operator[j] * result[k - j] for j in range(1, min(k, len(operator) - 1) + 1))
        result[k] = -known / operator[0]
    return result


def carbon_dioxide():
    """Monthly means in ppm, March 1958 to December 2001; five missing months are interpolated."""
    return co2.load_pandas().data["co2"].resample("MS").mean().interpolate()


def draw_co2():
    y = carbon_dioxide()
    panels = (
        ("$x_t$: trend and season", [1], C.blue),
        ("$(1-B)x_t$: the season remains", FIRST, C.violet),
        ("$(1-B^{12})x_t$: the yearly rise remains", seasonal(12), C.aqua),
        ("$(1-B)(1-B^{12})x_t$: neither", times(FIRST, seasonal(12)), C.orange),
    )
    fig, axes = plt.subplots(2, 2, figsize=(10.4, 5.8))
    for ax, (title, operator, color) in zip(axes.flat, panels, strict=True):
        z = apply(operator, y)
        ax.plot(y.index[len(y) - len(z) :], z, color=color, lw=1.1)
        if len(operator) > 1:
            ax.axhline(0, color="#9a9a9a", lw=1)
            ax.set_ylim(-3.2, 4.2)
        ax.set(title=title, ylabel="ppm", xlim=(y.index[0], y.index[-1]))
        ax.set_xticks([pd.Timestamp(f"{year}-01-01") for year in range(1960, 2001, 10)])
        ax.set_xticklabels(range(1960, 2001, 10))
    fig.tight_layout()
    save(fig, __file__, "co2")


def draw_weights():
    panels = (
        ("$1-B$", FIRST),
        ("$(1-B)^2=1-2B+B^2$", times(FIRST, FIRST)),
        ("$1-B^{12}$", seasonal(12)),
        ("$(1-B)(1-B^{12})$", times(FIRST, seasonal(12))),
    )
    fig, axes = plt.subplots(2, 2, figsize=(10, 4.8), sharex=True, sharey=True)
    for ax, (title, operator) in zip(axes.flat, panels, strict=True):
        ax.axhline(0, color="#9a9a9a", lw=1)
        for k, weight in enumerate(operator):
            if weight:
                color = C.blue if weight > 0 else C.orange
                ax.vlines(k, 0, weight, color=color, lw=5)
                ax.text(
                    k,
                    weight + (0.2 if weight > 0 else -0.25),
                    f"{weight:+.0f}",
                    ha="center",
                    va="bottom" if weight > 0 else "top",
                    color=color,
                )
        ax.set(title=title, xlim=(13.8, -0.8), ylim=(-3, 2), xticks=range(14), yticks=[])
        ax.grid(False)
        ax.spines["left"].set_visible(False)
    for ax in axes[1]:
        ax.set_xlabel("months back")
    fig.tight_layout()
    save(fig, __file__, "weights")


def main():
    use_style()
    print("(1-B) y:", apply(FIRST, SMALL))
    print("(1-B)^2 y:", apply(times(FIRST, FIRST), SMALL), "(1-B^2) y:", apply(seasonal(2), SMALL))
    print("(1-B)(1-B^12):", times(FIRST, seasonal(12)))
    y = carbon_dioxide()
    print(y["2000-11":"2000-12"].round(4).tolist(), y["2001-11":"2001-12"].round(4).tolist())
    for name, operator in (
        ("levels", [1]),
        ("1-B", FIRST),
        ("1-B^12", seasonal(12)),
        ("(1-B)(1-B^12)", times(FIRST, seasonal(12))),
        ("(1-B^12)^2", times(seasonal(12), seasonal(12))),
    ):
        z = apply(operator, y)
        print(f"{name}: {len(z)} values, mean {z.mean():.3f}, sd {z.std(ddof=1):.3f}, last {z[-1]:.2f}")
    print(
        "yearly rise 1960-69 and 1992-2001:",
        y.diff(12)["1960":"1969"].mean().round(2),
        y.diff(12)["1992":].mean().round(2),
    )
    ar = [1, -0.5, -0.24]
    print("roots of 1-0.5z-0.24z^2:", poly.polyroots(ar), "factors:", times([1, -0.8], [1, 0.3]))
    print("1/(1-0.8B):", inverse([1, -0.8], 6).round(4))
    print("1/(1-0.5B-0.24B^2):", inverse(ar, 6).round(4))
    draw_co2()
    draw_weights()


if __name__ == "__main__":
    main()
