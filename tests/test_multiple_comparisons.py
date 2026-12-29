"""Recalculate the numbers quoted in the note on multiple comparisons."""

import re
import unittest
from fractions import Fraction as F
from itertools import product

import numpy as np
from load import ROOT, load
from scipy import integrate, stats
from statsmodels.stats.multitest import multipletests

UNIT = "hypothesis_testing_and_confidence_intervals"
NOTE = (ROOT / "notes" / UNIT / "multiple_comparisons.md").read_text()
note = load(f"{UNIT}/multiple_comparisons")
P = np.array([0.001, 0.004, 0.006, 0.012, 0.026, 0.028, 0.041, 0.09, 0.35, 0.72])


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(float(value), float(text), delta=0.501 * 10.0**-digits)


class Supplement(Quoted):
    def test_data(self):
        np.testing.assert_array_equal(list(note.P_VALUES.values()), P)
        self.assertIn(f"p = [{', '.join(f'{x:g}' for x in P)}]", NOTE)
        rows = re.findall(r"^\| (\d+) \| ([a-z ]+) \| ([\d.]+) \|", NOTE, re.MULTILINE)
        self.assertEqual(len(rows), 10 + 4 + 4)
        for rank, name, p in rows:
            self.assertEqual(list(note.P_VALUES.items())[int(rank) - 1], (name, float(p)))

    def test_number_of_rejections(self):
        for method, function, count, mood in [
            ("bonferroni", note.bonferroni, 2, "0.41"),
            ("holm", note.holm, 3, "0.164"),
            ("fdr_bh", note.benjamini_hochberg, 6, "0.059"),
        ]:
            reject, adjusted, *_ = multipletests(P, 0.05, method)
            self.assertEqual(reject.sum(), count)
            np.testing.assert_array_equal(function(P), reject)
            self.quoted(adjusted[6], mood)
            self.assertIn(f"# {method} {count} {mood}", NOTE)
        self.assertEqual(np.sum(P <= 0.05), 7)
        self.assertEqual(multipletests(P, 0.05, "fdr_by")[0].sum(), 1)
        self.quoted(sum(F(1, j) for j in range(1, 11)), "2.93")

    def test_adjusted_p_values(self):
        for name, method in (("Bonferroni", "bonferroni"), ("Holm", "holm"), ("BH", "fdr_bh")):
            np.testing.assert_allclose(note.adjusted(P)[name], multipletests(P, 0.05, method)[1])

    def test_threshold_tables(self):
        for divisor, text in ((10, "0.0050"), (9, "0.0056"), (8, "0.0063"), (7, "0.0071")):
            self.assertIn(f"0.05/{divisor} = {text}", NOTE)
            self.quoted(F(5, 100 * divisor), text)
        for rank, text, below in ((4, "0.020", 1), (5, "0.025", 0), (6, "0.030", 1), (7, "0.035", 0)):
            self.quoted(rank * F(5, 1000), text)
            self.assertEqual(P[rank - 1] <= rank * 0.005, bool(below))

    def test_random_p_values_agree_with_statsmodels(self):
        rng = np.random.default_rng(3)
        for _ in range(40):
            p = np.sort(rng.uniform(size=8) ** 3)
            np.testing.assert_array_equal(note.holm(p), multipletests(p, 0.05, "holm")[0])
            np.testing.assert_array_equal(note.benjamini_hochberg(p), multipletests(p, 0.05, "fdr_bh")[0])


class ErrorRates(Quoted):
    def test_independent_tests(self):
        self.assertEqual(round(100 * stats.binom.sf(0, 10, 0.05)), 40)
        self.assertEqual(round(100 * stats.binom.sf(0, 20, 0.05)), 64)
        self.assertIn("40% with ten tests and 64% with twenty", NOTE)
        self.quoted(stats.binom.sf(0, 10, 0.005), "0.049")
        self.assertEqual(800 * F(1, 100), 8)

    def test_correlated_tests(self):
        self.assertIn("29% in a simulation", NOTE)
        # Second route: integrate over the shared part of the ten statistics.
        c = stats.norm.ppf(0.975)
        x = np.linspace(-8, 8, 4001)
        silent = stats.norm.cdf((c - np.sqrt(0.5) * x) / np.sqrt(0.5))
        silent -= stats.norm.cdf((-c - np.sqrt(0.5) * x) / np.sqrt(0.5))
        exact = 1 - integrate.trapezoid(silent**10 * stats.norm.pdf(x), x)
        self.assertEqual(round(100 * exact), 29)
        self.assertAlmostEqual(note.any_false_alarm(10, 0.5), exact, delta=0.01)

    def test_proof_of_the_false_discovery_rate(self):
        # Exact, on a grid: three independent p-values, two true null hypotheses, one p-value fixed.
        # With 60 equally likely values k/60 a level that is a multiple of 3/60 meets the grid exactly.
        alpha, total = F(6, 60), F(0)
        for a, b in product(range(1, 61), repeat=2):
            values = [(F(a, 60), True), (F(b, 60), True), (F(1, 1000), False)]
            values.sort()
            passed = [k for k in (1, 2, 3) if values[k - 1][0] <= k * alpha / 3]
            if passed:
                rejected = values[: max(passed)]
                total += F(sum(null for _, null in rejected), len(rejected))
        self.assertEqual(total / 3600, alpha * 2 / 3)


class Simulation(Quoted):
    @classmethod
    def setUpClass(cls):
        cls.result = note.simulate()

    def test_averages(self):
        expected = {
            "no correction": (45, 85), "Bonferroni": (0.05, 15), "Holm": (0.05, 15), "Benjamini-Hochberg": (2, 50)
        }  # fmt: skip
        for name, (false, true) in expected.items():
            found = [x.mean() for x in self.result[name]]
            self.assertAlmostEqual(found[0], false, delta=0.5 if false > 1 else 0.02)
            self.assertAlmostEqual(found[1], true, delta=0.6)
        self.assertEqual(round(900 * 0.05), 45)
        power = stats.norm.sf(1.96 - 3) + stats.norm.cdf(-1.96 - 3)
        self.assertEqual(round(100 * power), 85)

    def test_spread_of_the_false_share(self):
        false, true = self.result["Benjamini-Hochberg"]
        share = false / np.maximum(false + true, 1)
        self.assertAlmostEqual(share.mean(), 0.05 * 0.9, delta=0.004)
        self.assertEqual(round(100 * np.mean(share > 0.05)), 39)
        self.assertIn("In 39% of the simulated studies", NOTE)
        self.assertTrue(0.13 < share.max() < 0.18)

    def test_second_simulation(self):
        rng = np.random.default_rng(101)
        found = []
        for _ in range(200):
            z = rng.normal(size=1000)
            z[:100] += 3
            reject = multipletests(2 * stats.norm.sf(np.abs(z)), 0.05, "fdr_bh")[0]
            found.append((reject[100:].sum(), reject[:100].sum()))
        false, true = np.mean(found, axis=0)
        self.assertAlmostEqual(false, 2.4, delta=0.4)
        self.assertAlmostEqual(true, 50, delta=2)


class Questions(Quoted):
    def test_three_close_p_values(self):
        p = [0.047, 0.048, 0.049]
        counts = [multipletests(p, 0.05, m)[0].sum() for m in ("bonferroni", "holm", "fdr_bh")]
        self.assertEqual(counts, [0, 0, 3])
        self.quoted(0.05 / 3, "0.0167")
        self.quoted(F(1, 20) ** 3, "0.000125")

    def test_both_needed(self):
        self.quoted(F(8, 10) ** 2, "0.64")


if __name__ == "__main__":
    unittest.main()
