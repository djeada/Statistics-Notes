"""Recalculate the numbers quoted in the note on type I and type II errors."""

import math
import re
import unittest

import numpy as np
from load import ROOT, load
from scipy import stats
from statsmodels.stats.power import NormalIndPower, TTestIndPower

UNIT = "hypothesis_testing_and_confidence_intervals"
NOTE = (ROOT / "notes" / UNIT / "type_i_and_type_ii_errors.md").read_text()
note = load(f"{UNIT}/type_i_and_type_ii_errors")
Z = stats.norm()


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class SmallStudy(Quoted):
    def test_threshold_and_power(self):
        se = math.hypot(10 / math.sqrt(20), 10 / math.sqrt(20))
        self.quoted(se, "3.16")
        cut = Z.ppf(0.975) * se
        self.quoted(cut, "6.20")
        self.quoted((cut - 5) / se, "0.38")
        self.quoted(stats.norm.sf(cut, 5, se), "0.35")
        self.quoted(stats.norm.cdf(-cut, 5, se), "0.0002")
        exact = NormalIndPower().power(0.5, 20, 0.05)
        self.assertAlmostEqual(note.power(5, 20), exact)
        self.assertEqual(round(100 * exact), 35)

    def test_simulated_t_test(self):
        rng = np.random.default_rng(12)
        a, b = rng.normal(5, 10, (20_000, 20)), rng.normal(0, 10, (20_000, 20))
        found = np.mean(stats.ttest_ind(a, b, axis=1).pvalue <= 0.05)
        self.assertAlmostEqual(note.t_power(5, 20), found, delta=0.01)
        self.assertAlmostEqual(note.t_power(5, 20), TTestIndPower().power(0.5, 20, 0.05), places=6)

    def test_other_levels(self):
        for alpha, percent in ((0.10, 48), (0.05, 35), (0.01, 16)):
            self.assertIn(f"{percent}%", NOTE)
            self.assertEqual(round(100 * NormalIndPower().power(0.5, 20, alpha)), percent)

    def test_only_exaggerated_results_are_significant(self):
        self.assertGreater(6.198, 5)
        self.assertIn("average 8.3 mmHg", NOTE)
        for n, text in ((20, "8.3"), (63, "5.6")):
            x = np.random.default_rng(31).normal(5, 10 * math.sqrt(2 / n), 400_000)
            mean = x[x > 1.96 * 10 * math.sqrt(2 / n)].mean()
            self.quoted(mean, text)
            self.assertAlmostEqual(note.mean_if_significant(5, n), mean, delta=0.02)
        self.assertAlmostEqual(8.33 / 5, 5 / 3, delta=0.01)


class SampleSize(Quoted):
    def test_formula(self):
        self.quoted(Z.ppf(0.975), "1.960")
        self.quoted(Z.ppf(0.8), "0.842")
        self.quoted((Z.ppf(0.975) + Z.ppf(0.8)) ** 2, "7.85")
        self.quoted(note.sample_size(5), "62.8")
        self.quoted(TTestIndPower().solve_power(5 / 10, alpha=0.05, power=0.80), "63.77")
        self.assertEqual(note.t_sample_size(5), 64)
        self.assertEqual(16 * 10**2 / 5**2, 64)
        self.quoted(Z.ppf(0.975) * 10 * math.sqrt(2 / 63), "3.49")
        self.assertEqual(round(100 * NormalIndPower().power(0.5, 63, 0.05)), 80)

    def test_table(self):
        rows = re.findall(r"^\| ([\d.]+) \| (\d+) \| (\d+) \| (\d+) \|$", NOTE, re.MULTILINE)
        self.assertEqual(len(rows), 3)
        for delta, *sizes in rows:
            for goal, n in zip((0.80, 0.90, 0.95), map(int, sizes), strict=True):
                effect = float(delta) / 10
                # Smallest n with the wanted power, by trial.
                self.assertGreaterEqual(NormalIndPower().power(effect, n, 0.05), goal)
                self.assertLess(NormalIndPower().power(effect, n - 1, 0.05), goal)

    def test_other_designs(self):
        one_sided = NormalIndPower().solve_power(0.5, alpha=0.05, power=0.8, alternative="larger")
        self.assertEqual(math.ceil(one_sided), 50)
        self.assertEqual(math.ceil(note.sample_size(5) / 2), 32)
        self.assertEqual(round(100 * NormalIndPower().power(5 / 12, 63, 0.05)), 65)
        self.assertEqual(round(100 * note.power(5, 63, sigma=12)), 65)
        self.assertAlmostEqual(note.sample_size(5, sigma=5), note.sample_size(5) / 4)


class Looks(Quoted):
    def test_peeking(self):
        rate = note.peeking(20)
        # Second route: the exact chance for two looks, and a separate simulation with data.
        joint = stats.multivariate_normal(cov=[[1, math.sqrt(0.5)], [math.sqrt(0.5), 1]])
        c = Z.ppf(0.975)
        inside = joint.cdf([c, c]) - joint.cdf([-c, c]) - joint.cdf([c, -c]) + joint.cdf([-c, -c])
        self.assertAlmostEqual(rate[1], 1 - inside, delta=0.002)
        rng = np.random.default_rng(55)
        for looks, percent in ((5, 14), (10, 19), (20, 25)):
            self.assertIn(f"{percent}% for", NOTE)
            self.assertEqual(round(100 * rate[looks - 1]), percent)
            a, b = rng.normal(size=(2, 40_000, looks))
            size = np.arange(1, looks + 1)
            stat = (a.cumsum(axis=1) - b.cumsum(axis=1)) / np.sqrt(2 * size)
            self.assertAlmostEqual(np.mean(np.abs(stat).max(axis=1) > c), percent / 100, delta=0.01)
        self.quoted(1 - 0.95**10, "0.40")

    def test_power_after_the_study(self):
        self.assertAlmostEqual(note.power(1.96 * note.standard_error(20), 20), 0.5, places=3)


class Questions(Quoted):
    def test_both_drugs(self):
        variance = np.array([1, -1]) @ [[100, 60], [60, 100]] @ [1, -1]
        self.assertEqual(variance, 80)
        self.quoted((Z.ppf(0.975) + Z.ppf(0.8)) ** 2 * 80 / 25, "25.1")

        def t_power(n):
            shift, c = 5 / math.sqrt(80 / n), stats.t.ppf(0.975, n - 1)
            return stats.nct.sf(c, n - 1, shift)

        needed = next(n for n in range(5, 60) if t_power(n) >= 0.8)
        self.assertIn(needed, (28, 29))

    def test_clusters(self):
        covariance = np.full((10, 10), 0.05) + 0.95 * np.eye(10)
        factor = covariance.mean() / (1 / 10)
        self.quoted(factor, "1.45")
        self.assertEqual(round(factor * note.sample_size(5)), 91)
        self.assertEqual((math.ceil(62.8 / 10), math.ceil(91.05 / 10)), (7, 10))

    def test_strict_level(self):
        self.quoted(Z.ppf(0.9995), "3.291")
        shift = 5 / (10 * math.sqrt(0.1))
        self.quoted(shift, "1.581")
        self.quoted(shift - Z.ppf(0.9995), "-1.71")
        self.quoted(NormalIndPower().power(0.5, 20, 0.001), "0.044")


if __name__ == "__main__":
    unittest.main()
