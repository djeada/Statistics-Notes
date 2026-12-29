"""Numbers and figures for notes/time_series/autocovariance_function.md.

python scripts/time_series/autocovariance_function.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats
from scipy.linalg import toeplitz
from statsmodels.datasets import nile

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import BLUES, C, save, use_style

# Noon temperatures in degrees Celsius. The model is invented: standard deviation 2, and a deviation
# from the mean keeps on average 70% of its size from one day to the next.
PHI, GAMMA0 = 0.7, 4.0
DAYS = np.array([3, 5, 4, 6, 8, 7, 5, 2])  # eight made-up noon temperatures


def gamma(h, phi=PHI, gamma0=GAMMA0):
    """Autocovariance of the model at lag h."""
    return gamma0 * phi ** np.abs(h)


def covariance_matrix(n, phi=PHI, gamma0=GAMMA0):
    return toeplitz(gamma(np.arange(n), phi, gamma0))


def products(x, h):
    """Sum of the products of deviations h steps apart."""
    z = np.asarray(x) - np.mean(x)
    return float(z[: len(z) - h] @ z[h:])


def autocovariance(x, lags, pairs=False):
    """Estimates for lags 0..lags, divided by n, or by the number of pairs."""
    n = len(x)
    return np.array([products(x, h) / (n - h if pairs else n) for h in range(lags + 1)])


def variance_of_mean(n, phi=PHI, gamma0=GAMMA0):
    """Exact variance of the mean of n consecutive values."""
    h = np.arange(1, n)
    return (gamma0 + 2 * np.sum((1 - h / n) * gamma(h, phi, gamma0))) / n


def moments_of_estimate(n, h, pairs):
    """Exact expectation and root mean squared error of the estimate at lag h for Gaussian data."""
    center = np.eye(n) - 1 / n
    middle = center @ covariance_matrix(n) @ center
    shift = np.diag(np.ones(n - h), h)
    shift = (shift + shift.T) / 2 / (n - h if pairs else n)
    expectation = np.trace(shift @ middle)
    variance = 2 * np.trace(shift @ middle @ shift @ middle)
    return expectation, np.sqrt(variance + (expectation - gamma(h)) ** 2)


def months(n=30, repeats=20_000, phi=PHI, seed=0):
    """Simulated months of deviations from the true mean, one per row."""
    w = np.random.default_rng(seed).normal(size=(repeats, n))
    x = np.empty_like(w)
    x[:, 0] = np.sqrt(GAMMA0) * w[:, 0]
    for t in range(1, n):
        x[:, t] = phi * x[:, t - 1] + np.sqrt(GAMMA0 * (1 - phi**2)) * w[:, t]
    return x


def long_run(x, m):
    """Estimate of n Var(mean) from the lags up to m, with weights that fall linearly."""
    g = autocovariance(x, m)
    return g[0] + 2 * np.sum((1 - np.arange(1, m + 1) / (m + 1)) * g[1:])


def draw_matrix():
    n = 7
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 4.6))
    walk = np.minimum.outer(np.arange(1, n + 1), np.arange(1, n + 1)).astype(float)
    for ax, matrix, title, form in (
        (axes[0], covariance_matrix(n), "Stationary temperatures", "{:.1f}"),
        (axes[1], walk, "Random walk", "{:.0f}"),
    ):
        ax.imshow(matrix, cmap=BLUES, vmin=0, vmax=matrix.max() * 1.15)
        for i in range(n):
            for j in range(n):
                dark = matrix[i, j] > 0.62 * matrix.max()
                ax.text(
                    j,
                    i,
                    form.format(matrix[i, j]),
                    ha="center",
                    va="center",
                    fontsize=9.5,
                    color="white" if dark else C.ink,
                )
        ax.set(
            title=title,
            xticks=range(n),
            yticks=range(n),
            xticklabels=range(1, n + 1),
            yticklabels=range(1, n + 1),
            xlabel="day $t$",
            ylabel="day $s$",
        )
        ax.grid(False)
        ax.tick_params(length=0)
        for side in ax.spines.values():
            side.set_visible(False)
    fig.tight_layout()
    save(fig, __file__, "matrix")


def draw_divisor(n=50):
    lags = np.arange(41)
    exact = {pairs: np.array([moments_of_estimate(n, h, pairs) for h in lags]) for pairs in (False, True)}
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.1))
    ax = axes[0]
    ax.plot(lags, gamma(lags), color=C.gray, ls="--")
    ax.plot(lags, exact[True][:, 0], color=C.blue)
    ax.plot(lags, exact[False][:, 0], color=C.orange)
    ax.axhline(0, color="#b5b5b5", lw=1)
    ax.text(3.3, 2.0, "truth", color=C.gray)
    ax.text(27, -0.75, "divided by $n-h$", color=C.blue, ha="center")
    ax.text(30, 0.22, "divided by $n$", color="#b34a12", ha="center")
    ax.set(title="Average of the estimates", xlabel="lag $h$", ylabel="autocovariance", ylim=(-1.1, 4.2))
    ax = axes[1]
    ax.plot(lags, exact[True][:, 1], color=C.blue)
    ax.plot(lags, exact[False][:, 1], color=C.orange)
    ax.text(24, 1.62, "divided by $n-h$", color=C.blue, ha="center")
    ax.text(26, 0.45, "divided by $n$", color="#b34a12", ha="center")
    ax.set(title="Typical error", xlabel="lag $h$", ylabel="root mean squared error", ylim=(0, 2.1))
    fig.tight_layout()
    save(fig, __file__, "divisor")


def draw_mean():
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.1))
    ax = axes[0]
    means = months().mean(axis=1)
    x = np.linspace(-3, 3, 400)
    ax.hist(means, np.arange(-3, 3.01, 0.15), density=True, color=C.light)
    ax.plot(x, stats.norm.pdf(x, 0, 2 / np.sqrt(30)), color=C.red)
    ax.plot(x, stats.norm.pdf(x, 0, np.sqrt(variance_of_mean(30))), color=C.blue)
    ax.text(0.5, 0.9, r"$\sigma/\sqrt{n}=0.37$", color=C.red)
    ax.text(1.1, 0.3, "with the\nautocovariances: 0.83", color=C.blue)
    ax.set(
        title="Means of 20,000 simulated months",
        xlabel="mean minus true mean (°C)",
        yticks=[],
        xlim=(-3, 3),
        ylim=(0, 1.2),
    )
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax = axes[1]
    n = np.unique(np.geomspace(2, 1000, 60).astype(int))
    for phi, color, at in (
        (0.7, C.blue, (150, 0.52)),
        (0.0, C.red, (110, 0.225)),
        (-0.5, C.aqua, (14, 0.21)),
    ):
        ax.loglog(n, [np.sqrt(variance_of_mean(k, phi)) for k in n], color=color)
        name = {0.7: r"$\phi=0.7$", 0.0: r"$\phi=0$", -0.5: r"$\phi=-0.5$"}[phi]
        ax.text(*at, name, color=color, ha="left" if phi >= 0 else "right")
    ax.set(title="Standard error of the mean", xlabel="number of days $n$", ylabel="°C")
    ax.set_xticks([2, 10, 100, 1000], ["2", "10", "100", "1000"])
    ax.set_yticks([0.05, 0.1, 0.2, 0.5, 1, 2], ["0.05", "0.1", "0.2", "0.5", "1", "2"])
    ax.minorticks_off()
    fig.tight_layout()
    save(fig, __file__, "mean")


def main():
    use_style()
    print("gamma(0..3):", gamma(np.arange(4)), "noise variance", GAMMA0 * (1 - PHI**2))
    for n in (30, 1000):
        v = variance_of_mean(n)
        print(
            f"n={n}: Var {v:.4f}, SE {np.sqrt(v):.4f}, naive {2 / np.sqrt(n):.4f}, worth {GAMMA0 / v:.2f} days"
        )
    print("limit factors:", (1 + PHI) / (1 - PHI), (1 - 0.5) / (1 + 0.5))
    bad = toeplitz([1, 0.8, 0])
    print("impossible sequence:", np.array([1, -1, 1]) @ bad @ [1, -1, 1], np.linalg.eigvalsh(bad))
    print("products:", [products(DAYS, h) for h in range(8)])
    print("divided by n:", autocovariance(DAYS, 7).round(3))
    print("divided by n-h:", autocovariance(DAYS, 7, pairs=True).round(3))
    print("smallest eigenvalues:")
    for pairs in (False, True):
        print("  ", pairs, np.linalg.eigvalsh(toeplitz(autocovariance(DAYS, 7, pairs)))[0].round(3))
    for h in (0, 1, 5, 10, 30, 40):
        print(
            f"n=50, lag {h}: by n {np.round(moments_of_estimate(50, h, False), 3)}",
            f"by n-h {np.round(moments_of_estimate(50, h, True), 3)}, truth {gamma(h):.4f}",
        )
    x = months()
    means = x.mean(axis=1)
    half = stats.t.ppf(0.975, 29) * x.std(axis=1, ddof=1) / np.sqrt(30)
    print("20,000 months: sd of means", means.std(), "coverage of t interval", np.mean(np.abs(means) < half))
    volume = nile.load_pandas().data["volume"].to_numpy()
    print("Nile: mean", volume.mean(), "s", volume.std(ddof=1), "naive SE", volume.std(ddof=1) / 10)
    for m in (0, 4, 10, 20):
        print(f"   m={m}: SE {np.sqrt(long_run(volume, m) / 100):.2f}")
    print("every fifth day:", np.sqrt(variance_of_mean(30, PHI**5)))
    print("   sum over all lags:", 2 * autocovariance(volume, 99).sum() - autocovariance(volume, 0)[0])
    draw_matrix()
    draw_divisor()
    draw_mean()


if __name__ == "__main__":
    main()
