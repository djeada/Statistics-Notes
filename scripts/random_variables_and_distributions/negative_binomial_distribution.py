"""Numbers and figures for notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md.

python scripts/random_variables_and_distributions/negative_binomial_distribution.py

The visits to a doctor come from the RAND Health Insurance Experiment, as shipped with statsmodels.
"""

import sys
from math import comb, exp, log
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import gamma, nbinom, poisson
from statsmodels.datasets import randhie

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# A made-up survey: three interviews are needed, and one person in five agrees.
NEEDED, AGREE = 3, 0.2


def pmf(y, r, p):
    """Probability of y failures before the r-th success, for a whole number r."""
    return comb(y + r - 1, y) * p**r * (1 - p) ** y


def by_mean(mean, r):
    """The distribution with a given mean. r need not be a whole number."""
    return nbinom(r, r / (r + mean))


def visits():
    """Number of visits to a doctor in 20,190 records."""
    return randhie.load_pandas().data["mdvis"].to_numpy()


def fit(counts):
    """Maximum likelihood: the mean is the sample mean, r is found numerically."""
    values, times = np.unique(counts, return_counts=True)
    mean = counts.mean()
    found = minimize_scalar(
        lambda u: -np.sum(times * by_mean(mean, exp(u)).logpmf(values)),
        bounds=(log(0.05), log(20)),
        method="bounded",
        options={"xatol": 1e-8},
    )
    return mean, exp(found.x)


def refusals_figure():
    y = np.arange(41)
    p = np.array([pmf(int(i), NEEDED, AGREE) for i in y])
    fig, ax = plt.subplots(figsize=(9, 4.4))
    ax.bar(y, p, color=[C.red if i > 27 else C.blue for i in y], width=0.85)
    ax.annotate(
        "mean: 12 refusals", (12, p[12]), (14.5, 0.0625), va="center",
        arrowprops={"arrowstyle": "-", "color": C.gray, "shrinkB": 1},
    )  # fmt: skip
    ax.text(33.5, 0.013, "more than 27:\n0.044", color=C.red, ha="center", va="bottom")
    ax.set(xlabel="refusals before the third interview", ylabel="probability", ylim=(0, 0.068))
    save(fig, __file__, "refusals")


def shapes_figure():
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.3))
    y = np.arange(41)
    for r, color, spot in [(1, C.aqua, (1.3, 0.175)), (3, C.blue, (9, 0.066)), (6, C.orange, (23, 0.043))]:
        ax.plot(y, nbinom(r, 0.2).pmf(y), "o-", ms=3.5, lw=1.4, color=color)
        ax.text(*spot, f"$r={r}$", color=color, fontsize=12.5)
    ax.set(
        title="Waiting for more successes, $p=0.2$", xlabel="failures", ylabel="probability", ylim=(0, 0.21)
    )
    y = np.arange(21)
    for r, color, spot in [
        (1, C.aqua, (0.4, 0.19)),
        (4, C.blue, (10.4, 0.052)),
        (None, C.gray, (6.6, 0.162)),
    ]:
        model = by_mean(6, r) if r else poisson(6)
        right.plot(y, model.pmf(y), "o-", ms=3.5, lw=1.4, color=color)
        text = f"$r={r}$, variance {model.var():.0f}" if r else "Poisson, variance 6"
        right.text(*spot, text, color=color, fontsize=11.5)
    right.set(
        title="The same mean 6", xlabel="count", ylabel="probability", ylim=(0, 0.21), xticks=range(0, 21, 5)
    )
    save(fig, __file__, "shapes")


def mixture_figure():
    y = np.arange(21)
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.6), sharex=True)
    for ax, rate in zip(axes, (1, 4, 10), strict=False):
        ax.bar(y, poisson(rate).pmf(y), color=C.aqua, width=0.85)
        ax.set_title(f"A person with rate {rate}")
    axes[3].bar(y, by_mean(4, 1).pmf(y), color=C.blue, width=0.85)
    axes[3].set_title("Everybody together")
    for ax in axes:
        ax.set(xlabel="visits", ylim=(0, 0.4), xticks=range(0, 21, 5))
    for ax in axes[1:]:
        ax.set_yticklabels([])
    axes[0].set_ylabel("probability")
    fig.tight_layout()
    save(fig, __file__, "mixture")


