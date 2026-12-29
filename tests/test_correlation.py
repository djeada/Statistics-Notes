"""Recompute the numbers quoted in the note on correlation."""

import unittest
from itertools import combinations, permutations

import numpy as np
from load import load
from scipy.stats import kendalltau, linregress, pearsonr, rankdata, spearmanr, t

note = load("joint_distributions_and_covariance/correlation")
X = np.array([14, 16, 18, 20, 22, 24, 26])
Y = np.array([20, 35, 30, 50, 45, 70, 65])


def three(x, y):
    return [f(x, y).statistic for f in (pearsonr, spearmanr, kendalltau)]


class SevenDays(unittest.TestCase):
    def check(self, actual, expected, digits=2):
        np.testing.assert_allclose(actual, expected, rtol=0, atol=0.501 * 10.0**-digits)

    def test_table(self):
        np.testing.assert_array_equal(note.TEMPERATURE, X)
        np.testing.assert_array_equal(note.SOLD, Y)
        self.assertEqual((X.mean(), Y.mean()), (20, 45))
        products = (X - 20) * (Y - 45)
        self.assertEqual(products.tolist(), [150, 40, 30, 0, 0, 100, 120])
        self.assertEqual((products.sum(), ((X - 20) ** 2).sum(), ((Y - 45) ** 2).sum()), (440, 112, 2000))

    def test_three_coefficients(self):
        self.check(three(X, Y), [0.930, 0.893, 0.714], 3)
        self.check([note.pearson(X, Y), note.spearman(X, Y)], [0.930, 0.893], 3)
        self.check(note.pearson(X, Y) ** 2, 0.864, 3)
        zx, zy = ((v - v.mean()) / v.std(ddof=1) for v in (X, Y))
        self.check(np.sum(zx * zy) / 6, 0.930, 3)

    def test_ranks(self):
        d = rankdata(X) - rankdata(Y)
        self.assertEqual(rankdata(Y).tolist(), [1, 3, 2, 5, 4, 7, 6])
        self.assertEqual(d.tolist(), [0, -1, 1, -1, 1, -1, 1])
        self.assertAlmostEqual(1 - 6 * np.sum(d**2) / (7 * 48), spearmanr(X, Y).statistic)
        self.assertEqual(np.sum((np.arange(1, 8) - 4) ** 2), 7 * 48 / 12)
        self.assertEqual(rankdata([10, 10, 30]).tolist(), [1.5, 1.5, 3])

    def test_pairs(self):
        wrong = [(Y[i], Y[j]) for i, j in combinations(range(7), 2) if Y[i] > Y[j]]
        self.assertEqual(wrong, [(35, 30), (50, 45), (70, 65)])
        self.assertEqual(note.pairs(X, Y), (18, 3))
        self.check(18 / 21, 0.86)
        self.check(2 / np.pi * np.arcsin(0.93), 0.76)

    def test_slope(self):
        self.check(linregress(X, Y).slope, 3.9, 1)
        self.assertAlmostEqual(linregress(X, Y).rvalue ** 2, note.pearson(X, Y) ** 2)

    def test_inference(self):
        self.check(note.test_of_zero(note.pearson(X, Y), 7), [5.64, 0.002], 2)
        self.check(pearsonr(X, Y).pvalue, 0.002, 3)
        self.check(linregress(X, Y).slope / linregress(X, Y).stderr, 5.64)
        self.check(pearsonr(X, Y).confidence_interval(0.95), [0.59, 0.99])
        self.check(note.fisher_interval(note.pearson(X, Y), 7), [0.59, 0.99])
        self.check(np.arctanh(note.pearson(X, Y)), 1.656, 3)
        all_orders = np.array([X @ np.array(p) for p in permutations(Y)])
        self.assertLess(np.mean(abs(all_orders - 7 * 20 * 45) >= 440), 0.01)

    def test_large_and_small_samples(self):
        self.check(note.test_of_zero(0.2, 400)[0], 4.07)
        self.check(note.test_of_zero(0.7, 5), [1.70, 0.19])
        self.check(2 * t.sf(0.7 * np.sqrt(3 / 0.51), 3), 0.19)
        self.check(note.fisher_interval(0.7, 5), [-0.48, 0.98])
        self.assertEqual((20 * 19 // 2, 190 * 0.05), (190, 9.5))


class Cases(unittest.TestCase):
    def check(self, actual, expected):
        np.testing.assert_allclose(actual, expected, rtol=0, atol=0.00501)

    def test_four_cases(self):
        self.check(three(X, note.TYPO), [0.66, 0.93, 0.81])
        self.check(three(X, note.DOUBLING), [0.88, 1, 1])
        self.check(three(X, np.log(note.DOUBLING)), [1, 1, 1])
        self.check(three(X, note.ARCH), [0, 0, 0])
        self.check(three(np.append(X, 28), np.append(Y, 5)), [0.21, 0.26, 0.29])

    def test_range(self):
        self.check(pearsonr(X[2:5], Y[2:5]).statistic, 0.72)

    def test_reversed_scale(self):
        self.check(three(1.8 * X + 32, 100 - Y), [-0.93, -0.89, -0.71])

    def test_same_r(self):
        summaries = []
        for _, x, y in note.four_sets():
            fit = linregress(x, y)
            summaries.append([x.mean(), y.mean(), np.std(x), np.std(y), fit.slope, fit.intercept, fit.rvalue])
        np.testing.assert_allclose(summaries, np.tile(summaries[0], (4, 1)))
        self.check(summaries[0][-1], 0.80)

    def test_shapes_of_the_four(self):
        _, curve, line, groups = note.four_sets()
        self.assertGreater(
            np.corrcoef(np.polyval(np.polyfit(*curve[1:], 2), curve[1]), curve[2])[0, 1], 0.999
        )
        keep = line[1] != 9
        self.assertAlmostEqual(pearsonr(line[1][keep], line[2][keep]).statistic, 1)
        for part in (slice(0, 5), slice(5, 10)):
            self.assertLess(pearsonr(groups[1][part], groups[2][part]).statistic, -0.9)

    def test_selection(self):
        a, b = np.random.default_rng(4).normal(size=(2, 100_000))
        admitted = a + b > 1
        self.assertLess(abs(np.corrcoef(a, b)[0, 1]), 0.02)
        self.assertLess(np.corrcoef(a[admitted], b[admitted])[0, 1], -0.3)


if __name__ == "__main__":
    unittest.main()
