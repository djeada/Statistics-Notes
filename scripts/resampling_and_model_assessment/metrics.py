"""Numbers and figures for notes/resampling_and_model_assessment/metrics.md.

Two apps that predict ten delivery times, and a spam filter that scores ten mails (all made up).
"""

import sys
from math import log, sqrt
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.stats import binomtest, norm

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
from statviz import C, save, use_style

MINUTES = np.array([26, 34, 21, 55, 23, 28, 40, 18, 31, 24])
APPS = {
    "A": np.array([25, 32, 22, 31, 24, 27, 36, 20, 30, 25]),
    "B": np.array([20, 40, 27, 48, 17, 34, 34, 24, 37, 18]),
}
SPAM = np.array([0.95, 0.85, 0.60, 0.40, 0.15])  # scores of the five spam mails
GOOD = np.array([0.70, 0.30, 0.25, 0.10, 0.05])  # scores of the five good mails
SHIFT = 2 * norm.ppf(0.9)  # distance between the score distributions of the large example


def regression_metrics(y, prediction):
    e = y - prediction
    return {
        "mean error": e.mean(),
        "MAE": np.abs(e).mean(),
        "MSE": np.mean(e**2),
        "RMSE": sqrt(np.mean(e**2)),
        "R2": 1 - np.sum(e**2) / np.sum((y - y.mean()) ** 2),
    }


def confusion(threshold):
    """TP, FN, FP, TN when every mail with a score of at least the threshold is called spam."""
    tp, fp = int(np.sum(SPAM >= threshold)), int(np.sum(GOOD >= threshold))
    return tp, len(SPAM) - tp, fp, len(GOOD) - fp


def auc():
    """Share of pairs (spam, good) in which the spam mail has the higher score."""
    return np.mean(SPAM[:, None] > GOOD)


def average_precision():
    """Mean precision at the scores of the spam mails."""
    return np.mean([confusion(t)[0] / (confusion(t)[0] + confusion(t)[2]) for t in SPAM])


def log_loss(spam, good):
    return -(np.log(spam).sum() + np.log(1 - good).sum()) / (len(spam) + len(good))


def precision(recall, fpr, prevalence):
    return prevalence * recall / (prevalence * recall + (1 - prevalence) * fpr)


def sharpen(p, k):
    """Multiply the log-odds by k: same order, more extreme probabilities for k > 1."""
    return p**k / (p**k + (1 - p) ** k)


def many_mails(rng, n=20_000):
    """True probabilities of being spam, and whether the mail is spam."""
    q = rng.beta(1.0, 1.0, n)
    return q, rng.random(n) < q


def figure_errors():
    fig, ax = plt.subplots(figsize=(8.4, 3.9))
    order = np.arange(10)
    for shift, (name, color) in zip((-0.2, 0.2), (("A", C.blue), ("B", C.orange))):
        e = np.abs(MINUTES - APPS[name])
        ax.bar(order + shift, e, width=0.38, color=color)
    ax.text(3.0, 25.7, "app A misses the late pizza by 24 minutes", color=C.blue, ha="center")
    ax.text(7.6, 9.6, "app B is wrong by 6 or 7 every time", color=C.orange, ha="center")
    ax.set_xticks(order, [f"{m}" for m in MINUTES])
    ax.set(xlabel="actual delivery time in minutes", ylabel="absolute error in minutes", ylim=(0, 28.5))
    ax.set_title("Which app is better?")
    ax.grid(axis="x", visible=False)
    save(fig, __file__, "errors")


