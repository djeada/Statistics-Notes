"""Recalculate the numbers in notes/probability/total_probability.md."""

import unittest
from fractions import Fraction as F
from itertools import permutations, product
from statistics import mean

import numpy as np
from load import load

note = load("probability/total_probability")


class Commuters(unittest.TestCase):
    def test_count_days(self):
        # 10,000 days, counted one kind at a time.
        anna = {"dry": (6000, 300), "rain": (3000, 600), "snow": (1000, 500)}
        ben = {"dry": (9000, 540), "rain": (800, 200), "snow": (200, 120)}
        for person, days, quoted in [(note.ANNA, anna, F(14, 100)), (note.BEN, ben, F(86, 1000))]:
            for kind, (number, late) in days.items():
                self.assertEqual(person[kind], (F(number, 10_000), F(late, number)))
            self.assertEqual(F(sum(late for _, late in days.values()), 10_000), quoted)
            self.assertEqual(note.total(person), quoted)
        self.assertTrue(all(note.ANNA[k][1] < note.BEN[k][1] for k in anna))
        self.assertEqual(mean([5, 20, 50]), 25)
        self.assertAlmostEqual(np.dot([0.90, 0.08, 0.02], [0.05, 0.20, 0.50]), 0.071)
        self.assertAlmostEqual(np.dot([0.6, 0.3, 0.1], [2, 5, 20]), 4.7)
        self.assertAlmostEqual(500 / 1400, 0.36, 2)

    def test_partition_is_checked(self):
        with self.assertRaises(ValueError):
            note.total({"rain": (F(3, 10), F(1, 5))})


class FirstStep(unittest.TestCase):
    def test_second_ball(self):
        draws = list(permutations("rrrbbbbggggg", 2))
        self.assertEqual(F(sum(d[1] == "r" for d in draws), len(draws)), F(1, 4))
        after_red = [d for d in draws if d[0] == "r"]
        self.assertEqual(F(sum(d[1] == "r" for d in after_red), len(after_red)), F(2, 11))
        self.assertAlmostEqual(2 / 11, 0.18, 2)

    def test_craps_as_markov_chain(self):
        # Second route: follow the probabilities throw by throw until nothing is left in play.
        p = {s: sum(a + b == s for a, b in product(range(1, 7), repeat=2)) / 36 for s in range(2, 13)}
        points = {4: 1 / 3, 5: 2 / 5, 6: 5 / 11, 8: 5 / 11, 9: 2 / 5, 10: 1 / 3}
        won = p[7] + p[11]
        for point, quoted in points.items():
            playing, share = 1.0, 0.0
            for _ in range(400):
                share += playing * p[point]
                playing *= 1 - p[point] - p[7]
            self.assertAlmostEqual(share, quoted, 12)
            self.assertAlmostEqual(float(note.craps(point)), quoted, 12)
            won += p[point] * share
        self.assertAlmostEqual(won, 244 / 495, 12)
        self.assertAlmostEqual(won, 0.4929, 4)
        self.assertAlmostEqual(1 - 2 * won, 0.014, 3)
        table = [
            (8, F(1), 0.2222),
            (4, F(0), 0),
            (10, F(5, 11), 0.1263),
            (8, F(2, 5), 0.0889),
            (6, F(1, 3), 0.0556),
        ]
        self.assertEqual(sum(F(n, 36) * w for n, w, _ in table), F(244, 495))
        self.assertEqual(sum(n for n, _, _ in table), 36)
        for n, w, quoted in table:
            self.assertAlmostEqual(float(n * w / 36), quoted, 4)
        self.assertEqual(sum(note.TWO_DICE[s] * note.craps(s) for s in note.TWO_DICE), F(244, 495))


class Urns(unittest.TestCase):
    def test_eleven_urns(self):
        urns = [[1] * i + [0] * (10 - i) for i in range(11)]
        first = F(sum(map(sum, urns)), 110)
        twice = F(sum(a * b for u in urns for a in u for b in u), 11 * 100)
        self.assertEqual((first, twice, twice / first), (F(1, 2), F(35, 100), F(7, 10)))
        self.assertEqual((note.urns(10, 1), note.urns(10, 2)), (first, twice))

    def test_many_urns(self):
        for n in (1, 2, 7, 50):
            self.assertEqual(note.urns(n, 1), F(1, 2))
            self.assertEqual(note.urns(n, 2), F(2 * n + 1, 6 * n))
        self.assertAlmostEqual(float(note.urns(5000, 2)), 1 / 3, 4)


class Questions(unittest.TestCase):
    def test_alternating(self):
        direct = sum((25 / 36) ** k / 6 for k in range(300))
        self.assertAlmostEqual(direct, 6 / 11, 12)
        self.assertAlmostEqual(6 / 11, 0.545, 3)

    def test_first_six(self):
        self.assertAlmostEqual(sum(k * (5 / 6) ** (k - 1) / 6 for k in range(1, 500)), 6, 10)

    def test_coin_answers(self):
        self.assertAlmostEqual(0.5 * 0.24 + 0.5, 0.62)
        self.assertAlmostEqual((0.63 - 0.5) / 0.5 - 0.24, 0.02)

    def test_survey(self):
        self.assertAlmostEqual(np.average([60, 30], weights=[70, 30]), 51)
        self.assertAlmostEqual(np.average([60, 30], weights=[40, 60]), 42)


if __name__ == "__main__":
    unittest.main()
