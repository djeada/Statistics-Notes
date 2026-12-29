"""Recalculate the numbers quoted in the note on hypothesis testing."""

import re
import unittest
from fractions import Fraction as F
from itertools import product

import numpy as np
from load import ROOT, load
from scipy import stats

UNIT = "hypothesis_testing_and_confidence_intervals"
NOTE = (ROOT / "notes" / UNIT / "hypothesis_testing.md").read_text()
note = load(f"{UNIT}/hypothesis_testing")
OLD = np.array([5.1, 6.8, 4.4, 7.2, 5.9, 6.3, 4.9, 7.8])
NEW = np.array([5.5, 6.9, 4.9, 7.1, 6.2, 6.9, 4.9, 8.0])
D = NEW - OLD


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class Fields(Quoted):
    def test_table(self):
        rows = {}
        for name in ("Old fertilizer", "New fertilizer", "Difference"):
            line = re.search(rf"\| {name} \|(.*)\|", NOTE).group(1)
            rows[name] = np.array([float(x.replace("−", "-")) for x in line.split("|")])
        for row, x in zip(rows.values(), (OLD, NEW, D), strict=True):
            np.testing.assert_allclose(row, [*x, x.mean()], atol=1e-9)
        np.testing.assert_array_equal(note.OLD, OLD)
        np.testing.assert_array_equal(note.NEW, NEW)

    def test_paired_t_test(self):
        exact = [F(x).limit_denominator(10) for x in D]
        squares = sum((x - F(1, 4)) ** 2 for x in exact)
        self.assertEqual(squares, F(42, 100))
        se = (squares / 7 / 8) ** F(1, 2)
        self.quoted((squares / 7) ** F(1, 2), "0.245")
        self.quoted(se, "0.0866")
        self.quoted(0.25 / se, "2.89")
        fit = stats.ttest_rel(NEW, OLD)
        self.quoted(fit.statistic, "2.887")
        self.quoted(fit.pvalue, "0.0234")
        self.quoted(fit.pvalue, "0.023")
        self.quoted(stats.ttest_rel(NEW, OLD, alternative="greater").pvalue, "0.012")
        self.quoted(stats.t.ppf(0.975, 7), "2.365")
        interval = fit.confidence_interval()
        for text in ("0.045", "0.05"):
            self.quoted(interval.low, text)
        for text in ("0.455", "0.45"):
            self.quoted(interval.high, text)
        self.quoted((interval.high - interval.low) / 2, "0.205")
        t, p, ends = note.one_sample_t(D)
        np.testing.assert_allclose([t, p, *ends], [fit.statistic, fit.pvalue, *interval])

    def test_coin_patterns(self):
        exact = [F(x).limit_denominator(10) for x in D]
        sums = [sum(s * x for s, x in zip(signs, exact, strict=True)) for signs in product((1, -1), repeat=8)]
        self.assertEqual((len(sums), sum(abs(s) >= 2 for s in sums)), (256, 12))
        self.quoted(12 / 256, "0.047")
        self.assertEqual(np.sum(np.abs(note.flipped_t(D)) >= 2.8867), 12)

    def test_as_independent_groups(self):
        fit = stats.ttest_ind(NEW, OLD, equal_var=False)
        self.quoted(fit.statistic, "0.43")
        self.quoted(fit.pvalue, "0.67")
        self.quoted(OLD.std(ddof=1), "1.194")
        self.quoted(NEW.std(ddof=1), "1.122")
        se = np.sqrt((OLD.var(ddof=1) + NEW.var(ddof=1)) / 8)
        self.quoted(se, "0.579")
        self.assertTrue(6.5 < se / 0.0866 < 7)
        self.quoted(np.corrcoef(OLD, NEW)[0, 1], "0.98")
        covariance = np.cov(OLD, NEW)
        self.assertAlmostEqual(np.trace(covariance) - 2 * covariance[0, 1], D.var(ddof=1))
        np.testing.assert_allclose(note.welch(NEW, OLD)[:2], [fit.statistic, fit.pvalue])

    def test_effect_sizes(self):
        pooled = np.sqrt((OLD.var(ddof=1) + NEW.var(ddof=1)) / 2)
        self.quoted(pooled, "1.16")
        self.quoted(0.25 / pooled, "0.22")
        self.quoted(0.25 / D.std(ddof=1), "1.02")
        self.assertAlmostEqual(note.pooled_sd(NEW, OLD), pooled)

    def test_thousand_fields(self):
        t = 0.02 / (D.std(ddof=1) / np.sqrt(1000))
        self.quoted(t, "2.58")
        self.quoted(2 * stats.t.sf(t, 999), "0.010")


class Simulation(Quoted):
    def test_pooled_and_welch(self):
        self.assertIn("up to 29%", NOTE)
        rng = np.random.default_rng(77)
        for ratio, pooled in ((0.25, 0.00), (1, 0.05), (4, 0.29)):
            a, b = rng.normal(0, ratio, (20_000, 10)), rng.normal(0, 1, (20_000, 40))
            va, vb = a.var(axis=1, ddof=1), b.var(axis=1, ddof=1)
            t = (a.mean(axis=1) - b.mean(axis=1)) / np.sqrt((9 * va + 39 * vb) / 48 * (1 / 10 + 1 / 40))
            self.assertAlmostEqual(np.mean(np.abs(t) > stats.t.ppf(0.975, 48)), pooled, delta=0.01)
            self.assertAlmostEqual(note.false_alarms(ratio, True), pooled, delta=0.01)
            self.assertAlmostEqual(note.false_alarms(ratio, False), 0.05, delta=0.006)


class Questions(Quoted):
    def test_plots(self):
        t = 0.1 / 0.06
        self.quoted(t, "1.67")
        self.quoted(stats.t.sf(t, 24), "0.054")
        arm = stats.t.ppf(0.975, 24)
        self.quoted(arm, "2.064")
        self.quoted(0.1 - arm * 0.06, "-0.02")
        self.quoted(0.1 + arm * 0.06, "0.22")

    def test_marbles(self):
        self.quoted(F(11, 1024), "0.011")
        self.assertAlmostEqual(stats.binom.sf(8, 10, 0.5), 11 / 1024)


if __name__ == "__main__":
    unittest.main()
