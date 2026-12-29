"""Numbers and figures for notes/time_series/difference_equations.md.

python scripts/time_series/difference_equations.py
"""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from statsmodels.datasets import sunspots

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

WAVE = (1.5, -0.75)  # the running example: roots 0.75 +- 0.433i


def recursion(phi, start, steps, constant=0.0):
    """x_t = constant + phi_1 x_(t-1) + phi_2 x_(t-2) + ..., from the given first values."""
    x = list(map(float, start))
    while len(x) < steps:
        x.append(constant + sum(c * x[-k] for k, c in enumerate(phi, 1)))
    return np.array(x)


def roots(phi):
    """Zeros of r^p - phi_1 r^(p-1) - ... - phi_p."""
    return np.roots(np.r_[1, -np.asarray(phi)])


def polar(phi):
    """Factor per step and period for two complex roots."""
    size = np.sqrt(-phi[1])
    angle = np.arccos(phi[0] / (2 * size))
    return size, angle, 2 * np.pi / angle


def acf_ar2(phi, lags):
    """Autocorrelations of X_t = phi_1 X_(t-1) + phi_2 X_(t-2) + w_t."""
    return recursion(phi, (1, phi[0] / (1 - phi[1])), lags + 1)


def acf_closed(phi, lags):
    """The same from the solution with sine and cosine."""
    size, angle, _ = polar(phi)
    first = phi[0] / (1 - phi[1])
    b = (first - size * np.cos(angle)) / (size * np.sin(angle))
    h = np.arange(lags + 1)
    return size**h * (np.cos(angle * h) + b * np.sin(angle * h)), b


def simulate(phi, n, seed):
    w = np.random.default_rng(seed).normal(size=n + 300)
    x = np.zeros(n + 300)
    for t in range(2, n + 300):
        x[t] = phi[0] * x[t - 1] + phi[1] * x[t - 2] + w[t]
    return x[300:]


def upward_crossings(x):
    """Times at which the series crosses zero from below."""
    return np.flatnonzero((x[:-1] < 0) & (x[1:] >= 0)) + 1


def spots():
    """Yearly sunspot numbers, 1700 to 2008."""
    return sunspots.load_pandas().data["SUNACTIVITY"].to_numpy()


def sample_acf(x, lags):
    z = x - x.mean()
    return np.array([z[: len(z) - h] @ z[h:] for h in range(lags + 1)]) / (z @ z)


def fit_two_lags(r):
    """phi_1 and phi_2 of the model whose first two autocorrelations are r_1 and r_2."""
    return r[1] * (1 - r[2]) / (1 - r[1] ** 2), (r[2] - r[1] ** 2) / (1 - r[1] ** 2)


def draw_roots():
    cases = (
        ("Two real roots", (0.5, 0.24), C.blue, "0.8 and -0.3"),
        ("One double root", (1.0, -0.25), C.aqua, "0.5, twice"),
        ("Two complex roots", WAVE, C.orange, r"$0.75\pm0.43i$"),
    )
    fig, axes = plt.subplots(2, 3, figsize=(10.4, 6), height_ratios=(1.35, 1))
    circle = np.exp(1j * np.linspace(0, 2 * np.pi, 300))
    for (top, bottom), (title, phi, color, text) in zip(axes.T, cases, strict=True):
        top.plot(circle.real, circle.imag, color=C.gray, lw=1.2, ls="--")
        top.axhline(0, color="#c9c9c9", lw=1)
        top.axvline(0, color="#c9c9c9", lw=1)
        z = roots(phi)
        top.plot(z.real, z.imag, "o", color=color, ms=9)
        if phi == WAVE:
            top.plot([0, z[0].real], [0, z[0].imag], color=color, lw=1.2)
            top.text(0.3, 0.05, "30°", color=color, fontsize=9.5)
        top.text(0, -0.62, text, ha="center", color=color, bbox={"color": "white", "pad": 1})
        top.set(title=title, aspect="equal", xticks=[-1, 0, 1], yticks=[-1, 0, 1])
        top.grid(False)
        x = recursion(phi, (0, 1), 27)[1:]
        bottom.axhline(0, color="#9a9a9a", lw=1)
        bottom.plot(range(26), x, "o-", color=color, ms=4, lw=1.4)
        bottom.set(ylim=(-0.8, 1.7), xlabel="step $t$", xticks=range(0, 25, 6))
    axes[1, 0].set_ylabel("$x_t$ after a push of 1")
    fig.tight_layout()
    save(fig, __file__, "roots")


def draw_first_order():
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.9))
    ax = axes[0]
    for start, color in ((10, C.blue), (0, C.violet)):
        ax.plot(recursion((0.7,), (start,), 16, 2), "o-", color=color, ms=4.5, lw=1.5)
    ax.axhline(2 / 0.3, color=C.gray, ls="--", lw=1.3)
    ax.text(15, 6.95, "balance 6.67", color=C.gray, ha="right")
    ax.text(1.7, 8.7, "first dose 10 mg", color=C.blue)
    ax.text(2.4, 3.1, "nothing at the start", color=C.violet)
    ax.set(title="2 mg a day, 70% remains", xlabel="day", ylabel="mg in the body", ylim=(-0.3, 10.6))
    ax = axes[1]
    for a, color, at in (
        (0.7, C.blue, (4.6, 0.33)),
        (-0.7, C.aqua, (5.3, -0.42)),
        (1.05, C.red, (7, 1.6)),
    ):
        ax.plot(a ** np.arange(13), "o-", color=color, ms=4.5, lw=1.5)
        ax.text(*at, f"$a={a}$", color=color)
    ax.axhline(0, color="#9a9a9a", lw=1)
    ax.set(title="What becomes of a deviation of 1", xlabel="step $t$", ylabel="$a^t$", ylim=(-0.85, 2))
    fig.tight_layout()
    save(fig, __file__, "first_order")


