"""Recalculate the numbers quoted in the note on confidence intervals."""

import unittest

import numpy as np
from load import ROOT, load
from scipy import integrate, optimize, stats
from statsmodels.stats.proportion import proportion_confint

UNIT = "hypothesis_testing_and_confidence_intervals"
NOTE = (ROOT / "notes" / UNIT / "confidence_intervals.md").read_text()
note = load(f"{UNIT}/confidence_intervals")
X = np.array([249.6, 246.2, 251.0, 248.2, 243.8, 250.3, 247.4, 251.6, 246.1, 249.8])


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(value, float(text), delta=0.501 * 10.0**-digits)


class Coffee(Quoted):
    def test_data(self):
        np.testing.assert_array_equal(note.BAGS, X)
        self.assertIn(", ".join(f"{x}" for x in X), NOTE)

    def test_interval(self):
        mean = sum(X) / 10
        s = np.sqrt(sum((x - mean) ** 2 for x in X) / 9)
        self.quoted(mean, "248.4")
        self.quoted(s, "2.502")
        self.quoted(s / 10**0.5, "0.791")
        fit = stats.ttest_1samp(X, 250)
        self.quoted(fit.statistic, "-2.02")
        self.quoted(fit.pvalue, "0.074")
        for level, z, t, low, high in [
            (0.90, "1.645", "1.833", "246.95", "249.85"),
            (0.95, "1.960", "2.262", "246.61", "250.19"),
            (0.99, "2.576", "3.250", "245.83", "250.97"),
        ]:
            interval = fit.confidence_interval(level)
            self.quoted(interval.low, low)
            self.quoted(interval.high, high)
            np.testing.assert_allclose(note.t_interval(X, level), interval)
            self.quoted(stats.norm.isf((1 - level) / 2), z)
            self.quoted(stats.t.isf((1 - level) / 2, 9), t)
        self.quoted(fit.confidence_interval().high - mean, "1.79")
        self.quoted(mean - 1.96 * s / 10**0.5, "246.85")
        self.quoted(mean + 1.96 * s / 10**0.5, "249.95")

    def test_six_bags_outside(self):
        low, high = stats.ttest_1samp(X, 0).confidence_interval()
        self.assertEqual(np.sum((X < low) | (X > high)), 6)

    def test_interval_is_the_set_of_values_not_rejected(self):
        ends = [optimize.brentq(lambda m: stats.ttest_1samp(X, m).pvalue - 0.05, *b)
                for b in ((240, 248.4), (248.4, 260))]  # fmt: skip
        np.testing.assert_allclose(ends, note.t_interval(X))
        self.assertGreater(stats.ttest_1samp(X, 247).pvalue, 0.05)
        self.assertAlmostEqual(note.p_value(X, 250), stats.ttest_1samp(X, 250).pvalue)

    def test_prediction(self):
        low, high = note.prediction_interval(X)
        self.quoted(low, "242.5")
        self.quoted(high, "254.3")
        self.quoted((high - low) / 2, "5.94")
        self.quoted(np.sqrt(1.1), "1.0488")
        # Simulated: the recipe contains the eleventh bag in 95% of the samples.
        rows = np.random.default_rng(0).normal(249, 2.5, (100_000, 11))
        first, new = rows[:, :10], rows[:, 10]
        arm = 2.262157 * first.std(axis=1, ddof=1) * np.sqrt(1.1)
        self.assertAlmostEqual(np.mean(np.abs(new - first.mean(axis=1)) < arm), 0.95, delta=0.003)

    def test_sigma(self):
        low, high = note.sigma_interval(X)
        self.quoted(low, "1.72")
        self.quoted(high, "4.57")
        self.assertAlmostEqual(stats.chi2.sf(9 * X.var(ddof=1) / low**2, 9), 0.025)
        self.assertAlmostEqual(stats.chi2.cdf(9 * X.var(ddof=1) / high**2, 9), 0.025)

    def test_planning(self):
        self.quoted((1.96 * 2.5 / 0.5) ** 2, "96.04")
        margins = [stats.t.ppf(0.975, n - 1) * 2.5 / n**0.5 for n in (98, 99)]
        self.assertTrue(margins[0] > 0.5 >= margins[1])
        self.assertEqual(note.bags_needed(0.5, 2.5), 99)


