"""Numbers and figures for notes/regression/logistic_regression.md."""

import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.optimize import brentq
from scipy.special import expit, logit
from scipy.stats import chi2, norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

# Ten made-up students: hours of study, practice exams taken, and whether they passed.
HOURS = np.arange(1, 11)
EXAMS = np.array([0, 1, 2, 3, 0, 2, 3, 1, 4, 2])
PASSED = np.array([0, 0, 0, 1, 0, 1, 0, 1, 1, 1])
SEPARATED = (HOURS > 5).astype(int)  # the outcome if everybody with more than five hours had passed


def design(*columns):
    return np.column_stack([np.ones(len(columns[0])), *columns]).astype(float)


def log_likelihood(b, X, y):
    score = X @ b
    return np.sum(y * score - np.logaddexp(0, score))


def newton(X, y, steps=10):
    """All iterates of Newton's method from zero, and the inverse information matrix at the end."""
    b = np.zeros(X.shape[1])
    path = [b]
    for _ in range(steps):
        p = expit(X @ b)
        information = (X.T * (p * (1 - p))) @ X
        b = b + np.linalg.solve(information, X.T @ (y - p))
        path.append(b)
    p = expit(X @ b)
    return np.array(path), np.linalg.inv((X.T * (p * (1 - p))) @ X)


def slope_likelihood(slope, y=PASSED):
    """Log-likelihood of a curve through (5.5, 1/2), where it passes for these symmetric data."""
    return log_likelihood(np.array([slope]), (HOURS - 5.5)[:, None], y)


def likelihood_interval(level=0.95):
    """Slopes that a likelihood-ratio test does not reject."""
    best = newton(design(HOURS), PASSED)[0][-1][1]
    cut = slope_likelihood(best) - chi2.ppf(level, 1) / 2
    return brentq(lambda s: slope_likelihood(s) - cut, 0, best), brentq(
        lambda s: slope_likelihood(s) - cut, best, 5
    )


def after_odds_ratio(p, ratio):
    """New probability after the odds have been multiplied by a ratio."""
    return ratio * p / (1 - p + ratio * p)


def probability_interval(hours, level=0.95):
    """Fitted probability and its interval, calculated on the scale of the log-odds."""
    path, covariance = newton(design(HOURS), PASSED)
    x0 = np.array([1, hours])
    centre, half = x0 @ path[-1], norm.ppf((1 + level) / 2) * np.sqrt(x0 @ covariance @ x0)
    return expit(centre), expit(centre - half), expit(centre + half)


def figure_fit():
    b = newton(design(HOURS), PASSED)[0][-1]
    slope, intercept = np.polyfit(HOURS, PASSED, 1)
    fig, ax = plt.subplots(figsize=(8, 4.4), layout="constrained")
    x = np.linspace(-1, 12, 300)
    ax.axhspan(1, 1.25, color="#f3f3f3", linewidth=0)
    ax.axhspan(-0.25, 0, color="#f3f3f3", linewidth=0)
    ax.plot(x, intercept + slope * x, color=C.gray, linestyle="--")
    ax.plot(x, expit(b[0] + b[1] * x), color=C.orange)
    ax.plot(HOURS, PASSED, "o", color=C.blue)
    ax.text(10, 1.15, "straight line", ha="right")
    ax.text(7.7, 0.62, "logistic curve")
    ax.text(-0.8, 1.125, "impossible", color=C.gray, va="center")
    ax.set(xlabel="hours of study", ylabel="failed (0) or passed (1)", xlim=(-1, 12), ylim=(-0.25, 1.25))
    ax.set(xticks=range(0, 13, 2), yticks=(0, 0.25, 0.5, 0.75, 1))
    ax.set_title("Ten students")
    save(fig, __file__, "fit")


def figure_likelihood():
    fig, (left, right) = plt.subplots(1, 2, figsize=(10.6, 4.4), layout="constrained")
    best = newton(design(HOURS), PASSED)[0][-1][1]
    top = slope_likelihood(best)
    low, high = likelihood_interval()
    s = np.linspace(-0.25, 2.5, 300)
    left.plot(s, [slope_likelihood(v) for v in s], color=C.blue)
    left.plot([low, high], [top - chi2.ppf(0.95, 1) / 2] * 2, color=C.orange, linewidth=2.5)
    left.text((low + high) / 2 + 0.1, -6.62, "95% interval: 0.08 to 1.81", ha="center")
    left.plot(best, top, "o", color=C.orange)
    left.text(best, top + 0.12, f"maximum at {best:.3f}", ha="center")
    left.plot(0, slope_likelihood(0), "o", color=C.ink)
    left.text(0.06, -7.12, "no influence: $10\\ln 0.5=-6.93$", va="center")
    left.set(title="The ten students", xlabel="slope $b_1$", ylabel="log-likelihood", ylim=(-9, -3.8))
    s = np.linspace(0, 8, 300)
    right.plot(s, [slope_likelihood(v, SEPARATED) for v in s], color=C.blue)
    right.axhline(0, color=C.gray, linestyle="--", linewidth=1.3)
    right.text(4.4, -1.1, "rises for ever,\nno maximum")
    right.set(
        title="Everybody above 5 hours passes",
        xlabel="slope $b_1$",
        ylabel="log-likelihood",
        ylim=(-7.2, 0.4),
    )
    save(fig, __file__, "likelihood")


