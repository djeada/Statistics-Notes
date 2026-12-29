"""Numbers and figures for notes/time_series/financial_time_series_models.md.

python scripts/time_series/financial_time_series_models.py

All prices are simulated. Returns are in percent, variances in percent squared.
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import optimize, stats
from scipy.signal import lfilter
from scipy.special import expit

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

ALPHA0, ALPHA1, BETA1 = 0.02, 0.10, 0.88  # GARCH(1,1) of the simulated share, long-run variance 1
MEAN = 0.03  # average return per day, percent
DAYS, SEED = 2000, 51


def variances(shocks, a0, a1, b1, start):
    """Conditional variances h_1, ..., h_{n+1} of a GARCH(1,1) from the shocks of n days."""
    # h_{t+1} = (a0 + a1 * shock_t^2) + b1 * h_t is a recursive filter.
    news = a0 + a1 * np.asarray(shocks, float) ** 2
    later, _ = lfilter([1.0], [1.0, -b1], news, zi=[b1 * start])
    return np.append(start, later)


def simulate(days=DAYS, seed=SEED, a0=ALPHA0, a1=ALPHA1, b1=BETA1, mean=MEAN):
    """Returns and their true conditional variances; normal shocks, 500 days are thrown away."""
    z = np.random.default_rng(seed).normal(size=days + 500)
    h, shock = np.empty(len(z)), np.empty(len(z))
    h[0] = a0 / (1 - a1 - b1)
    shock[0] = np.sqrt(h[0]) * z[0]
    for t in range(1, len(z)):
        h[t] = a0 + a1 * shock[t - 1] ** 2 + b1 * h[t - 1]
        shock[t] = np.sqrt(h[t]) * z[t]
    return mean + shock[500:], h[500:]


def long_run(a0, a1, b1):
    return a0 / (1 - a1 - b1)


def variance_forecast(h_next, steps, a0=ALPHA0, a1=ALPHA1, b1=BETA1):
    """Expected variance 1, 2, ..., steps days ahead, given the variance of the next day."""
    v = long_run(a0, a1, b1)
    return v + (a1 + b1) ** np.arange(steps) * (h_next - v)


def kurtosis(a1=ALPHA1, b1=BETA1):
    """Fourth moment over squared variance for normal shocks."""
    p = a1 + b1
    return 3 * (1 - p**2) / (1 - p**2 - 2 * a1**2)


def square_acf(lags, a1=ALPHA1, b1=BETA1):
    """Theoretical autocorrelation of the squared shocks at lags 1, 2, ..."""
    first = a1 * (1 - a1 * b1 - b1**2) / (1 - 2 * a1 * b1 - b1**2)
    return first * (a1 + b1) ** (np.asarray(lags) - 1)


def acf(x, lags):
    z = x - x.mean()
    return np.array([z[h:] @ z[: len(z) - h] for h in range(1, lags + 1)]) / (z @ z)


def fit_garch(returns):
    """Maximum likelihood with normal shocks. Returns a0, a1, b1."""
    shocks = returns - returns.mean()
    level = shocks.var()

    def unpack(v):
        persistence, share = expit(v[0]), expit(v[1])
        return level * np.exp(v[2]) * (1 - persistence), persistence * share, persistence * (1 - share)

    def loss(v):
        h = variances(shocks, *unpack(v), level)[:-1]
        return np.sum(np.log(h) + shocks**2 / h)

    best = optimize.minimize(
        loss, [3.0, -2.0, 0.0], method="Nelder-Mead", options={"xatol": 1e-4, "fatol": 1e-4}
    )
    return unpack(best.x)


def many_fits(days, repeats=150):
    """Estimated (a0, a1, b1) for independent simulated series."""
    return np.array([fit_garch(simulate(days, 1000 + i)[0]) for i in range(repeats)])


def broken(days=1000, seed=5):
    """Independent normal returns: standard deviation 0.7 for `days` days, then 1.6."""
    sd = np.repeat([0.7, 1.6], days)
    return sd * np.random.default_rng(seed).normal(size=2 * days), sd


def exceedances(returns, h):
    """Share of days below the 1% quantile of a normal distribution: constant variance and GARCH, by calm and wild days."""
    z = stats.norm.ppf(0.01)
    constant = returns < returns.mean() + z * returns.std()
    model = returns < returns.mean() + z * np.sqrt(h)
    wild = h > np.quantile(h, 0.8)
    return {
        name: (np.mean(hit), np.mean(hit[~wild]), np.mean(hit[wild]))
        for name, hit in (("constant", constant), ("GARCH", model))
    }


def figure_returns(returns, h):
    price = 100 * np.exp(np.cumsum(returns) / 100)
    day = np.arange(1, len(returns) + 1)
    fig, axes = plt.subplots(2, 1, figsize=(8.6, 5.6), sharex=True, height_ratios=(1, 1.3))
    axes[0].plot(day, price, color=C.blue, lw=1.2)
    axes[0].set(title="Price")
    ax = axes[1]
    ax.plot(day, returns, color=C.blue, lw=0.6)
    for sign in (-1, 1):
        ax.plot(day, MEAN + sign * 2 * np.sqrt(h), color=C.orange, lw=1.3)
    ax.text(420, 5.6, "± 2 conditional standard deviations", color=C.orange)
    ax.set(title="Daily return, percent", xlabel="trading day", xlim=(0, len(returns)), ylim=(-7.5, 7.5))
    fig.tight_layout()
    save(fig, __file__, "returns")


def figure_memory(returns):
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4))
    ax, lags = axes[0], np.arange(1, 41)
    band = 1.96 / np.sqrt(len(returns))
    ax.axhspan(-band, band, color=C.light, alpha=0.6, lw=0)
    ax.vlines(lags - 0.18, 0, acf(returns, 40), color=C.blue, lw=2.4)
    ax.vlines(lags + 0.18, 0, acf((returns - returns.mean()) ** 2, 40), color=C.orange, lw=2.4)
    ax.axhline(0, color=C.gray, lw=0.8)
    ax.text(18, 0.27, "squared returns", color=C.orange)
    ax.text(18, -0.1, "returns", color=C.blue)
    ax.set(title="Autocorrelation", xlabel="lag in days", ylim=(-0.14, 0.4))
    ax = axes[1]
    z = (returns - returns.mean()) / returns.std()
    ax.hist(z, np.arange(-7, 7.1, 0.25), density=True, color=C.blue, alpha=0.4)
    grid = np.linspace(-7, 7, 400)
    ax.semilogy(grid, stats.norm.pdf(grid), color=C.gray)
    ax.text(3.7, 0.015, "returns", color=C.blue)
    ax.text(1.5, 0.3, "normal", color=C.gray)
    ax.set(
        title="Tails",
        xlabel="standard deviations",
        ylabel="density, logarithmic",
        ylim=(1e-4, 1),
        xlim=(-7, 7),
    )
    fig.tight_layout()
    save(fig, __file__, "memory")


def figure_forecast(after_crash):
    fig, ax = plt.subplots(figsize=(8, 4.1))
    k = np.arange(1, 121)
    for h, color, label, at in (
        (after_crash, C.red, "after the day with −4%", (22, 2.1)),
        (0.4, C.blue, "after a calm spell", (22, 0.5)),
    ):
        ax.plot(k, variance_forecast(h, 120), color=color)
        ax.text(*at, label, color=color)
    ax.axhline(1, color=C.gray, lw=1.2, ls="--")
    ax.text(2, 1.04, "long-run variance", color=C.gray, va="bottom")
    ax.set(xlabel="days ahead", ylabel="expected variance", ylim=(0, 2.7), xlim=(0, 121))
    save(fig, __file__, "forecast")


def figure_break(returns, sd, fitted):
    day = np.arange(1, len(returns) + 1)
    h = variances(returns - returns.mean(), *fitted, returns.var())[:-1]
    fig, ax = plt.subplots(figsize=(8.6, 4))
    ax.plot(day, np.abs(returns), color=C.blue, lw=0.6, alpha=0.6)
    ax.plot(day, np.sqrt(h), color=C.orange, lw=1.6)
    ax.plot(day, sd, color=C.ink, lw=1.4, ls="--")
    ax.text(40, 3.6, "size of the return", color=C.blue)
    ax.text(40, 3.1, "GARCH standard deviation", color=C.orange)
    ax.text(40, 2.6, "true standard deviation", color=C.ink)
    ax.set(xlabel="trading day", ylabel="percent", xlim=(0, len(returns)), ylim=(0, 6))
    save(fig, __file__, "break")


def main():
    use_style()
    print("log returns", 100 * np.log([0.9, 1.1, 0.99]), "of 2%:", 100 * np.log(1.02))
    day_returns = [0.5, -4.0, 1.0, -0.3]
    h = variances(day_returns, ALPHA0, ALPHA1, BETA1, 1.0)
    print("by hand: h", h.round(4), "SD", np.sqrt(h).round(3))
    print("ARCH(1) with 0.5, 0.5:", variances(day_returns, 0.5, 0.5, 0.0, 1.0))
    crash = h[2]
    path = variance_forecast(crash, 250)
    print("variance 1, 11, 35, 101 days ahead", path[[0, 10, 34, 100]].round(3), end=", ")
    print("half-life", np.log(0.5) / np.log(ALPHA1 + BETA1))
    print("ten days: variance", path[:10].sum(), "SD", np.sqrt(path[:10].sum()), end=", ")
    print("root rule", np.sqrt(10 * crash), "calm", np.sqrt(10))
    print("kurtosis", kurtosis(), "acf of squares", square_acf([1, 2, 10, 40]).round(3))

    returns, h = simulate()
    print(f"simulated: mean {returns.mean():.3f}, SD {returns.std(ddof=1):.3f}", end=", ")
    print(
        f"kurtosis {stats.kurtosis(returns, fisher=False):.2f}, min {returns.min():.2f}, max {returns.max():.2f}"
    )
    z = (returns - returns.mean()) / returns.std()
    print("  beyond 4 SD:", np.sum(np.abs(z) > 4), "normal expects", 2 * stats.norm.sf(4) * len(z))
    print("  SD between", np.sqrt(h.min()), np.sqrt(h.max()))
    band = 1.96 / np.sqrt(len(returns))
    r, s = acf(returns, 40), acf((returns - returns.mean()) ** 2, 40)
    print("  acf returns lags 1-5", r[:5].round(3), "outside the band", np.sum(np.abs(r) > band), "of 40")
    print("  acf squares lags 1-5", s[:5].round(3), "outside the band", np.sum(np.abs(s) > band))
    fitted = fit_garch(returns)
    print("  fit", np.round(fitted, 4), "sum", fitted[1] + fitted[2], "long run", long_run(*fitted))
    model = variances(returns - returns.mean(), *fitted, returns.var())[:-1]
    e = (returns - returns.mean()) / np.sqrt(model)
    print(
        "  standardized: kurtosis", stats.kurtosis(e, fisher=False), "acf of squares", acf(e**2, 5).round(3)
    )
    for name, shares in exceedances(returns, model).items():
        print(f"  below the 1% quantile, {name}: all, calm, wild", np.round(shares, 4))
    worst = np.argmin(returns)
    print(f"  worst day {worst + 1}: {returns[worst]:.2f}, SD expected {np.sqrt(model[worst]):.2f}", end=", ")
    print(f"next day {np.sqrt(model[worst + 1]):.2f}")
    print("  correlation of return and variance", np.corrcoef(returns, model)[0, 1])
    for days in (250, 2000):
        fits = many_fits(days)
        total = fits[:, 1] + fits[:, 2]
        print(f"  {days} days: 5% and 95% of a1+b1", np.quantile(total, [0.05, 0.5, 0.95]).round(3), end=" ")
        print(
            "a1",
            np.quantile(fits[:, 1], [0.05, 0.95]).round(3),
            "b1",
            np.quantile(fits[:, 2], [0.05, 0.95]).round(3),
        )
    jump, sd = broken()
    fake = fit_garch(jump)
    print("break: fit", np.round(fake, 4), "sum", fake[1] + fake[2])
    print("   halves:", [np.round(fit_garch(part), 3).tolist() for part in (jump[:1000], jump[1000:])])
    figure_returns(returns, h)
    figure_memory(returns)
    figure_forecast(crash)
    figure_break(jump, sd, fake)


if __name__ == "__main__":
    main()