def visits_figure():
    counts = visits()
    n = len(counts)
    mean, r = fit(counts)
    k = np.arange(13)
    fig, (ax, right) = plt.subplots(1, 2, figsize=(11.5, 4.4))
    ax.bar(k, [np.mean(counts == i) for i in k], color=C.blue, alpha=0.55, width=0.85)
    ax.plot(k, by_mean(mean, r).pmf(k), "o-", color=C.orange, ms=5)
    ax.plot(k, poisson(mean).pmf(k), "o-", color=C.gray, ms=5)
    ax.text(0.65, 0.29, "observed", color=C.blue)
    ax.text(4.2, 0.17, "Poisson", color=C.gray)
    ax.text(7.2, 0.045, "negative binomial", color=C.orange)
    ax.set(xlabel="visits", ylabel="share of the records", title="Up to 12 visits", ylim=(0, 0.35))
    k = np.arange(61)
    right.semilogy(k, [np.sum(counts > i) for i in k], color=C.blue, drawstyle="steps-post")
    right.semilogy(k, n * by_mean(mean, r).sf(k), color=C.orange)
    right.semilogy(k[:16], n * poisson(mean).sf(k[:16]), color=C.gray)
    right.text(36, 95, "observed", color=C.blue)
    right.text(20.5, 14, "negative\nbinomial", color=C.orange, ha="right", va="center")
    right.text(9.2, 1.7, "Poisson", color=C.gray, ha="right")
    right.set_yticks([1, 10, 100, 1000, 10000], ["1", "10", "100", "1,000", "10,000"])
    right.minorticks_off()
    right.set(
        xlabel="$k$", ylabel="records with more than $k$ visits", title="The far tail", ylim=(0.8, 30000)
    )
    fig.tight_layout(w_pad=3)
    save(fig, __file__, "visits")


def main():
    use_style()
    survey = nbinom(NEEDED, AGREE)
    print(
        f"survey: P(Y = 12) {pmf(12, NEEDED, AGREE):.4f}, mean {survey.mean():.0f}, variance {survey.var():.0f},"
    )
    print(
        f"  sd {survey.std():.2f}, median {survey.median():.0f}, 95% within {survey.ppf(0.95):.0f},", end=" "
    )
    print(f"P(Y <= 12) {survey.cdf(12):.3f}, P(Y <= 26) {survey.cdf(26):.3f}, P(Y > 27) {survey.sf(27):.3f}")
    print("inspector:", pmf(15, 5, 0.1), nbinom(5, 0.1).mean() + 5, nbinom(5, 0.1).std())
    counts = visits()
    n = len(counts)
    mean, r = fit(counts)
    model = by_mean(mean, r)
    print(f"visits: n {n}, mean {mean:.3f}, variance {counts.var(ddof=1):.2f}, max {counts.max()}")
    print(f"fit: r {r:.4f}, p {r / (r + mean):.4f}, variance {model.var():.1f}; ", end="")
    print(f"moments: r {mean**2 / (counts.var(ddof=1) - mean):.3f}")
    print("k, observed, Poisson, negative binomial")
    for k in (0, 1, 2, 5, 10):
        print(f"  = {k}: {np.mean(counts == k):.3f} {poisson(mean).pmf(k):.3f} {model.pmf(k):.3f}")
    for k in (10, 20, 30, 50):
        print(f"  > {k}: {np.sum(counts > k)} {n * poisson(mean).sf(k):.2g} {n * model.sf(k):.1f}")
    rates = gamma(r, scale=mean / r)
    print(f"personal rates: below 0.5 {rates.cdf(0.5):.2f}, above 10 {rates.sf(10):.3f}")
    ordered = np.sort(counts)[::-1]
    print(f"share of the visits in the top tenth: {ordered[: n // 10].sum() / counts.sum():.2f}")
    rate = r / mean
    print("expected next year after 0 and 10 visits:", r / (1 + rate), (r + 10) / (1 + rate))
    refusals_figure()
    shapes_figure()
    mixture_figure()
    visits_figure()


if __name__ == "__main__":
    main()