def figure_threshold():
    fig, ax = plt.subplots(figsize=(8.6, 2.9))
    ax.axvspan(0.5, 1, color=C.light, alpha=0.4, lw=0)
    ax.axvline(0.5, color=C.ink, lw=1.4)
    for x, y, color, label in ((SPAM, 1, C.orange, "spam"), (GOOD, 0, C.blue, "good")):
        ax.plot(x, np.full(5, y), "o", color=color, ms=11)
        ax.text(-0.04, y, label, ha="right", va="center", color=color)
        for v in x:
            wrong = (v >= 0.5) != (y == 1)
            ax.text(v, y + 0.27, f"{v:.2f}", ha="center", fontsize=9.5, color=C.red if wrong else C.gray)
            if wrong:
                ax.plot(v, y, "o", ms=17, mfc="none", mec=C.red, mew=1.6)
    ax.text(0.51, 1.62, "marked as spam", color=C.gray)
    ax.text(0.49, 1.62, "delivered", ha="right", color=C.gray)
    ax.set(xlim=(0, 1), ylim=(-0.5, 1.95), yticks=[], xlabel="score of the filter")
    ax.spines["left"].set_visible(False)
    ax.grid(visible=False)
    ax.set_title("Threshold 0.5: three mails on the wrong side")
    save(fig, __file__, "threshold")


def figure_roc():
    thresholds = np.sort(np.concatenate([SPAM, GOOD, [2]]))[::-1]
    table = np.array([confusion(t) for t in thresholds])
    tpr, fpr = table[:, 0] / 5, table[:, 2] / 5
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.7))
    ax = axes[0]
    for i, g in enumerate(np.sort(GOOD)[::-1]):
        for j, s in enumerate(np.sort(SPAM)[::-1]):
            won = s > g
            ax.add_patch(
                plt.Rectangle(
                    (i / 5, j / 5), 0.2, 0.2, fc="#dcebfc" if won else "#fbe0e0", ec="white", lw=1.5
                )
            )
    ax.plot(fpr, tpr, color=C.blue, lw=2.6)
    ax.plot([0, 1], [0, 1], color=C.gray, ls="--", lw=1.2)
    k = list(thresholds).index(0.6)
    ax.plot(fpr[k], tpr[k], "o", color=C.ink)
    ax.annotate("threshold 0.5", (0.2, 0.6), (0.33, 0.47), arrowprops={"arrowstyle": "-", "color": C.ink})
    ax.text(0.98, 0.04, "20 of 25 pairs in the right order", ha="right", color=C.blue, fontsize=10)
    ax.set(xlabel="false positive rate (1 − specificity)", ylabel="recall", title="ROC curve")
    ax = axes[1]
    recalls = np.arange(1, 6) / 5
    precisions = [confusion(t)[0] / (confusion(t)[0] + confusion(t)[2]) for t in np.sort(SPAM)[::-1]]
    ax.bar(recalls - 0.1, precisions, width=0.2, color="#fde3d6", edgecolor="white", lw=1.5)
    ax.plot(recalls, precisions, "o", color=C.orange)
    for r, p in zip(recalls, precisions):
        ax.text(r - 0.1, p + 0.025, f"{p:.3g}", ha="center", fontsize=10, color=C.orange)
    ax.text(0.98, 0.04, "coloured area 0.835", ha="right", color=C.orange, fontsize=10)
    ax.axhline(0.5, color=C.gray, ls="--", lw=1.2)
    ax.text(0.02, 0.45, "share of spam: 0.5", color=C.gray, fontsize=10)
    ax.set(xlabel="recall", ylabel="precision", title="Precision-recall curve")
    for ax in axes:
        ax.set(xlim=(-0.02, 1.02), ylim=(0, 1.1))
        ax.grid(visible=False)
    fig.tight_layout()
    save(fig, __file__, "roc")


def figure_prevalence():
    cut = np.linspace(-4, 7, 1000)
    fpr, tpr = norm.sf(cut), norm.sf(cut - SHIFT)
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.4))
    axes[0].plot(fpr, tpr, color=C.blue)
    axes[0].plot([0, 1], [0, 1], color=C.gray, ls="--", lw=1.2)
    axes[0].plot(0.1, 0.9, "o", color=C.ink)
    axes[0].text(0.14, 0.86, "the same curve\nfor every mailbox", color=C.blue, va="top")
    axes[0].set(xlabel="false positive rate", ylabel="recall", title="ROC")
    for share, color, xy in (
        (0.5, C.blue, (0.5, 1.03)),
        (0.1, C.violet, (0.36, 0.77)),
        (0.01, C.orange, (0.4, 0.21)),
    ):
        axes[1].plot(tpr, precision(tpr, fpr, share), color=color)
        axes[1].plot(0.9, precision(0.9, 0.1, share), "o", color=C.ink)
        axes[1].text(*xy, f"{share:.0%} spam", color=color)
    axes[1].set(xlabel="recall", ylabel="precision", title="Precision and recall")
    for ax in axes:
        ax.set(xlim=(-0.02, 1.02), ylim=(0, 1.1))
    fig.tight_layout()
    save(fig, __file__, "prevalence")


