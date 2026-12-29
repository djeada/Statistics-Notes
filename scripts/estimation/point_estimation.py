"""Numbers and figures for notes/estimation/point_estimation.md.

python scripts/estimation/point_estimation.py
"""

import sys
from itertools import product
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import optimize, special, stats

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Days between the failures of a made-up pump.
DAYS = (3, 11, 1, 6, 4)
# The five travel times from the note on sampling distributions.
OFFICE = (10, 15, 20, 25, 80)


def rate_errors(c, n):
    """Bias, variance and MSE of the estimator c / sum(X) in units of lambda or lambda^2 (n > 2)."""
    first = c / (n - 1)
    second = c**2 / ((n - 1) * (n - 2))
    return first - 1, second - first**2, second - 2 * first + 1


def log_likelihood(rate, n, mean):
    """Log-likelihood of n exponential waiting times with the given mean."""
    return n * (np.log(rate) - rate * mean)


def gamma_by_moments(x):
    """Shape and rate from the mean and the variance (divided by n)."""
    return np.mean(x) ** 2 / np.var(x), np.mean(x) / np.var(x)


def gamma_by_likelihood(x):
    gap = np.log(np.mean(x)) - np.mean(np.log(x))
    shape = optimize.brentq(lambda a: np.log(a) - special.digamma(a) - gap, 1e-2, 1e3)
    return shape, shape / np.mean(x)


def mse_of_shares(p, n):
    """MSE of S/n and of (S + 2)/(n + 4) as estimators of p."""
    return p * (1 - p) / n, (n * p * (1 - p) + (2 - 4 * p) ** 2) / (n + 4) ** 2


def figure_rates():
    rate, n = 0.2, len(DAYS)
    x = np.linspace(0.02, 0.8, 800)
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for c, color, name, place in (
        (3, C.aqua, "3/total", (0.008, 6.6)),
        (4, C.blue, "4/total", (0.225, 4.6)),
        (5, C.orange, "5/total", (0.32, 2.9)),
    ):
        # The total is gamma distributed, so c / total has an inverse gamma density.
        ax.plot(x, stats.invgamma(n, scale=c * rate).pdf(x), color=color)
        ax.text(*place, name, color=color)
        mean = c * rate / (n - 1)
        ax.plot([mean, mean], [-0.42, -0.08], color=color, lw=3)
    ax.axvline(rate, color=C.gray, lw=1.2, ls="--", zorder=0)
    ax.text(0.207, 7.8, "true rate 0.2", color=C.gray)
    ax.axhline(0, color="#b5b5b5", lw=0.8)
    ax.text(0.27, -0.25, "average of each estimator", color=C.gray, va="center", fontsize=10)
    ax.set(xlabel="estimated failures per day", ylabel="density", xlim=(0, 0.8), ylim=(-0.5, 8.6))
    save(fig, __file__, "rates")


def figure_squares():
    x = np.array(DAYS, dtype=float)
    center = np.linspace(0.5, 10, 300)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(center, ((x[:, None] - center) ** 2).sum(axis=0), color=C.blue)
    for c, color, text, place in (
        (5.0, C.orange, "sample mean 5:\nsum 58", (5.0, 90)),
        (7.0, C.ink, "true mean, say 7:\nsum 78", (7.6, 66)),
    ):
        ax.plot(c, np.sum((x - c) ** 2), "o", color=color, ms=9, zorder=4)
        ax.text(*place, text, color=color, ha="center" if c == 5 else "left", va="center")
    ax.set(xlabel="center from which the deviations are measured", ylabel="sum of squared deviations")
    ax.set(xlim=(0.5, 10), ylim=(40, 190))
    save(fig, __file__, "squares")


def figure_shares():
    n, p = 10, np.linspace(0, 1, 400)
    raw, pulled = mse_of_shares(p, n)
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(p, raw, color=C.blue)
    ax.plot(p, pulled, color=C.orange)
    ax.text(0.5, 0.0262, "$S/n$", color=C.blue, ha="center", fontsize=13)
    ax.text(0.5, 0.0095, "$(S+2)/(n+4)$", color=C.orange, ha="center", fontsize=13)
    ax.set(xlabel="true proportion $p$", ylabel="mean squared error, $n=10$", xlim=(0, 1), ylim=(0, 0.029))
    save(fig, __file__, "shares")


def figure_likelihood():
    rate = np.linspace(0.05, 0.5, 600)
    fig, ax = plt.subplots(figsize=(8, 4.4))
    for n, color, label, place in (
        (5, C.blue, "5 intervals", (0.345, -0.6)),
        (50, C.orange, "50 intervals", (0.3, -3.6)),
    ):
        height = log_likelihood(rate, n, 5) - log_likelihood(0.2, n, 5)
        ax.plot(rate, height, color=color)
        ax.plot(rate, -n / 0.2**2 * (rate - 0.2) ** 2 / 2, color=color, lw=1.3, ls="--")
        ax.text(*place, label, color=color)
    ax.axvline(0.2, color=C.gray, lw=1, ls=":", zorder=0)
    ax.text(0.204, -4.8, "maximum", color=C.gray)
    ax.set(
        xlabel="failure rate per day",
        ylabel="log-likelihood below its maximum",
        xlim=(0.05, 0.5),
        ylim=(-5, 0.3),
    )
    save(fig, __file__, "likelihood")


def main():
    use_style()
    x = np.array(DAYS, dtype=float)
    n = len(x)
    print(f"mean {x.mean()}, median {np.median(x)}, rates {1 / x.mean():.3f}, {np.log(2) / np.median(x):.3f}")
    for c in (5, 4, 3):
        print(f"{c}/total:", "bias {:+.3f}, variance {:.3f}, MSE {:.3f}".format(*rate_errors(c, n)))
    print(f"sum of squares {np.sum((x - 5) ** 2)}, around 7: {np.sum((x - 7) ** 2)}")
    samples = np.array(list(product(OFFICE, repeat=3)), dtype=float)
    print(f"{len(samples)} samples of three: s^2 {samples.var(axis=1, ddof=1).mean():.1f}", end=", ")
    print(
        f"divided by n {samples.var(axis=1).mean():.1f}, s {samples.std(axis=1, ddof=1).mean():.1f}", end=", "
    )
    print(f"population {np.var(OFFICE):.1f}, {np.std(OFFICE):.1f}")
    print(
        "gamma: moments", np.round(gamma_by_moments(x), 3), "likelihood", np.round(gamma_by_likelihood(x), 3)
    )
    for other in (0.1, 0.4):
        ratio = np.exp(log_likelihood(0.2, n, 5) - log_likelihood(other, n, 5))
        print(f"likelihood of 0.2 against {other}: {ratio:.2f}")
    for size in (5, 50):
        print(
            f"n = {size}: SE {0.2 / np.sqrt(size):.4f}, exact SD {0.2 * np.sqrt(rate_errors(size, size)[1]):.4f}"
        )
    print("intervals:", np.round(0.2 + np.array([-1, 1]) * 1.96 * 0.2 / np.sqrt(5), 3), end=" ")
    print("exact", np.round(stats.chi2(10).ppf([0.025, 0.975]) / 50, 3))
    p = np.linspace(0, 1, 100_001)
    raw, pulled = mse_of_shares(p, 10)
    print("(S+2)/(n+4) is better between", p[pulled < raw][[0, -1]].round(3))
    figure_rates()
    figure_squares()
    figure_shares()
    figure_likelihood()


if __name__ == "__main__":
    main()
