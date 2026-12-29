"""Recalculate the numbers in notes/probability/bayes_theorem.md."""

import unittest
from fractions import Fraction as F
from itertools import product

import numpy as np
from load import load

note = load("probability/bayes_theorem")


def by_counting(prior, if_ill, if_healthy):
    """The posterior from a joint table instead of the odds form."""
    ill, healthy = prior * if_ill, (1 - prior) * if_healthy
    return ill / (ill + healthy)


class OneTest(unittest.TestCase):
    def test_thousand_people(self):
        self.assertEqual(note.table(1000), (19, 1, 49, 931))
        self.assertEqual(F(19, 68), by_counting(F(2, 100), F(95, 100), F(5, 100)))
        self.assertEqual(note.posterior(F(2, 100), F(95, 100), F(5, 100)), F(19, 68))
        self.assertAlmostEqual(19 / 68, 0.279, 3)
        self.assertAlmostEqual(1 / 932, 0.001, 3)
        self.assertEqual(by_counting(F(2, 100), F(5, 100), F(95, 100)), F(1, 932))
        self.assertEqual(F(95, 100) * F(2, 100) + F(5, 100) * F(98, 100), F(68, 1000))

    def test_symptoms(self):
        after = by_counting(F(1, 5), F(95, 100), F(5, 100))
        self.assertEqual(after, F(19, 23))
        self.assertAlmostEqual(float(after), 0.826, 3)

    def test_anna(self):
        products = [60 * 5, 30 * 20, 10 * 50]
        self.assertEqual([x / 10_000 for x in products], [0.03, 0.06, 0.05])
        self.assertEqual([round(100 * x / sum(products)) for x in products], [21, 43, 36])


class SeveralTests(unittest.TestCase):
    def test_independent(self):
        both = by_counting(F(2, 100), F(95, 100) ** 2, F(5, 100) ** 2)
        self.assertEqual(both, F(361, 410))
        self.assertEqual(by_counting(F(19, 68), F(95, 100), F(5, 100)), both)
        self.assertAlmostEqual(float(both), 0.880, 3)
        self.assertAlmostEqual(float(by_counting(both, F(95, 100), F(5, 100))), 0.993, 3)
        self.assertEqual(by_counting(F(19, 68), F(5, 100), F(95, 100)), F(2, 100))

    def test_lasting_errors_by_listing(self):
        """Enumerate all kinds of people: ill or not, lasting error or not, error in test 1 and 2."""
        for share, quoted, again in [
            (F(0), 0.88, 0.30),
            (F(1, 5), 0.62, None),
            (F(4, 5), 0.32, 0.85),
            (F(1), 0.28, 1),
        ]:
            lasting = share * F(5, 100)
            chance = (F(5, 100) - lasting) / (1 - lasting)
            weight = {}
            for ill, stuck, e1, e2 in product([0, 1], repeat=4):
                p = F(2, 100) if ill else F(98, 100)
                p *= lasting if stuck else 1 - lasting
                for e in (e1, e2):
                    p *= e if stuck else (chance if e else 1 - chance)
                key = (ill, ill ^ e1, ill ^ e2)
                weight[key] = weight.get(key, 0) + p
            self.assertEqual(sum(weight.values()), 1)
            positive = weight[1, 1, 1] + weight[0, 1, 1]
            self.assertEqual(weight[1, 1, 1] / positive, note.after_two(share))
            self.assertAlmostEqual(float(weight[1, 1, 1] / positive), quoted, 2)
            first = positive + weight[1, 1, 0] + weight[0, 1, 0]
            self.assertEqual(first, F(68, 1000))  # the test as a whole is as good as before
            if again is not None:
                self.assertAlmostEqual(float(positive / first), again, 2)

    def test_ten_thousand_people(self):
        self.assertEqual(9800 * F(4, 100), 392)
        self.assertEqual(9800 * F(5, 100) - 392, 98)
        chance = F(1, 100) / F(96, 100)
        self.assertEqual(round(392 + 98 * chance), 393)
        self.assertEqual(round(190 * (1 - chance)), 188)
        self.assertAlmostEqual(188 / (188 + 393), 0.32, 2)
        self.assertAlmostEqual(0.95 * 19 + 0.05 * 49, 20.5)

    def test_simulation(self):
        rng = np.random.default_rng(11)
        n = 2_000_000
        ill = rng.random(n) < 0.02
        stuck = rng.random(n) < 0.04
        errors = stuck | (rng.random((2, n)) < 1 / 96)
        both = np.all(ill ^ errors, axis=0)
        self.assertAlmostEqual(ill[both].mean(), 0.3236, 2)


class Questions(unittest.TestCase):
    def test_bse(self):
        self.assertEqual(by_counting(F(2, 100), F(7, 10), F(1, 10)), F(125, 1000))
        self.assertEqual(by_counting(F(125, 1000), F(7, 10), F(1, 10)), F(1, 2))
        self.assertEqual(by_counting(F(5, 100), F(95, 100), F(5, 100)), F(1, 2))

    def test_trace(self):
        guilty = by_counting(F(1, 50_001), F(1), F(1, 10_000))
        self.assertEqual(guilty, F(1, 6))
        self.assertAlmostEqual(float(1 - guilty), 0.83, 2)

    def test_scanner(self):
        self.assertEqual(F(99, 100) / F(1, 1000), 990)
        self.assertAlmostEqual(float(by_counting(F(1, 10**6), F(99, 100), F(1, 1000))), 0.001, 4)

    def test_prior_is_mean_of_posteriors(self):
        self.assertEqual(F(68, 1000) * F(19, 68) + F(932, 1000) * F(1, 932), F(2, 100))


if __name__ == "__main__":
    unittest.main()