def reliability(p, y, bins=10):
    index = np.minimum((p * bins).astype(int), bins - 1)
    x = [p[index == b].mean() for b in range(bins)]
    return np.array(x), np.array([y[index == b].mean() for b in range(bins)])


def figure_calibration(q, y):
    fig, ax = plt.subplots(figsize=(5.8, 5.2))
    ax.plot([0, 1], [0, 1], color=C.gray, ls="--", lw=1.2)
    for p, color, label, xy in (
        (q, C.blue, "calibrated", (0.32, 0.45)),
        (sharpen(q, 3), C.orange, "too sure of itself", (0.56, 0.45)),
    ):
        ax.plot(*reliability(p, y), "o-", color=color)
        ax.text(*xy, label, color=color, ha="right" if color == C.blue else "left")
    ax.set(xlabel="probability given by the filter", ylabel="share that was spam", xlim=(0, 1), ylim=(0, 1))
    ax.set_title("Same order, same AUC")
    save(fig, __file__, "calibration")


def main():
    use_style()
    for name, prediction in APPS.items():
        e = MINUTES - prediction
        print(name, "errors", e, "squares", (e**2).sum())
        print("  ", {k: round(float(v), 4) for k, v in regression_metrics(MINUTES, prediction).items()})
    for c in (27, 30):
        print("constant", c, {k: round(float(v), 4) for k, v in regression_metrics(MINUTES, c).items()})
    quiet = np.array([22, 25, 27, 24, 22])
    print("quiet evening, constant 30:", regression_metrics(quiet, 30))

    for t in (0.9, 0.8, 0.5, 0.2):
        tp, fn, fp, tn = confusion(t)
        print(f"threshold {t}: TP {tp} FN {fn} FP {fp} TN {tn}, recall {tp / 5}, precision {tp / (tp + fp):.3f}, "
              f"specificity {tn / 5}, accuracy {(tp + tn) / 10}, F1 {2 * tp / (2 * tp + fp + fn):.3f}, cost {9 * fp + fn}")  # fmt: skip
    print("AUC", auc(), "average precision", average_precision())
    print("log loss", log_loss(SPAM, GOOD), "Brier", (np.sum((1 - SPAM) ** 2) + np.sum(GOOD**2)) / 10)
    print("log loss of 0.5 for all:", log(2), " of a sure mistake 0.999:", -log(0.001))
    print("interval for the recall 3/5:", binomtest(3, 5).proportion_ci())

    print("AUC of the large example", norm.cdf(SHIFT / sqrt(2)))
    for share in (0.5, 0.1, 0.01):
        print(f"prevalence {share}: precision {precision(0.9, 0.1, share):.4f}")

    q, y = many_mails(np.random.default_rng(7))
    for k in (1, 3):
        p = np.clip(sharpen(q, k), 1e-12, 1 - 1e-12)
        x, share = reliability(p, y)
        print(f"sharpened {k}: log loss {-np.mean(np.where(y, np.log(p), np.log(1 - p))):.3f},"
              f" Brier {np.mean((p - y) ** 2):.3f}, last bin {x[-1]:.3f} {share[-1]:.3f}, first {x[0]:.3f} {share[0]:.3f}")  # fmt: skip

    figure_errors()
    figure_threshold()
    figure_roc()
    figure_prevalence()
    figure_calibration(q, y)


if __name__ == "__main__":
    main()
