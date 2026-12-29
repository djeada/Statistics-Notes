"""Recalculate the numbers in notes/probability/conditional_probability.md."""

import unittest
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb, perm

import numpy as np
from load import load

note = load("probability/conditional_probability")
DICE = list(product(range(1, 7), repeat=2))


def p(event, outcomes):
    return F(sum(map(event, outcomes)), len(outcomes))


class DiceAndCards(unittest.TestCase):
    def test_hint(self):
        for total, before, reverse in [(8, F(5, 36), F(1, 5)), (7, F(6, 36), F(1, 6))]:
            both = p(lambda o, t=total: o[0] == 3 and sum(o) == t, DICE)
            plain = p(lambda o, t=total: sum(o) == t, DICE)
            self.assertEqual((both, plain), (F(1, 36), before))
            self.assertEqual(both / F(1, 6), F(1, 6))
            self.assertEqual(both / plain, reverse)
            self.assertEqual(note.given(lambda o, t=total: sum(o) == t, lambda o: o[0] == 3), F(1, 6))
            self.assertEqual(both == plain * F(1, 6), total == 7)
        self.assertLess(F(5, 36) * F(1, 6), F(1, 36))
        self.assertAlmostEqual(5 / 36, 0.139, 3)

    def test_two_cards(self):
        deck = list(product(range(1, 14), "cdhs"))
        draws = list(permutations(deck, 2))
        self.assertEqual(p(lambda d: d[0][1] == d[1][1] == "d", draws), F(1, 17))
        ace_king = p(lambda d: d[0][0] == 1 and d[1][0] == 13, draws)
        self.assertEqual(ace_king, F(4, 52) * F(4, 51))
        self.assertAlmostEqual(float(ace_king), 0.0060, 4)
        self.assertAlmostEqual(1 / 17, 0.059, 3)
        self.assertEqual(p(lambda c: c == (13, "h"), deck), F(4, 52) * F(13, 52))

    def test_four_and_even(self):
        self.assertEqual(p(lambda x: x == 4, [2, 4, 6]), F(1, 3))

    def test_sixes(self):
        rolls = list(product(range(1, 7), repeat=3))
        some = [r for r in rolls if 6 in r]
        self.assertEqual(p(lambda r: 6 in r, rolls), F(91, 216))
        self.assertAlmostEqual(91 / 216, 0.421, 3)
        self.assertEqual(p(lambda r: r[0] == 6, some), F(36, 91))
        self.assertAlmostEqual(36 / 91, 0.396, 3)
        self.assertEqual(p(lambda r: r == (6, 6, 6), some), F(1, 91))

    def test_pairwise_but_not_mutually(self):
        tosses = list(product("HT", repeat=2))
        events = [lambda t: t[0] == "H", lambda t: t[1] == "H", lambda t: t[0] == t[1]]
        for a, b in combinations(events, 2):
            self.assertEqual(p(lambda t, a=a, b=b: a(t) and b(t), tosses), F(1, 4))
        self.assertEqual([p(a, tosses) for a in events], [F(1, 2)] * 3)
        self.assertEqual(p(lambda t: all(a(t) for a in events), tosses), F(1, 4))


class Birthdays(unittest.TestCase):
    def test_table(self):
        quoted = {2: 0.3, 3: 0.8, 4: 1.6, 10: 11.7, 23: 50.7, 30: 70.6, 50: 97.0}
        for n, percent in quoted.items():
            direct = 1 - F(perm(365, n), 365**n)
            self.assertEqual(note.shared_birthday(n), direct)
            self.assertAlmostEqual(float(100 * direct), percent, 1)
        self.assertAlmostEqual(perm(365, 23) / 365**23, 0.493, 3)
        self.assertLess(note.shared_birthday(22), F(1, 2))
        self.assertGreater(note.shared_birthday(23), F(1, 2))

    def test_my_birthday(self):
        self.assertAlmostEqual(1 - (364 / 365) ** 22, 0.059, 3)
        self.assertLess(1 - (364 / 365) ** 252, 0.5)
        self.assertGreater(1 - (364 / 365) ** 253, 0.5)
        self.assertAlmostEqual(float(note.matches_mine(80)), 0.19, 2)
        self.assertEqual(comb(23, 2), 253)

    def test_uneven_birthdays_coincide_more(self):
        # P(all different) = n! times the elementary symmetric polynomial, by the usual recursion.
        weights = 1 + 0.1 * np.sin(2 * np.pi * np.arange(365) / 365)
        different = []
        for w in (np.ones(365) / 365, weights / weights.sum()):
            e = np.r_[1.0, np.zeros(23)]
            for q in w:
                e[1:] += q * e[:-1]
            different.append(e[23] * float(perm(23)))
        self.assertAlmostEqual(different[0], perm(365, 23) / 365**23, 10)
        self.assertLess(different[1], different[0])


class Coins(unittest.TestCase):
    def test_hidden_coin(self):
        cases = {
            (coin, a, b): F(1, 2) * (coin if a else 1 - coin) * (coin if b else 1 - coin)
            for coin in (F(1, 2), F(9, 10))
            for a, b in product([0, 1], repeat=2)
        }
        first = sum(q for (_, a, _), q in cases.items() if a)
        both = sum(q for (_, a, b), q in cases.items() if a and b)
        self.assertEqual((first, both), (F(7, 10), F(53, 100)))
        self.assertAlmostEqual(float(both / first), 0.757, 3)


class Doors(unittest.TestCase):
    def test_exact(self):
        self.assertEqual(note.switching_wins(note.monty_hall(True)), F(2, 3))
        self.assertEqual(note.switching_wins(note.monty_hall(False)), F(1, 2))
        for knows in (True, False):
            self.assertEqual(sum(note.monty_hall(knows).values()), 1)

    def test_simulation(self):
        rng = np.random.default_rng(5)
        car = rng.integers(1, 4, 300_000)
        blind = rng.integers(2, 4, car.size)
        knows = np.where(car == 1, blind, 5 - car)
        for opened, quoted in [(knows, 2 / 3), (blind, 1 / 2)]:
            seen = (opened == 3) & (car != 3)
            self.assertAlmostEqual(np.mean(car[seen] == 2), quoted, 2)
        self.assertAlmostEqual(np.mean(car[car != 3] == 2), 1 / 2, 2)


class Questions(unittest.TestCase):
    def test_two_children(self):
        families = list(product("BG", repeat=2))
        some = [f for f in families if "B" in f]
        self.assertEqual(p(lambda f: f == ("B", "B"), some), F(1, 3))
        met = [(f, child) for f in families for child in f]  # all eight are equally likely
        self.assertEqual(p(lambda m: m[0] == ("B", "B"), [m for m in met if m[1] == "B"]), F(1, 2))

    def test_divisibility(self):
        for n, counts, independent in [(100, (33, 14, 4), False), (105, (35, 15, 5), True)]:
            numbers = range(1, n + 1)
            by3, by7, by21 = (sum(k % d == 0 for k in numbers) for d in (3, 7, 21))
            self.assertEqual((by3, by7, by21), counts)
            self.assertEqual(F(by3, n) * F(by7, n) == F(by21, n), independent)
        self.assertAlmostEqual(0.33 * 0.14, 0.0462)

    def test_pumps(self):
        self.assertEqual(F(1, 100) * F(1, 10) / F(1, 100) ** 2, 10)


if __name__ == "__main__":
    unittest.main()
