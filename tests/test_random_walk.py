"""Recalculate the numbers in notes/time_series/random_walk.md."""

import unittest
from fractions import Fraction as F
from math import comb, log, sqrt

import numpy as np
import statsmodels.api as sm
from load import load
from scipy import stats
from statsmodels.stats.stattools import durbin_watson
from statsmodels.tsa.stattools import acf

note = load("time_series/random_walk")
MACRO = sm.datasets.macrodata.load_pandas().data


def walk_through(tosses, zero_allowed_until):
    """P(no tie after a given toss), by moving probabilities step by step instead of a formula."""
    p = {0: F(1)}
    for t in range(1, tosses + 1):
        new = {}
        for score, weight in p.items():
            for step in (1, -1):
                new[score + step] = new.get(score + step, 0) + weight / 2
        if t > zero_allowed_until:
            new.pop(0, None)
        p = new
    return sum(p.values())


class Game(unittest.TestCase):
    def test_ten_tosses(self):
        steps = [{"H": 1, "T": -1}[c] for c in "HHTHTTHHHT"]
        self.assertEqual(steps, note.FIRST_TEN)
        self.assertEqual(np.cumsum(steps).tolist(), [1, 2, 1, 2, 1, 0, 1, 2, 3, 2])

    def test_long_leads(self):
        p = note.last_tie()
        self.assertAlmostEqual(p.sum(), 1)
        for toss, quoted in ((50, 0.51), (20, 0.31), (0, 0.08)):
            exact = float(walk_through(100, toss))
            self.assertAlmostEqual(exact, quoted, 2)
            self.assertAlmostEqual(p[: toss // 2 + 1].sum(), exact)
        self.assertEqual(walk_through(100, 0), F(comb(100, 50), 2**100))
        self.assertAlmostEqual(comb(100, 50) / 2**100, 0.080, 3)
        self.assertEqual(int(np.argmin(p)), 25)  # the middle is the least likely moment

    def test_spread(self):
        self.assertEqual([sqrt(25), sqrt(100)], [5, 10])
        distance = sum(abs(2 * k - 100) * comb(100, k) for k in range(101)) / 2**100
        self.assertAlmostEqual(distance, 8, 1)
        self.assertEqual(round(sqrt(50)), 7)
        self.assertAlmostEqual(sqrt(10), 3.2, 1)
        x = note.games(200_000, 100, np.random.default_rng(3))
        self.assertAlmostEqual(np.corrcoef(x[:, 81], x[:, 100])[0, 1], 0.9, 2)
        self.assertAlmostEqual(x[:, 25].std(), 5, 1)

    def test_question_one(self):
        self.assertEqual((30 - 20, 30 + 50 / 2), (10, 55))


class Drift(unittest.TestCase):
    def test_product(self):
        level = MACRO["realgdp"]
        steps = 100 * np.log(level).diff().dropna()
        self.assertEqual(len(steps), 202)
        self.assertEqual((round(level.iloc[0]), round(level.iloc[-1])), (2710, 12990))
        self.assertAlmostEqual(steps.mean(), 0.776, 3)
        self.assertAlmostEqual(100 * log(12990 / 2710) / 202, 0.776, 3)
        self.assertAlmostEqual(steps.std(), 0.880, 3)
        self.assertAlmostEqual(steps.sem(), 0.062, 3)
        self.assertAlmostEqual(acf(steps, nlags=1)[1], 0.30, 2)
        self.assertEqual(round((2 * 0.880 / 0.776) ** 2), 5)
        self.assertEqual((MACRO["year"].iloc[0], MACRO["year"].iloc[-1]), (1959, 2009))

    def test_share(self):
        self.assertEqual(round((2 / 0.03) ** 2), 4444)
        self.assertEqual(round(4444 / 250), 18)

    def test_forecast_from_1990(self):
        level = 100 * np.log(MACRO["realgdp"])
        date = MACRO["year"] + (MACRO["quarter"] - 1) / 4
        past = level[date <= 1990].diff().dropna()
        later = level[date > 1990]
        h = np.arange(1, len(later) + 1)
        middle = level[date == 1990].item() + past.mean() * h
        z = (later - middle) / (past.std() * np.sqrt(h))
        self.assertTrue((z < 0).all())
        outside = MACRO["year"][z.index[z.abs() > 1.96]]
        self.assertEqual(set(outside), {1991, 2009})

    def test_unemployment(self):
        self.assertAlmostEqual(acf(MACRO["unemp"].diff().dropna(), nlags=1)[1], 0.65, 2)

    def test_two_quarters(self):
        cov = np.array([[1, 0.3], [0.3, 1]])
        self.assertAlmostEqual(cov.sum(), 2 * 1.30)


class SpuriousRegression(unittest.TestCase):
    def test_table(self):
        """Other random numbers than in the script; tolerance about three standard errors."""
        quoted = {25: (41, 8, 53), 100: (40, 8, 76), 400: (40, 7, 88)}
        for n, (half, high, significant) in quoted.items():
            rng = np.random.default_rng(1000 + n)
            r, dr = [], []
            for _ in range(5000):
                a, b = rng.normal(size=(2, n))
                r.append(np.corrcoef(a.cumsum(), b.cumsum())[0, 1])
                dr.append(np.corrcoef(a, b)[0, 1])
            r, dr = np.array(r), np.array(dr)
            limit = stats.t.ppf(0.975, n - 2)
            for value, expected, tolerance in (
                (np.mean(abs(r) > 0.5), half, 2.6),
                (np.mean(abs(r) > 0.8), high, 1.7),
                (np.mean(abs(note.t_values(r, n)) > limit), significant, 2.6),
                (np.mean(abs(note.t_values(dr, n)) > limit), 5, 1.2),
            ):
                self.assertAlmostEqual(100 * value, expected, delta=tolerance)
            walks, steps, _ = note.pairs(n)
            self.assertEqual(round(100 * np.mean(abs(walks) > 0.5)), half)
            self.assertEqual(round(100 * np.mean(abs(walks) > 0.8)), high)
            self.assertEqual(round(100 * np.mean(abs(note.t_values(walks, n)) > limit)), significant)
            self.assertAlmostEqual(100 * np.mean(abs(note.t_values(steps, n)) > limit), 5, delta=0.6)
            self.assertAlmostEqual(walks.std(), 0.49, 1)

    def test_example_pair(self):
        x, y = note.example_pair()
        fit = sm.OLS(y, sm.add_constant(x)).fit()
        self.assertAlmostEqual(sqrt(fit.rsquared), 0.91, 2)
        self.assertEqual(round(fit.tvalues[1]), 22)
        self.assertLess(abs(np.corrcoef(np.diff(x), np.diff(y))[0, 1]), 0.02)
        by_hand = note.durbin_watson(x[None], y[None])[0]
        self.assertAlmostEqual(by_hand, durbin_watson(fit.resid))

    def test_durbin_watson(self):
        self.assertAlmostEqual(np.median(note.pairs(100)[2]), 0.15, 2)

    def test_printed_code(self):
        rng = np.random.default_rng(7)
        walks = rng.normal(size=(10_000, 2, 100)).cumsum(axis=2)
        r = np.array([np.corrcoef(pair)[0, 1] for pair in walks])
        r_steps = np.array([np.corrcoef(np.diff(pair))[0, 1] for pair in walks])
        self.assertEqual(f"{np.mean(abs(r) > 0.5):.0%} {np.mean(abs(r_steps) > 0.5):.0%}", "39% 0%")

    def test_product_and_co2(self):
        a, b = note.gdp_and_co2()
        self.assertEqual(len(a), 43)
        self.assertAlmostEqual(np.corrcoef(a, b)[0, 1], 0.994, 3)
        r, p = stats.pearsonr(np.diff(np.log(a)), np.diff(b))
        self.assertAlmostEqual(r, 0.11, 2)
        self.assertGreater(p, 0.4)
        self.assertAlmostEqual(np.corrcoef(a[1:] / a[:-1], np.diff(b))[0, 1], 0.11, 1)


if __name__ == "__main__":
    unittest.main()
