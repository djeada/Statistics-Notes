"""Numbers and figures for notes/regression/simple_linear_regression.md."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import norm, t

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Eight made-up flats: size in square metres and monthly rent in euros.
SIZE = np.array([30, 40, 45, 50, 60, 65, 70, 80])
RENT = np.array([570, 625, 685, 645, 815, 935, 930, 955])


def fit_line(x, y):
    """Least-squares intercept, slope, SSE, residual standard error s and Sxx."""
    a, d = x - np.mean(x), y - np.mean(y)
    sxx = np.sum(a**2)
    b1 = np.sum(a * d) / sxx
    b0 = np.mean(y) - b1 * np.mean(x)
    sse = np.sum((y - b0 - b1 * x) ** 2)
    return b0, b1, sse, np.sqrt(sse / (len(x) - 2)), sxx


def interval(x, y, x0, new=False, level=0.95):
    """Fitted value at x0 and half the width of the interval for the mean or for one new observation."""
    b0, b1, _, s, sxx = fit_line(x, y)
    variance = 1 / len(x) + (x0 - np.mean(x)) ** 2 / sxx + new
    return b0 + b1 * x0, t.ppf((1 + level) / 2, len(x) - 2) * s * np.sqrt(variance)


def simulated_fits(repetitions=10_000, seed=5):
    """Intercepts and slopes of new samples of eight rents from the line 275 + 9x with sigma = 50."""
    rng = np.random.default_rng(seed)
    y = 275 + 9 * SIZE + rng.normal(0, 50, size=(repetitions, len(SIZE)))
    a = SIZE - SIZE.mean()
    slopes = y @ a / np.sum(a**2)
    return y.mean(axis=1) - slopes * SIZE.mean(), slopes


def residual_cases(seed=21):
    """Four simulated samples: a proper line, a curve, growing scatter, and one far point."""
    rng = np.random.default_rng(seed)
    x = np.sort(rng.uniform(0, 10, 60))
    noise = rng.normal(size=60)
    far = np.append(x[:59] * 0.45, 10), np.append(3 + 0.2 * x[:59] + 0.8 * noise[:59], 12)
    return [
        ("as it should be", x, 2 + x + noise),
        ("a curve", x, 1 + 0.12 * (x + 1) ** 2 + 0.5 * noise),
        ("growing scatter", x, 2 + x + 0.33 * x * noise),
        ("one far point", *far),
    ]


def figure_fit():
    b0, b1, sse, _, sxx = fit_line(SIZE, RENT)
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.4, 4.5), layout="constrained", width_ratios=(1.25, 1))
    grid = np.array([25, 85])
    left.plot(grid, b0 + b1 * grid, color=C.orange)
    left.vlines(SIZE, b0 + b1 * SIZE, RENT, color=C.red, linewidth=2)
    left.plot(SIZE, RENT, "o", color=C.blue)
    left.plot(SIZE.mean(), RENT.mean(), "x", color=C.ink, markersize=9, markeredgewidth=2)
    left.text(56, 748, "mean flat", va="top")
    left.text(66, 795, f"rent = {b0:.0f} + {b1:.0f} · size", va="top")
    left.text(51.2, 672, "residual −80", va="center")
    left.set(title="Eight flats", xlabel="size (m²)", ylabel="rent (euros per month)", xlim=(25, 85))
    slopes = np.linspace(4, 14, 200)
    right.plot(slopes, (sse + sxx * (slopes - b1) ** 2) / 1000, color=C.blue)
    right.plot(b1, sse / 1000, "o", color=C.orange)
    right.text(b1, 8.5, "slope 9: SSE = 15,000", ha="center", va="top")
    right.set(title="Which slope is best?", xlabel="slope tried (euros per m²)", ylabel="SSE (thousands)")
    right.set(ylim=(0, 66), xticks=range(4, 15, 2))
    save(fig, __file__, "fit")


def figure_sampling():
    b0, b1 = simulated_fits()
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.4, 4.3), layout="constrained")
    grid = np.array([25, 85])
    for i in range(40):
        left.plot(grid, b0[i] + b1[i] * grid, color=C.blue, alpha=0.3, linewidth=1)
    left.plot(grid, 275 + 9 * grid, color=C.ink)
    left.set(title="40 samples, 40 lines (simulated)", xlabel="size (m²)", ylabel="rent (euros per month)")
    left.text(57, 640, "black: the true line", va="top")
    right.hist(b1, bins=np.arange(4.5, 13.6, 0.25), density=True, color="#9dc8f7", edgecolor="white")
    slopes = np.linspace(4.5, 13.5, 300)
    se = 50 / np.sqrt(1950)
    right.plot(slopes, norm.pdf(slopes, 9, se), color=C.orange)
    right.text(10.4, 0.27, "normal curve with\nstandard deviation 1.13")
    right.set(title="Slopes of 10,000 samples", xlabel="slope (euros per m²)", ylabel="density")
    save(fig, __file__, "sampling")


def figure_intervals():
    fig, ax = plt.subplots(figsize=(7.8, 4.9), layout="constrained")
    grid = np.linspace(20, 100, 200)
    centre, half_mean = interval(SIZE, RENT, grid)
    _, half_new = interval(SIZE, RENT, grid, new=True)
    ax.fill_between(grid, centre - half_new, centre + half_new, color="#fbd9c6", linewidth=0)
    ax.fill_between(grid, centre - half_mean, centre + half_mean, color="#f6a97f", linewidth=0)
    ax.plot(grid, centre, color=C.orange)
    ax.plot(SIZE, RENT, "o", color=C.blue)
    ax.axvline(60, color=C.gray, linewidth=1, linestyle="--")
    ax.text(60.8, 330, "60 m²", color=C.gray)
    line = {"arrowstyle": "-", "color": C.gray}
    ax.annotate("mean rent of all flats of this size", (50, 760), (23, 1150), arrowprops=line)
    ax.annotate("rent of one more flat", (86, 905), (78, 700), arrowprops=line)
    ax.set(xlabel="size (m²)", ylabel="rent (euros per month)", xlim=(20, 100), ylim=(300, 1400))
    ax.set_title("95% intervals: for a mean and for one flat")
    save(fig, __file__, "intervals")


def figure_residuals():
    fig, axes = plt.subplots(2, 4, figsize=(11.4, 5.4), sharex="col", layout="constrained")
    for (top, bottom), (title, x, y) in zip(axes.T, residual_cases()):
        b0, b1, sse, _, _ = fit_line(x, y)
        r2 = 1 - sse / np.sum((y - y.mean()) ** 2)
        ends = np.array([x.min(), x.max()])
        top.plot(x, y, "o", color=C.blue, markersize=4)
        top.plot(ends, b0 + b1 * ends, color=C.orange)
        top.set_title(title.capitalize())
        top.text(0.04, 0.96, f"$R^2$ = {r2:.2f}", transform=top.transAxes, va="top")
        bottom.axhline(0, color=C.orange)
        bottom.plot(x, y - b0 - b1 * x, "o", color=C.blue, markersize=4)
        bottom.set_xlabel("$x$")
    axes[0, 0].set_ylabel("data and line (simulated)")
    axes[1, 0].set_ylabel("residual")
    save(fig, __file__, "residuals")


def main():
    use_style()
    a, d = SIZE - SIZE.mean(), RENT - RENT.mean()
    print("means", SIZE.mean(), RENT.mean(), "sums", np.sum(a * d), np.sum(a**2), np.sum(d**2))
    b0, b1, sse, s, sxx = fit_line(SIZE, RENT)
    sst = np.sum(d**2)
    print(f"rent = {b0:.0f} + {b1:.0f} size, SSE {sse:.0f}, s {s:.0f}, R^2 {1 - sse / sst:.3f}")
    print("residuals:", (RENT - b0 - b1 * SIZE).round(6))
    se = s / np.sqrt(sxx)
    quantile = t.ppf(0.975, 6)
    print(f"SE {se:.3f}, t {b1 / se:.2f}, p {2 * t.sf(b1 / se, 6):.4f}, F {(sst - sse) / s**2:.1f}")
    print(f"slope: {b1:.0f} +- {quantile * se:.2f}, quantile {quantile:.3f}")
    se0 = s * np.sqrt(1 / 8 + SIZE.mean() ** 2 / sxx)
    print(f"intercept: SE {se0:.1f}, +- {quantile * se0:.0f}")
    for x0 in (55, 60, 80, 150):
        for new in (False, True):
            centre, half = interval(SIZE, RENT, x0, new)
            name = "one new flat" if new else "mean"
            print(
                f"{x0:4} m2, {name:12}: {centre:.0f} +- {half:.1f} = {centre - half:.0f} to {centre + half:.0f}"
            )
    print("leverage:", (1 / 8 + a**2 / sxx).round(3))
    slopes = simulated_fits()[1]
    print(f"simulated slopes: mean {slopes.mean():.2f}, sd {slopes.std(ddof=1):.2f}")
    spread = sxx / 7
    print(f"measurement error of 10 m2 shrinks the slope to {9 * spread / (spread + 100):.1f}")
    print(f"size on rent: {np.sum(a * d) / sst:.4f} m2 per euro, turned round {sst / np.sum(a * d):.2f}")
    for title, x, y in residual_cases():
        _, f1, sse, _, _ = fit_line(x, y)
        print(f"{title:16} slope {f1:.2f}, R^2 {1 - sse / np.sum((y - y.mean()) ** 2):.2f}")
    _, x, y = residual_cases()[3]
    print(f"without the far point: slope {fit_line(x[:-1], y[:-1])[1]:.2f}")
    figure_fit()
    figure_sampling()
    figure_intervals()
    figure_residuals()


if __name__ == "__main__":
    main()