class Coverage(Quoted):
    def test_figure_with_100_samples(self):
        low, high = note.simulated_intervals()
        hits = np.sum((low < 249) & (high > 249))
        self.assertEqual(hits, 93)
        self.assertIn("93 of the 100", NOTE)
        self.quoted(100 * note.simulated_coverage(), "95.0")

    def test_normal_quantile_with_estimated_spread(self):
        for n, text in ((10, "91.8"), (30, "94.0")):
            t = integrate.quad(stats.t.pdf, -1.959964, 1.959964, args=(n - 1,))[0]
            self.quoted(100 * t, text)
            self.assertAlmostEqual(note.z_with_s_coverage(n), t, places=6)

    def test_skewed_population(self):
        for n, share in ((10, 0.90), (100, 0.94)):
            x = np.random.default_rng(99).exponential(5, (40_000, n))
            fits = stats.ttest_1samp(x, 5, axis=1)
            self.assertAlmostEqual(np.mean(fits.pvalue > 0.05), share, delta=0.006)
            self.assertAlmostEqual(note.skewed_coverage(n), share, delta=0.006)

    def test_wrong_scale(self):
        rng = np.random.default_rng(5)
        for n, percent in ((10, 79), (40, 31), (100, 2)):
            self.assertIn(f"{percent}%", NOTE)
            self.assertEqual(round(100 * note.biased_coverage(n)), percent)
            x = rng.normal(250, 2.5, (40_000, n))
            self.assertAlmostEqual(
                np.mean(stats.ttest_1samp(x, 249, axis=1).pvalue > 0.05), percent / 100, delta=0.01
            )
        self.quoted(0.95**20, "0.36")


class Proportions(Quoted):
    def test_poll(self):
        self.quoted(np.sqrt(0.6 * 0.4 / 1200), "0.0141")
        for method, ours, low, high in [
            ("normal", note.wald, "57.2", "62.8"),
            ("wilson", note.wilson, "57.2", "62.7"),
        ]:
            interval = proportion_confint(720, 1200, method=method)
            np.testing.assert_allclose(ours(720, 1200), interval)
            self.quoted(100 * interval[0], low)
            self.quoted(100 * interval[1], high)
        # Finite population correction for five million voters.
        self.assertGreater(np.sqrt((5e6 - 1200) / (5e6 - 1)), 0.9998)

    def test_no_leaks(self):
        self.quoted(3.8416 / 13.8416, "0.278")
        self.assertAlmostEqual(proportion_confint(0, 10, method="wilson")[1], note.wilson(0, 10)[1])
        self.quoted(100 * proportion_confint(0, 10, method="beta")[1], "30.8")
        self.assertEqual(note.wald(0, 10), (0, 0))

    def test_coverage_for_five_percent(self):
        for method, ours, percent in (("normal", note.wald, 87), ("wilson", note.wilson, 95)):
            total = 0
            for k in range(41):
                low, high = proportion_confint(k, 40, method=method)
                total += stats.binom.pmf(k, 40, 0.05) * (low <= 0.05 <= high)
            self.assertEqual(round(100 * total), percent)
            self.assertAlmostEqual(note.proportion_coverage(ours, 40, 0.05)[0], total)


class Questions(Quoted):
    def test_thermometer(self):
        t = stats.t.ppf(0.975, 29)
        self.quoted(t, "2.045")
        self.quoted(37 - t * 0.5 / 30**0.5, "36.81")
        self.quoted(37 + t * 0.5 / 30**0.5, "37.19")
        self.quoted(t * 0.5 * np.sqrt(31 / 30), "1.04")

    def test_overlapping_intervals(self):
        self.quoted(1 / 1.96, "0.51")
        self.quoted(np.hypot(1, 1) / 1.96, "0.72")
        self.quoted(np.hypot(1, 1), "1.41")

    def test_next_mean(self):
        self.quoted(1.96 / np.sqrt(2), "1.386")
        self.quoted(1 - 2 * stats.norm.sf(1.96 / np.sqrt(2)), "0.834")

    def test_two_uniform_numbers(self):
        a, b = np.random.default_rng(2).uniform(-0.5, 0.5, (2, 200_000))
        inside = (np.minimum(a, b) < 0) & (np.maximum(a, b) > 0)
        self.assertAlmostEqual(inside.mean(), 0.5, delta=0.005)
        self.assertTrue(inside[np.abs(a - b) > 0.5].all())


if __name__ == "__main__":
    unittest.main()
