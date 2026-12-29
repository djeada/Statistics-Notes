"""Recalculate the numbers in notes/probability/probability_tree.md."""

import unittest
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import comb

import numpy as np
from load import load

note = load("probability/probability_tree")


def nodes(tree):
    yield tree
    for _, _, subtree in tree:
        if subtree:
            yield from nodes(subtree)


class Marbles(unittest.TestCase):
    def test_two_draws_by_listing(self):
        draws = ["".join(d) for d in permutations("RRRRRRGGGG", 2)]
        self.assertEqual(len(draws), 90)
        counts = {p: draws.count(p) for p in ("RR", "RG", "GR", "GG")}
        self.assertEqual(counts, {"RR": 30, "RG": 24, "GR": 24, "GG": 12})
        tree = {"".join(names): 90 * p for names, p in note.paths(note.marbles(6, 4, 2))}
        self.assertEqual(tree, counts)
        self.assertEqual(F(48, 90), F(8, 15))
        self.assertAlmostEqual(8 / 15, 0.533, 3)
        self.assertEqual(sum(d[1] == "G" for d in draws) / 90, 0.4)
        self.assertEqual(F(24, 24 + 12), F(2, 3))
        self.assertEqual((90 * F(6, 10), 54 * F(4, 9)), (54, 24))

    def test_every_node_adds_up(self):
        for tree in (note.marbles(6, 4, 3), note.match(3)):
            for node in nodes(tree):
                self.assertEqual(sum(p for _, p, _ in node), 1)
            self.assertEqual(sum(p for _, p in note.paths(tree)), 1)

    def test_three_draws(self):
        marbles = "RRRRRRGGGG"
        draws = list(permutations(range(10), 3))
        for path in ("RRG", "RGR", "GRR"):
            hits = sum("".join(marbles[i] for i in d) == path for d in draws)
            self.assertEqual(F(hits, len(draws)), F(1, 6))
        handfuls = [sum(i < 6 for i in c) for c in combinations(range(10), 3)]
        self.assertEqual((handfuls.count(2), len(handfuls)), (60, 120))
        self.assertEqual(comb(6, 2) * comb(4, 1), 60)
        self.assertEqual(note.chance(note.marbles(6, 4, 3), lambda n: n.count("R") == 2), F(1, 2))


class Match(unittest.TestCase):
    def test_paths(self):
        p = {"".join(n): float(q) for n, q in note.paths(note.match(2))}
        quoted = {"AA": 0.36, "ABA": 0.144, "ABB": 0.096, "BAA": 0.144, "BAB": 0.096, "BB": 0.16}
        self.assertEqual(set(p), set(quoted))
        for path, value in quoted.items():
            self.assertAlmostEqual(p[path], value)
        self.assertAlmostEqual(sum(v for k, v in quoted.items() if len(k) == 3), 0.48)
        self.assertAlmostEqual(0.144 / 0.648, 0.222, 3)
        self.assertEqual(F(144, 648), F(2, 9))

    def test_longer_matches(self):
        # Second route: play all 2k - 1 sets anyway and ask for the majority.
        for needed, quoted in [(1, 0.6), (2, 0.648), (3, 0.683), (10, 0.814)]:
            n = 2 * needed - 1
            majority = sum(comb(n, k) * 0.6**k * 0.4 ** (n - k) for k in range(needed, n + 1))
            self.assertAlmostEqual(majority, quoted, 3)
            if needed <= 3:
                tree = note.match(needed)
                wins = note.chance(tree, lambda names, k=needed: names.count("A") == k)
                self.assertAlmostEqual(float(wins), majority)


class Flipped(unittest.TestCase):
    def test_same_paths(self):
        joint = {("ill", "+"): 19, ("ill", "-"): 1, ("healthy", "+"): 49, ("healthy", "-"): 931}
        self.assertEqual(sum(joint.values()), 1000)
        self.assertEqual((0.02 * 0.95, 0.98 * 0.05), (0.019, 0.049))
        self.assertAlmostEqual(19 / 68, 0.279, 3)
        self.assertAlmostEqual(49 / 68, 0.721, 3)
        self.assertAlmostEqual(1 / 932, 0.00107, 5)


class Deuce(unittest.TestCase):
    def test_states(self):
        # Second route: the absorbing chain deuce, advantage A, advantage B.
        moves = np.array([[0, 0.6, 0.4], [0.4, 0, 0], [0.6, 0, 0]])
        a_wins, points = np.linalg.solve(np.eye(3) - moves, np.c_[[0, 0.6, 0], [1, 1, 1]])[0]
        self.assertAlmostEqual(a_wins, 0.692, 3)
        self.assertAlmostEqual(a_wins, float(note.deuce()))
        self.assertAlmostEqual(points, 3.85, 2)
        self.assertAlmostEqual(0.6 * 0.4 + 0.4 * 0.6, 0.48)


class Rest(unittest.TestCase):
    def test_free_throws(self):
        points = {0: 0.3, 1: 0.7 * 0.3, 2: 0.7 * 0.7}
        self.assertAlmostEqual(sum(points.values()), 1)
        self.assertAlmostEqual(sum(k * p for k, p in points.items()), 1.19)
        self.assertEqual(max(points, key=points.get), 2)

    def test_coin_and_die_and_ten_tosses(self):
        self.assertEqual(len(list(product("HT", range(6)))), 12)
        self.assertEqual(2**10, 1024)
        self.assertEqual(len({t.count("H") for t in product("HT", repeat=10)}), 11)

    def test_doors(self):
        paths = {(1, 2): F(1, 6), (1, 3): F(1, 6), (2, 3): F(1, 3), (3, 2): F(1, 3)}
        self.assertEqual(sum(paths.values()), 1)
        self.assertEqual(paths[2, 3] / (paths[1, 3] + paths[2, 3]), F(2, 3))


if __name__ == "__main__":
    unittest.main()