def figure_odds():
    fig, ax = plt.subplots(figsize=(5.8, 5.2), layout="constrained")
    p = np.linspace(0, 1, 300)
    ax.plot(p, p, color=C.gray, linestyle="--", linewidth=1.3)
    ax.plot(p, after_odds_ratio(p, 2), color=C.orange)
    for before in (0.1, 0.5, 0.9):
        after = after_odds_ratio(before, 2)
        ax.annotate(
            "", (before, after), (before, before), arrowprops={"arrowstyle": "-|>", "color": C.blue, "lw": 2}
        )
        x, y, side = (0.13, 0.07, "left") if before == 0.1 else (before - 0.02, after + 0.02, "right")
        ax.text(x, y, f"{before} → {after:.2f}", ha=side, va="bottom")
    ax.set(
        xlabel="probability before", ylabel="probability after", xlim=(0, 1), ylim=(0, 1.04), aspect="equal"
    )
    ax.set_title("The odds are doubled")
    save(fig, __file__, "odds")


def figure_two_predictors():
    b = newton(design(HOURS, EXAMS), PASSED)[0][-1]
    fig, ax = plt.subplots(figsize=(7.6, 4.6), layout="constrained")
    x, z = np.meshgrid(np.linspace(0, 11, 200), np.linspace(-0.5, 4.6, 200))
    p = expit(b[0] + b[1] * x + b[2] * z)
    levels = (0.1, 0.3, 0.5, 0.7, 0.9)
    lines = ax.contour(
        x, z, p, levels=levels, colors=C.gray, linewidths=(1, 1, 2.4, 1, 1), linestyles="solid"
    )
    places = [(logit(q) - b[0] - b[2] * 3.55) / b[1] for q in levels]
    ax.clabel(lines, fmt="%.1f", fontsize=10, manual=[(place, 3.55) for place in places])
    for value, colour, marker, name in ((0, C.red, "X", "failed"), (1, C.blue, "o", "passed")):
        group = value == PASSED
        ax.plot(
            HOURS[group],
            EXAMS[group],
            marker,
            color=colour,
            markersize=10,
            markeredgecolor="white",
            label=name,
        )
    ax.legend(loc="lower right")
    ax.set(xlabel="hours of study", ylabel="practice exams", xlim=(0, 11), ylim=(-0.5, 4.6), xticks=range(12))
    ax.set_title("Lines of equal probability of passing")
    save(fig, __file__, "two_predictors")


def main():
    use_style()
    print("least-squares line:", np.polyfit(HOURS, PASSED, 1).round(3))
    X = design(HOURS)
    path, covariance = newton(X, PASSED)
    b, se = path[-1], np.sqrt(np.diag(covariance))
    print("Newton:", path[:6].round(4).tolist())
    print(f"b {b.round(3)}, SE {se.round(3)}, z {b[1] / se[1]:.2f}, p {2 * norm.sf(b[1] / se[1]):.3f}")
    print("Wald interval:", (b[1] + np.array([-1, 1]) * norm.ppf(0.975) * se[1]).round(3))
    print("probabilities:", expit(X @ b).round(3), "sum", expit(X @ b).sum().round(6))
    full, null = log_likelihood(b, X, PASSED), 10 * np.log(0.5)
    print(f"log-likelihood {full:.3f} against {null:.3f}: statistic {2 * (full - null):.2f}", end=", ")
    print(f"p {chi2.sf(2 * (full - null), 1):.3f}")
    low, high = likelihood_interval()
    print(f"likelihood interval {low:.3f} to {high:.3f}")
    print(f"odds ratio {np.exp(b[1]):.2f}, from {np.exp(low):.2f} to {np.exp(high):.2f}")
    print("7 hours:", np.round(probability_interval(7), 3))
    X2 = design(HOURS, EXAMS)
    path2, covariance2 = newton(X2, PASSED)
    b2 = path2[-1]
    more = log_likelihood(b2, X2, PASSED)
    print(
        f"with exams: b {b2.round(3)}, SE {np.sqrt(np.diag(covariance2)).round(3)}, odds ratios {np.exp(b2[1:]).round(2)}"
    )
    print(
        f"log-likelihood {more:.3f}, statistic {2 * (more - full):.2f}, p {chi2.sf(2 * (more - full), 1):.2f}"
    )
    print("5 hours, 2 exams and 7 hours, 3 exams:", expit(design([5, 7], [2, 3]) @ b2).round(3))
    print("separated data:", [(s, round(slope_likelihood(s, SEPARATED), 4)) for s in (1, 2, 4, 8)])
    figure_fit()
    figure_likelihood()
    figure_odds()
    figure_two_predictors()


if __name__ == "__main__":
    main()
