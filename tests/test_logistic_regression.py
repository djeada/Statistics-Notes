"""Recompute the numbers quoted in the note on logistic regression."""

import unittest
import warnings

import numpy as np
import statsmodels.api as sm
from load import load
from scipy.optimize import minimize
from scipy.special import expit, logit
from scipy.stats import chi2, norm

note = load("regression/logistic_regression")
HOURS = np.arange(1, 11)
EXAMS = np.array([0, 1, 2, 3, 0, 2, 3, 1, 4, 2])
PASSED = np.array([0, 0, 0, 1, 0, 1, 0, 1, 1, 1])


def close(actual, expected, digits):
    """Equal after rounding to so many decimals (one number of digits, or one per entry)."""
    error = np.abs(np.asarray(actual, float) - expected)
    np.testing.assert_array_less(error, 0.501 * 10.0 ** -np.asarray(digits, float))


def odds(p):
    return p / (1 - p)


class OnePredictor(unittest.TestCase):
    fit = sm.Logit(PASSED, sm.add_constant(HOURS)).fit(disp=False)

    def test_data(self):
        np.testing.assert_array_equal(note.HOURS, HOURS)
        np.testing.assert_array_equal(note.PASSED, PASSED)
        np.testing.assert_array_equal(note.EXAMS, EXAMS)
        np.testing.assert_array_equal(1 - PASSED[::-1], PASSED)  # the symmetry used in the note

    def test_straight_line(self):
        slope, intercept = np.polyfit(HOURS, PASSED, 1)
        close([intercept, slope], [-0.13, 0.115], [2, 3])
        close([intercept + slope, intercept + 10 * slope], [-0.02, 1.02], 2)

    def test_odds_table(self):
        p = np.array([0.1, 0.2, 0.5, 0.8, 0.9])
        close(odds(p), [0.11, 0.25, 1, 4, 9], 2)
        close(logit(p), [-2.20, -1.39, 0, 1.39, 2.20], 2)

    def test_fit(self):
        close(self.fit.params, [-3.722, 0.677], 3)
        close(self.fit.bse, [2.348, 0.398], 3)
        close([self.fit.llf, self.fit.llnull, 10 * np.log(0.5)], [-4.335, -6.931, -6.931], 3)
        path, covariance = note.newton(note.design(HOURS), PASSED)
        np.testing.assert_allclose(path[-1], self.fit.params, atol=1e-6)
        np.testing.assert_allclose(np.sqrt(np.diag(covariance)), self.fit.bse, atol=1e-5)
        close(path[1:6, 1], [0.461, 0.628, 0.674, 0.677, 0.677], 3)
        close([self.fit.params[1], -5.5 * self.fit.params[1]], [0.6767, -3.722], [4, 3])
        self.assertAlmostEqual(expit(self.fit.params @ [1, 5.5]), 0.5)

    def test_first_step(self):
        gradient = np.sum((HOURS - 5.5) * (PASSED - 0.5))
        curvature = np.sum((HOURS - 5.5) ** 2) * 0.25
        self.assertEqual((gradient, 4 + 6 + 8 + 9 + 10 - 5 * 5.5), (9.5, 9.5))
        close([np.sum((HOURS - 5.5) ** 2), curvature, gradient / curvature], [82.5, 20.6, 0.461], [1, 1, 3])

    def test_conditions(self):
        p = self.fit.predict()
        close([p.sum(), np.sum(HOURS * (PASSED - p))], [5, 0], 5)
        close([p[6], 1 / (1 + np.exp(-1.015)), self.fit.params @ [1, 7]], [0.73, 0.73, 1.015], [2, 2, 3])
        close(p[[4, 5, 8, 9]], [0.42, 0.58, 0.91, 0.95], 2)

    def test_brute_force(self):
        def minus(b):
            p = expit(b[0] + b[1] * HOURS)
            return -np.sum(np.log(np.where(PASSED == 1, p, 1 - p)))

        close(minimize(minus, [0, 0], method="Nelder-Mead").x, self.fit.params, 3)
        self.assertAlmostEqual(-minus(self.fit.params), self.fit.llf)

    def test_inference(self):
        close([self.fit.tvalues[1], self.fit.pvalues[1]], [1.70, 0.089], [2, 3])
        close(self.fit.conf_int()[1], [-0.10, 1.46], 2)
        p = self.fit.predict()
        curvature = np.sum((HOURS - 5.5) ** 2 * p * (1 - p))
        close([curvature, 1 / np.sqrt(curvature)], [6.32, 0.398], [2, 3])
        close([self.fit.llr, self.fit.llr_pvalue], [5.19, 0.023], [2, 3])
        close(chi2.ppf(0.95, 1) / 2, 1.92, 2)
        low, high = note.likelihood_interval()
        close([low, high, np.exp(low), np.exp(high)], [0.08, 1.81, 1.08, 6.1], [2, 2, 2, 1])
        for slope in (low, high):  # maximize over the intercept instead of using the symmetry
            best = sm.GLM(PASSED, np.ones(10), sm.families.Binomial(), offset=slope * HOURS).fit().llf
            self.assertAlmostEqual(2 * (self.fit.llf - best), chi2.ppf(0.95, 1), places=5)

    def test_odds_ratio(self):
        close(np.exp(self.fit.params[1]), 1.97, 2)
        p = self.fit.predict()
        np.testing.assert_allclose(odds(p[1:]) / odds(p[:-1]), np.exp(self.fit.params[1]))
        close(self.fit.params[1] / 4, 0.17, 2)
        after = note.after_odds_ratio(np.array([0.1, 0.5, 0.9, 0.01]), 2)
        close(after, [0.18, 0.67, 0.95, 0.0198], [2, 2, 2, 4])
        np.testing.assert_allclose(odds(after), 2 * odds(np.array([0.1, 0.5, 0.9, 0.01])))
        close(100 * (after[:3] - [0.1, 0.5, 0.9]), [8, 17, 5], 0)
        close(after[1] / 0.5, 1.33, 2)


