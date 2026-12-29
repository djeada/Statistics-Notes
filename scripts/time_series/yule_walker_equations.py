"""Numbers and figures for notes/time_series/yule_walker_equations.md.

python scripts/time_series/yule_walker_equations.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import toeplitz
from statsmodels.datasets import sunspots
from statsmodels.regression.linear_model import burg
from statsmodels.tsa.arima.model import ARIMA

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

EXAMPLE = (0.6, -0.2)  # X_t = 0.6 X_(t-1) - 0.2 X_(t-2) + w_t
WAVE = (2 * 0.95 * np.cos(np.pi / 6), -(0.95**2))  # period 12, factor 0.95 per step


def acf(x, lags):
    z = np.asarray(x, float) - np.mean(x)
    return np.array([z[: len(z) - h] @ z[h:] for h in range(lags + 1)]) / (z @ z)


def solve(rho, p):
    """Coefficients from rho = (1, rho_1, ..., rho_p, ...), and the noise as a share of the variance."""
    phi = np.linalg.solve(toeplitz(rho[:p]), rho[1 : p + 1])
    return phi, 1 - phi @ rho[1 : p + 1]


def levinson(rho):
    """For every order: coefficients and noise share. The last coefficients are the partial autocorrelations."""
    phi, share, steps = np.array([]), 1.0, []
    for k in range(1, len(rho)):
        new = (rho[k] - phi @ rho[k - 1 : 0 : -1]) / share
        phi = np.append(phi - new * phi[::-1], new)
        share *= 1 - new**2
        steps.append((phi, share))
    return steps


def spots():
    return sunspots.load_pandas().data["SUNACTIVITY"].to_numpy()


def least_squares(x, p):
    """Regression of x_t on 1, x_(t-1), ..., x_(t-p); returns the coefficients of the lags."""
    n = len(x)
    rows = np.column_stack([np.ones(n - p)] + [x[p - j : n - j] for j in range(1, p + 1)])
    return np.linalg.lstsq(rows, x[p:], rcond=None)[0][1:]


def padded_least_squares(x, p):
    """The same regression without a constant, on deviations with p zeros before and after the series."""
    z = np.r_[np.zeros(p), x - np.mean(x), np.zeros(p)]
    rows = np.column_stack([z[p - j : len(z) - j] for j in range(1, p + 1)])
    return np.linalg.lstsq(rows, z[p:], rcond=None)[0]


def simulate(phi, n, rng):
    w = rng.normal(size=n + 400)
    x = np.zeros(n + 400)
    for t in range(2, n + 400):
        x[t] = phi[0] * x[t - 1] + phi[1] * x[t - 2] + w[t]
    return x[400:]


def largest_root(phi):
    return np.abs(np.roots(np.r_[1, -np.asarray(phi)])).max()


def compare(n, repeats=2000, phi=WAVE, seed=10):
    """Estimates of (phi_1, phi_2) from the same simulated series by three methods."""
    rng = np.random.default_rng(seed)
    series = [simulate(phi, n, rng) for _ in range(repeats)]
    return {
        "Yule-Walker": np.array([solve(acf(x, 2), 2)[0] for x in series]),
        "least squares": np.array([least_squares(x, 2) for x in series]),
        "Burg": np.array([burg(x, 2)[0] for x in series]),
    }


def draw_lines():
    r = acf(spots(), 2)
    phi, _ = solve(r, 2)
    x = np.linspace(-2.5, 2.5, 2)
    fig, ax = plt.subplots(figsize=(7.4, 4.6))
    ax.fill([-2, 0, 2], [-1, 1, -1], color="#eef6ff", lw=0)
    ax.plot([-2, 0, 2, -2], [-1, 1, -1, -1], color="#9dc8f7", lw=1.3)
    ax.plot(x, (r[1] - x) / r[1], color=C.blue)
    ax.plot(x, r[2] - r[1] * x, color=C.orange)
    ax.plot(*phi, "o", color=C.ink)
    ax.text(phi[0] + 0.08, phi[1] + 0.02, "(1.375, -0.677)", color=C.ink, va="bottom")
    ax.text(-0.2, 1.42, r"lag 1: $\phi_1+0.820\,\phi_2=0.820$", color=C.blue)
    ax.text(
        -2.4, 0.6, r"lag 2: $0.820\,\phi_1+\phi_2=0.451$", color="#b34a12", bbox={"color": "white", "pad": 1}
    )
    ax.text(0, -0.8, "stationary models", color="#1757ac", ha="center")
    ax.set(
        title="Two equations for the sunspots",
        xlabel=r"$\phi_1$",
        ylabel=r"$\phi_2$",
        xlim=(-2.5, 2.5),
        ylim=(-1.1, 1.7),
    )
    save(fig, __file__, "lines")


def draw_orders():
    y = spots()
    steps = levinson(acf(y, 15))
    order = np.arange(1, 16)
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))
    ax = axes[0]
    ax.axhspan(-1.96 / np.sqrt(len(y)), 1.96 / np.sqrt(len(y)), color="#ececec", lw=0)
    ax.axhline(0, color="#9a9a9a", lw=1)
    last = [phi[-1] for phi, _ in steps]
    ax.vlines(order, 0, last, color=C.violet, lw=2)
    ax.plot(order, last, "o", color=C.violet, ms=4)
    ax.set(title="Newest coefficient of each order", xlabel="order $k$", ylabel=r"$\phi_{kk}$")
    ax.grid(False)
    ax = axes[1]
    sd = y.std() * np.sqrt([1] + [share for _, share in steps])
    ax.plot(range(16), sd, "o-", color=C.orange, ms=5, lw=1.5)
    for k, dx, dy in ((0, 0.4, 0), (1, 0.4, 0.6), (2, 0.25, 1.5), (9, 0, -3.4)):
        ax.text(k + dx, sd[k] + dy, f"{sd[k]:.1f}", color="#b34a12", ha="left" if dx else "center")
    ax.set(title="Standard deviation of the noise", xlabel="order $k$", ylabel="sunspots", ylim=(0, 44))
    for ax in axes:
        ax.set_xticks([1, 3, 5, 7, 9, 11, 13, 15])
    fig.tight_layout()
    save(fig, __file__, "orders")


def draw_comparison():
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 3.9), sharex=True, sharey=True)
    bins = np.arange(-1.1, -0.2, 0.025)
    for ax, n in zip(axes, (50, 300), strict=True):
        result = compare(n)
        for name, color in (("Yule-Walker", C.violet), ("least squares", C.orange)):
            ax.hist(result[name][:, 1], bins, color=color, alpha=0.4, density=True)
        ax.axvline(WAVE[1], color=C.ink, ls="--", lw=1.3)
        ax.axvline(-1, color=C.red, lw=1.3)
        ax.set(title=f"{n} values", xlabel=r"estimate of $\phi_2$", yticks=[], xlim=(-1.1, -0.35))
        ax.grid(False)
        ax.spines["left"].set_visible(False)
    axes[0].text(-0.62, 4.4, "Yule-Walker", color=C.violet)
    axes[0].text(-0.84, 7.0, "least squares", color="#b34a12")
    axes[0].text(-0.89, 13, "truth -0.9025", color=C.ink)
    axes[0].text(-1.01, 10, "not\nstationary", color=C.red, ha="right", va="center", fontsize=9.5)
    fig.tight_layout()
    save(fig, __file__, "comparison")


def main():
    use_style()
    rho = [1, EXAMPLE[0] / (1 - EXAMPLE[1])]
    for _ in range(3):
        rho.append(EXAMPLE[0] * rho[-1] + EXAMPLE[1] * rho[-2])
    rho = np.array(rho)
    print(
        "example: rho", rho.round(4), "back", solve(rho, 2), "variance for unit noise", 1 / solve(rho, 2)[1]
    )
    for k, (phi, share) in enumerate(levinson(rho), 1):
        print(f"   order {k}: {phi.round(4)}, noise share {share:.4f}")
    y = spots()
    r = acf(y, 15)
    print("sunspots: r", r[1:4].round(4), "variance (divided by n)", y.var())
    for k, (phi, share) in enumerate(levinson(r)[:9], 1):
        print(
            f"   order {k}: newest {phi[-1]:.3f}, noise sd {np.sqrt(y.var() * share):.2f}", phi[:3].round(3)
        )
    print("   condition number:", (1 + r[1]) / (1 - r[1]), "for rho_1 = 0.99:", 1.99 / 0.01)
    print("   standard error:", np.sqrt((1 - solve(r, 2)[0][1] ** 2) / len(y)))
    fit = ARIMA(y, order=(2, 0, 0)).fit()
    print("   Yule-Walker", solve(r, 2)[0], "least squares", least_squares(y, 2), "ML", fit.params[1:3])
    print("   padded with zeros:", padded_least_squares(y, 2))
    days = np.array([3, 5, 4, 6, 8, 7, 5, 2])
    print("eight days: r_1", acf(days, 1)[1], "least squares", least_squares(days, 1))
    print("true", np.round(WAVE, 4))
    for n in (50, 300):
        for name, values in compare(n).items():
            size = np.array([largest_root(phi) for phi in values])
            print(
                f"n={n}, {name}: mean {values.mean(axis=0).round(3)}, size of the roots {size.mean():.3f}, unstable {np.mean(size >= 1):.4f}"
            )
    draw_lines()
    draw_orders()
    draw_comparison()


if __name__ == "__main__":
    main()