def draw_cycle():
    x = simulate(WAVE, 200, seed=2)
    y = spots()
    r = sample_acf(y, 36)
    phi = fit_two_lags(r)
    fig = plt.figure(figsize=(10.4, 6))
    grid = fig.add_gridspec(2, 2)
    ax = fig.add_subplot(grid[0, :])
    ax.axhline(0, color="#9a9a9a", lw=1)
    ax.plot(x, color=C.orange, lw=1.5)
    for t in upward_crossings(x):
        ax.plot(t, -8.2, marker=2, color=C.gray, ms=7)
    ax.text(200, 7.2, "marks below: crossing zero upward", color=C.gray, ha="right", fontsize=9.5)
    ax.set(title="The same equation with random pushes", xlabel="step $t$", xlim=(0, 200), ylim=(-8.4, 8.4))
    ax = fig.add_subplot(grid[1, 0])
    lags = np.arange(37)
    size, _, _ = polar(WAVE)
    ax.axhline(0, color="#9a9a9a", lw=1)
    ax.vlines(lags, 0, acf_ar2(WAVE, 36), color=C.orange, lw=2)
    ax.plot(lags, acf_ar2(WAVE, 36), "o", color=C.orange, ms=3.5)
    for sign in (1, -1):
        ax.plot(lags, sign * 1.03 * size**lags, color=C.gray, ls="--", lw=1.1)
    ax.text(9, 0.5, r"size falls as $0.866^h$", color=C.gray)
    ax.set(title="Its autocorrelations", xlabel="lag $h$", ylim=(-0.75, 1.08), xticks=range(0, 37, 6))
    ax.grid(False)
    ax = fig.add_subplot(grid[1, 1])
    ax.axhline(0, color="#9a9a9a", lw=1)
    ax.vlines(lags, 0, r, color=C.blue, lw=2)
    ax.plot(lags, r, "o", color=C.blue, ms=3.5)
    ax.plot(lags, acf_ar2(phi, 36), color=C.orange)
    ax.text(12.6, 0.62, "sunspots", color=C.blue)
    ax.text(2.6, 0.9, "model with two lags", color="#b34a12")
    ax.set(title="Sunspots", xlabel="lag (years)", ylim=(-0.75, 1.08), xticks=range(0, 37, 6))
    ax.grid(False)
    fig.tight_layout()
    save(fig, __file__, "cycle")


def main():
    use_style()
    push = recursion(WAVE, (0, 1), 26)[1:]
    print("push:", push[:13].round(3), "next zero crossing", push[17].round(6))
    print("medicine:", recursion((0.7,), (10,), 5, 2).round(3), "balance", 2 / 0.3)
    print("days until within 0.1 of the balance:", np.log(0.1 / (10 - 2 / 0.3)) / np.log(0.7))
    print("roots 2 and 3:", recursion((5, -6), (4, 10), 6), 2 * 2.0 ** np.arange(6) + 2 * 3.0 ** np.arange(6))
    print("double root:", recursion((1, -0.25), (1, 1), 6), (1 + np.arange(6)) * 0.5 ** np.arange(6))
    print(
        "wave: roots", roots(WAVE), "size, angle, period", polar(WAVE), "degrees", np.degrees(polar(WAVE)[1])
    )
    values, b = acf_closed(WAVE, 12)
    print("ACF:", acf_ar2(WAVE, 12).round(3), "coefficient of the sine", b, np.abs(values).max())
    for lag in (12, 24):
        print("   size after", lag, ":", polar(WAVE)[0] ** lag)
    x = simulate(WAVE, 200, seed=2)
    gaps = np.diff(upward_crossings(x))
    print("simulated: gaps between upward crossings", gaps, "mean", gaps.mean())
    many = np.diff(upward_crossings(simulate(WAVE, 200_000, seed=3)))
    print("   long run:", many.mean(), np.percentile(many, [10, 50, 90]))
    y = spots()
    r = sample_acf(y, 36)
    phi = fit_two_lags(r)
    print("sunspots: r", r[1:3].round(4), "phi", np.round(phi, 4), "size, angle, period", polar(phi))
    print("   ACF at 11 and 21, data and model:", r[[10, 11, 21]], acf_ar2(phi, 21)[[10, 11, 21]])
    print("question 2:", polar((0.6, -0.2)), polar((0.6, -0.2))[0] ** polar((0.6, -0.2))[2])
    print("question 4:", roots((0.5, 0.6)))
    print("Fibonacci from 2, 3:", recursion((1, 1), (2, 3), 12), roots((1, 1)))
    draw_first_order()
    draw_roots()
    draw_cycle()


if __name__ == "__main__":
    main()
