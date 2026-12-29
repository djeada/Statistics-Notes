"""Recalculate the numbers quoted in the note on categorical data."""

import re
import unittest
from fractions import Fraction as F
from math import comb, exp, factorial, log, sqrt

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from scipy import stats
from statsmodels.stats.contingency_tables import Table2x2
from statsmodels.stats.contingency_tables import mcnemar as sm_mcnemar

UNIT = "hypothesis_testing_and_confidence_intervals"
NOTE = (ROOT / "notes" / UNIT / "analysis_of_categorical_data.md").read_text()
note = load(f"{UNIT}/analysis_of_categorical_data")
FERRY = np.array([[18, 42], [30, 30]])


class Quoted(unittest.TestCase):
    def quoted(self, value, text):
        """The note contains ``text``, and the value rounds to it."""
        self.assertIn(text, NOTE)
        number = text.replace("−", "-")
        digits = len(number.partition(".")[2])
        self.assertAlmostEqual(float(value), float(number), delta=0.501 * 10.0**-digits)


class Ferry(Quoted):
    def test_statistic(self):
        np.testing.assert_array_equal(note.FERRY, FERRY)
        expected = [[F(60 * 48, 120), F(60 * 72, 120)]] * 2
        self.assertEqual(expected[0], [24, 36])
        x2 = sum(
            F(int(o) - e) ** 2 / e
            for row, es in zip(FERRY, expected, strict=True)
            for o, e in zip(row, es, strict=True)
        )
        self.assertEqual(x2, 5)
        self.assertEqual(1 / (F(2, 24) + F(2, 36)), F(72, 10))
        self.quoted(F(60 * 4 * 6 * 60, 100 * 119), "7.26")
        self.assertAlmostEqual(stats.hypergeom.var(120, 48, 60), 60 * 0.24 * 60 / 119)

    def test_p_values(self):
        for ours, correction, text in ((0, False, "0.0253"), (0.5, True, "0.0404")):
            result = stats.chi2_contingency(FERRY, correction=correction)
            self.quoted(result.pvalue, text)
            np.testing.assert_allclose(note.chi_square(FERRY, ours), result[:2])
        self.quoted(5.5**2 / 7.2, "4.20")
        self.quoted(2 * stats.norm.sf(sqrt(5)), "0.025")
        pooled = sqrt(0.4 * 0.6 * 2 / 60)
        self.quoted(0.2 / pooled, "2.236")

    def test_shuffles(self):
        exact = sum(F(comb(48, a) * comb(72, 60 - a), comb(120, 60)) for a in range(49) if abs(a - 24) >= 6)
        self.quoted(100 * exact, "4.0")
        self.assertAlmostEqual(note.fisher(FERRY), float(exact))
        shuffled = np.mean(np.abs(note.shuffled_counts() - 24) >= 6)
        self.quoted(100 * shuffled, "4.0")

    def test_effect_sizes(self):
        table = Table2x2(FERRY)
        sizes = note.effect_sizes(FERRY)
        np.testing.assert_allclose(sizes["odds ratio"], [table.oddsratio, *table.oddsratio_confint()])
        np.testing.assert_allclose(sizes["risk ratio"], [table.riskratio, *table.riskratio_confint()])
        self.quoted(table.oddsratio, "0.43")
        for value, text in zip(table.oddsratio_confint(), ("0.20", "0.91"), strict=True):
            self.quoted(value, text)
        for value, text in zip(table.riskratio_confint(), ("0.38", "0.95"), strict=True):
            self.quoted(value, text)
        se = sqrt(0.21 / 60 + 0.25 / 60)
        self.quoted(se, "0.088")
        for value, text in ((-0.2 - 1.96 * se, "−0.37"), (-0.2 + 1.96 * se, "−0.03")):
            self.quoted(value, text)
        np.testing.assert_allclose(
            sizes["risk difference"][1:], [-0.2 - 1.96 * se, -0.2 + 1.96 * se], atol=1e-4
        )
        self.quoted(table.log_oddsratio_se, "0.382")
        self.quoted(log(3 / 7) - 1.96 * table.log_oddsratio_se, "-1.596")
        self.quoted(log(3 / 7) + 1.96 * table.log_oddsratio_se, "-0.098")
        self.assertEqual(stats.chi2_contingency(10 * FERRY, correction=False).statistic.round(9), 50)

    def test_log_odds_variance_by_simulation(self):
        p = np.random.default_rng(1).binomial(400, 0.3, 200_000) / 400
        self.assertAlmostEqual(np.var(np.log(p / (1 - p))) / (1 / 120 + 1 / 280), 1, delta=0.03)

    def test_risk_ratio_for_an_odds_ratio(self):
        for baseline in (0.01, 0.5, 0.9):
            odds = 3 / 7 * baseline / (1 - baseline)
            risk = odds / (1 + odds)
            self.assertAlmostEqual(note.risk_ratio_from_odds_ratio(3 / 7, baseline), risk / baseline)
        self.assertAlmostEqual(note.risk_ratio_from_odds_ratio(3 / 7, 0.5), 0.6)


