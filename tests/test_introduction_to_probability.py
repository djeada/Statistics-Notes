"""Recalculate the numbers in notes/probability/introduction_to_probability.md."""

import unittest
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, factorial

import numpy as np
from load import load
from scipy.stats import multinomial

note = load("probability/introduction_to_probability")
DICE = list(product(range(1, 7), repeat=2))


def share(outcomes, event):
    return F(sum(map(event, outcomes)), len(outcomes))


class Dice(unittest.TestCase):
    def test_two_dice(self):
        counts = {s: sum(a + b == s for a, b in DICE) for s in range(2, 13)}
        self.assertEqual(list(counts.values()), [1, 2, 3, 4, 5, 6, 5, 4, 3, 2, 1])
        self.assertEqual(dict(note.sum_counts(2)), counts)
        self.assertEqual(sum(s * c for s, c in counts.items()), 252)
        self.assertEqual(share(DICE, lambda r: max(r) == 4), F(7, 36))

    def test_three_dice_by_generating_function(self):
        die = np.array([0, 1, 1, 1, 1, 1, 1])
        three = np.convolve(np.convolve(die, die), die)
        self.assertEqual((three[9], three[10], three.sum()), (25, 27, 216))
        self.assertEqual(sorted(note.ways(9).values()), [1, 3, 3, 6, 6, 6])
        self.assertEqual(sorted(note.ways(10).values()), [3, 3, 3, 6, 6, 6])
        self.assertAlmostEqual(25 / 216, 0.116, 3)
        self.assertEqual(F(27, 216), F(1, 8))

    def test_which_sum_leads(self):
        # Second route: sum the trinomial distribution of (9s, 10s, others) for a small n ...
        n, p = 40, [25 / 216, 27 / 216, 164 / 216]
        direct = sum(
            multinomial.pmf([i, j, n - i - j], n, p) for j in range(n + 1) for i in range(min(j, n - j + 1))
        )
        self.assertAlmostEqual(note.chance_ten_leads(n), direct, 10)
        # ... and simulate the quoted sizes.
        rng = np.random.default_rng(1)
        for size, quoted in [(1000, 0.71), (10_000, 0.97)]:
            nine, ten, _ = rng.multinomial(size, p, 200_000).T
            self.assertAlmostEqual(np.mean(ten > nine), note.chance_ten_leads(size), 2)
            self.assertAlmostEqual(note.chance_ten_leads(size), quoted, 2)

    def test_figure_long_run(self):
        sums = note.simulate()
        nines, tens = np.cumsum(sums[0] == 9), np.cumsum(sums[0] == 10)
        self.assertEqual((nines[199], tens[199]), (30, 21))
        last_wrong = np.flatnonzero(nines >= tens)[-1]
        self.assertTrue(600 < last_wrong < 650, last_wrong)
        self.assertAlmostEqual(nines[-1] / note.THROWS, 0.116, 2)
        self.assertAlmostEqual(tens[-1] / note.THROWS, 0.125, 2)
        n = np.arange(1, note.THROWS + 1)
        excess = np.cumsum(sums == 10, axis=1) - n / 8
        self.assertTrue(180 < np.abs(excess).max() < 220)
        for size, sd in [(1000, 10), (100_000, 100)]:
            self.assertAlmostEqual(np.sqrt(size * 7 / 64) / sd, 1, 1)


class Counting(unittest.TestCase):
    def test_cards(self):
        deck = list(product(range(1, 14), "cdhs"))
        self.assertEqual(share(deck, lambda c: c[1] == "h"), F(1, 4))
        self.assertEqual(share(deck, lambda c: c[0] > 10), F(3, 13))
        self.assertEqual(share(deck, lambda c: 2 <= c[0] < 5), F(3, 13))
        self.assertEqual(share(deck, lambda c: c[0] < 5), F(4, 13))

    def test_seats_books_and_repetition(self):
        self.assertEqual(len(list(permutations(range(4), 2))), 12)
        self.assertEqual(len(list(combinations(range(4), 2))), 6)
        self.assertEqual(len(list(permutations("abc"))), 6)
        self.assertEqual({"".join(p) for p in permutations("144")}, {"144", "414", "441"})
        self.assertEqual(len({p for p in permutations("STATIS")}), factorial(6) // 4)  # same rule, small word
        letters = [factorial("STATISTICS".count(c)) for c in "STIAC"]
        self.assertEqual(np.prod(letters), 72)
        self.assertEqual(factorial(10), 3_628_800)
        self.assertEqual(factorial(10) // 72, 50_400)

    def test_poker(self):
        self.assertEqual(comb(52, 5), 2_598_960)
        self.assertEqual(comb(48, 3), 17_296)
        # Second route: deal the cards one by one, two aces in any of the 10 pairs of places.
        ordered = 10 * F(4 * 3 * 48 * 47 * 46, 52 * 51 * 50 * 49 * 48)
        self.assertEqual(ordered, F(6 * 17_296, 2_598_960))
        self.assertAlmostEqual(float(ordered), 0.040, 3)

    def test_balls_in_cells(self):
        placements = list(product(range(3), repeat=3))
        self.assertEqual(len(placements), 27)
        self.assertEqual(share(placements, lambda p: len(set(p)) < 3), F(7, 9))
        self.assertEqual(share(placements, lambda p: 0 in p), F(19, 27))
        patterns = note.ball_arrangements()
        self.assertEqual(sorted(patterns.values()), [1] * 3 + [3] * 6 + [6])
        self.assertEqual(share(list(patterns), lambda p: max(p) >= 2), F(9, 10))
        self.assertEqual(share(list(patterns), lambda p: p[0] > 0), F(6, 10))

    def test_marbles_and_streak(self):
        pairs = list(combinations(["r", "b1", "b2"], 2))
        self.assertEqual(share(pairs, lambda p: "r" in p), F(2, 3))
        self.assertAlmostEqual(510 / 1010, 0.505, 3)


if __name__ == "__main__":
    unittest.main()