class TwoPredictors(unittest.TestCase):
    def test_fit(self):
        fit = sm.Logit(PASSED, sm.add_constant(np.column_stack([HOURS, EXAMS]))).fit(disp=False)
        close(fit.params, [-4.530, 0.618, 0.613], 3)
        close(np.exp(fit.params[1:]), [1.86, 1.85], 2)
        close([fit.llf, fit.bse[2]], [-4.034, 0.84], [3, 2])
        statistic = 2 * (fit.llf - OnePredictor.fit.llf)
        close([statistic, chi2.sf(statistic, 1)], [0.60, 0.44], 2)
        close([-4.530 + 3.090 + 1.226, expit(fit.params @ [1, 5, 2])], [-0.214, 0.45], [3, 2])
        close([5 * 0.618, 2 * 0.613], [3.090, 1.226], 3)
        np.testing.assert_allclose(
            note.newton(note.design(HOURS, EXAMS), PASSED)[0][-1], fit.params, atol=1e-6
        )


class Failures(unittest.TestCase):
    def test_separation(self):
        values = [note.slope_likelihood(s, note.SEPARATED) for s in (0, 1, 2, 4, 8, 16, 32)]
        self.assertTrue(np.all(np.diff(values) > 0) and values[-1] < 0)
        self.assertGreater(values[-1], -1e-6)

    def test_sampling_by_outcome(self):
        rng = np.random.default_rng(13)
        x = rng.normal(size=600_000)
        y = rng.random(x.size) < expit(-4 + x)
        keep = y | (rng.random(x.size) < 0.05)
        fit = sm.Logit(y[keep].astype(float), sm.add_constant(x[keep])).fit(disp=False)
        np.testing.assert_allclose(fit.params, [-4 + np.log(20), 1], atol=0.05)


class Questions(unittest.TestCase):
    def test_course(self):
        after = note.after_odds_ratio(0.4, 3)
        close([odds(0.4), odds(after), after, after / 0.4], [0.667, 2, 0.6667, 1.67], [3, 6, 4, 2])
        close(100 * (after - 0.4), 27, 0)
        self.assertGreater(3 * 0.4, 1)

    def test_groups(self):
        self.assertAlmostEqual(odds(0.25) / odds(0.10), 3)
        self.assertAlmostEqual(odds(0.90) / odds(0.75), 3)
        before, after = (0.10 + 0.75) / 2, (0.25 + 0.90) / 2
        close([before, after, odds(after) / odds(before)], [0.425, 0.575, 1.83], [3, 3, 2])

    def test_added_predictor(self):
        """An uncorrelated predictor makes the coefficient of the other larger, not smaller."""
        x, z = np.meshgrid([0.0, 1.0], [0.0, 1.0])
        x, z = x.ravel(), z.ravel()
        p = np.array([0.10, 0.25, 0.75, 0.90])
        family = sm.families.Binomial()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # the four rates are fitted exactly, as intended
            both = sm.GLM(p, sm.add_constant(np.column_stack([x, z])), family).fit()
        alone = sm.GLM(p, sm.add_constant(x), family).fit()
        close([np.exp(both.params[1]), np.exp(alone.params[1])], [3, 1.83], 2)

    def test_rare_disease(self):
        close([1 / 999 / (1 + 1 / 999), np.log(999)], [0.001, 6.9], [6, 1])

    def test_huge_standard_error(self):
        close(2 * norm.sf(38 / 5900), 0.99, 2)


if __name__ == "__main__":
    unittest.main()