class RealTables(Quoted):
    def test_beijing(self):
        row = sm.datasets.china_smoking.load_pandas().data.iloc[0]
        np.testing.assert_array_equal(note.BEIJING.ravel(), row.to_numpy())
        table = Table2x2(note.BEIJING)
        self.quoted(table.oddsratio, "2.20")
        self.assertAlmostEqual(Table2x2(note.BEIJING.T).oddsratio, table.oddsratio)
        for value, text in zip(table.oddsratio_confint(), ("1.34", "3.59"), strict=True):
            self.quoted(value, text)
        self.assertEqual(note.BEIJING.sum(axis=0).tolist(), [161, 161])
        self.assertEqual(round(100 * 126 / 226), 56)

    def test_marriage(self):
        data = sm.datasets.fair.load_pandas().data
        for rating in range(1, 6):
            affairs = data.affairs[data.rate_marriage == rating]
            self.assertEqual(note.MARRIAGE[rating - 1].tolist(), [sum(affairs == 0), sum(affairs > 0)])
        names = ("very poor", "poor", "fair", "good", "very good")
        for name, (no, yes) in zip(names, note.MARRIAGE, strict=True):
            self.assertIn(f"| {name} | {no:,} | {yes:,} | {100 * yes / (no + yes):.0f}% |", NOTE)
        x2, p, df, expected = stats.chi2_contingency(note.MARRIAGE)
        self.assertEqual((df, note.MARRIAGE.sum()), (4, 6366))
        self.quoted(x2, "718.8")
        self.quoted(stats.chi2.ppf(0.95, 4), "9.5")
        self.quoted(stats.contingency.association(note.MARRIAGE, method="cramer"), "0.34")
        self.quoted(stats.contingency.association(FERRY, method="cramer"), "0.20")
        np.testing.assert_allclose(note.chi_square(note.MARRIAGE), (x2, p))
        residual = (note.MARRIAGE - expected) / np.sqrt(expected)
        self.assertLess(np.abs(residual[3]).max(), 0.1)
        self.assertGreater(residual[:3, 1].min(), 7)
        self.assertLess(residual[4, 1], -12)


class Seats(Quoted):
    def test_goodness_of_fit(self):
        result = stats.chisquare([22, 10, 16])
        self.quoted(result.statistic, "4.5")
        self.quoted(result.pvalue, "0.105")
        self.quoted(exp(-4.5 / 2), "0.105")
        self.assertEqual(note.SEATS.tolist(), [22, 10, 16])


class SmallCounts(Quoted):
    def test_exact_test(self):
        ways = [comb(7, a) * comb(9, 8 - a) for a in range(8)]
        self.assertEqual((sum(ways), ways[1], ways[0]), (12870, 7 * 36, 9))
        self.assertEqual(ways, ways[::-1])
        self.quoted(F(ways[1], 12870), "0.0196")
        self.quoted(F(ways[0], 12870), "0.0007")
        self.quoted(F(2 * (ways[0] + ways[1]), 12870), "0.041")
        self.assertAlmostEqual(note.fisher(note.SMALL), stats.fisher_exact([[1, 7], [6, 2]])[1])
        x2, p, *_ = stats.chi2_contingency([[1, 7], [6, 2]], correction=False)
        self.quoted(x2, "6.35")
        self.quoted(p, "0.012")

    def test_false_alarm_rates(self):
        grid = np.linspace(0.01, 0.99, 99)
        rates = note.false_alarms(grid)
        self.quoted(100 * rates["chi-square"].max(), "7.7")
        self.quoted(100 * rates["Fisher"].max(), "2.1")
        np.testing.assert_allclose(rates["Yates"], rates["Fisher"])
        # Second route at p = 0.5: simulated tables, tested by scipy.
        counts = np.random.default_rng(4).binomial(8, 0.5, (20_000, 2))
        tables, times = np.unique(counts, axis=0, return_counts=True)
        rejected = {False: 0, True: 0}
        for (a, c), k in zip(tables, times, strict=True):
            if 0 < a + c < 16:
                table = [[a, 8 - a], [c, 8 - c]]
                rejected[False] += k * (stats.chi2_contingency(table, correction=False).pvalue <= 0.05)
                rejected[True] += k * (stats.fisher_exact(table)[1] <= 0.05)
        self.assertAlmostEqual(rejected[False] / 20_000, 0.077, delta=0.006)
        self.assertAlmostEqual(rejected[True] / 20_000, 0.021, delta=0.004)


class Questions(Quoted):
    def test_percentages(self):
        result = stats.chi2_contingency([[30, 70], [50, 50]], correction=False)
        self.quoted(result.statistic, "8.33")
        self.quoted(result.pvalue, "0.004")

    def test_two_crossings(self):
        table = np.array([[10, 8], [20, 22]])  # rows: ginger sick, well; columns: placebo sick, well
        self.assertEqual((table[0].sum(), table[:, 0].sum(), table.sum()), (18, 30, 60))
        result = sm_mcnemar(table, exact=False, correction=False)
        self.quoted(result.statistic, "5.14")
        self.quoted(result.pvalue, "0.023")
        self.quoted(sm_mcnemar(table, exact=True).pvalue, "0.036")
        np.testing.assert_allclose(note.mcnemar(20, 8), (result.statistic, result.pvalue))

    def test_suspicious_die(self):
        self.assertAlmostEqual(stats.chisquare([20, 20, 20, 20, 19, 21]).statistic, 0.1)

        def ways(counts):
            total = factorial(120)
            for k in counts:
                total //= factorial(k)
            return total

        # Only "all 20" and "one 19, one 21" are this close to the expectation.
        close = F(ways([20] * 6) + 30 * ways([19, 21, 20, 20, 20, 20]), 6**120)
        self.quoted(close, "0.0004")
        self.assertEqual(round(1 / close, -2), 2500)

    def test_every_table_row_has_equal_length(self):
        for block in re.findall(r"(?:^\|.*\|\n)+", NOTE, re.MULTILINE):
            self.assertEqual(len({line.count("|") for line in block.splitlines()}), 1)


if __name__ == "__main__":
    unittest.main()
