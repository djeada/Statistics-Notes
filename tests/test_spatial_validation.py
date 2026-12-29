"""Recalculate the numbers quoted in the note on spatial validation."""

import unittest
from math import exp, log, sqrt

import numpy as np
from load import ROOT, load
from scipy import integrate, optimize
from scipy.spatial.distance import cdist

NOTE = (ROOT / "notes/spatial_statistics/spatial_validation.md").read_text()
note = load("spatial_statistics/spatial_validation")
S, Z = note.SITES, note.VALUES
D = cdist(S, S)
COV = 2.8 * np.exp(-D / 1.5) + 0.2 * np.eye(60)  # of the readings
RANGE = 1.5 * log(20)


def gamma(h):
    return 0.2 + 2.8 * (1 - exp(-h / 1.5))


def predict(train, cross):
    """Ordinary kriging weights from the projected inverse, and the error variance of a new reading."""
    inverse = np.linalg.inv(COV[np.ix_(train, train)])
    one = inverse.sum(axis=0)
    w = inverse @ cross + np.outer(one, 1 - one @ cross) / one.sum()
    return w, 3 - 2 * np.sum(w * cross, axis=0) + np.sum(w * (COV[np.ix_(train, train)] @ w), axis=0)


def validate(folds, buffer=0.0):
    """Expected RMSE, RMSE of our samples, median distance, training size; folds are lists of test samples."""
    error, variance, distance, size = [], [], [], []
    for test in folds:
        train = [i for i in range(60) if i not in test and min(D[i][t] for t in test) > buffer]
        w, v = predict(train, COV[np.ix_(train, test)])
        error += list(Z[test] - Z[train] @ w)
        variance += list(v)
        distance += [min(D[t][i] for i in train) for t in test]
        size.append(len(train))
    return sqrt(np.mean(variance)), sqrt(np.mean(np.square(error))), 100 * np.median(distance), np.mean(size)


def tiles(width, height):
    groups = {}
    for i, (x, y) in enumerate(S):
        groups.setdefault((min(x, 9.999) // width, min(y, 7.999) // height), []).append(i)
    return list(groups.values())


class Quoted(unittest.TestCase):
    def quoted(self, value, text, where=None):
        """The note contains the sentence, and the value rounds to the number in it."""
        self.assertIn(where or text, NOTE)
        self.assertIn(text, where or text)
        digits = len(text.partition(".")[2])
        self.assertAlmostEqual(value, float(text), delta=0.501 * 10.0**-digits)


class NearSample(Quoted):
    def test_copying(self):
        self.quoted(100 * RANGE, "449", "is 449 m")
        self.quoted(gamma(0.5), "0.994")
        self.quoted(sqrt(2 * gamma(0.5)), "1.41", "an RMSE of 1.41")
        self.quoted(gamma(5), "2.900")
        self.quoted(sqrt(2 * gamma(5)), "2.41", "an RMSE of 2.41")
        self.quoted(sqrt(3), "1.73")
        self.quoted(100 * optimize.brentq(lambda d: 2 * gamma(d) - 3, 0.1, 5), "94", "a distance of 94 m")

    def test_best_use(self):
        for d, r, rmse in [(0.5, "0.67", "1.29"), (5, "0.03", "1.73")]:
            corr = 2.8 * exp(-d / 1.5) / 3
            self.quoted(corr, r)
            best = optimize.minimize_scalar(lambda w, c=corr: 3 * (1 + w * w - 2 * w * c))
            self.quoted(sqrt(best.fun), rmse)


class Designs(Quoted):
    def row(self, name, result, where):
        expected, ours, median, _ = result
        self.assertIn(where, NOTE)
        _, _, distance, first, second, _ = (c.strip() for c in where.split("|"))
        self.assertAlmostEqual(median, float(distance.split()[0]), delta=0.51, msg=name)
        self.quoted(expected, first)
        self.quoted(ours, second)

    def test_table(self):
        single = [[i] for i in range(60)]
        self.row("one", validate(single), "| leave one out | 63 m | 1.22 | 1.22 |")
        self.row("small", validate(tiles(2, 2)), "| blocks of 200 by 200 m | 92 m | 1.41 | 1.44 |")
        self.row("large", validate(tiles(5, 4)), "| blocks of 500 by 400 m | 167 m | 1.62 | 1.75 |")
        self.row("narrow", validate(single, 2), "| buffer of 200 m | 209 m | 1.65 | 1.69 |")
        wide = validate(single, RANGE)
        self.row("wide", wide, "| buffer of 450 m | 460 m | 1.82 | 1.73 |")
        self.assertEqual(wide[3], 29)
        self.assertIn("only 29 of the 59 other samples remain on average", NOTE)
        many = []
        for seed in range(50):
            order = np.random.default_rng(seed).permutation(60)
            many.append(validate([list(part) for part in np.array_split(order, 10)]))
        name = "| ten random folds (mean of 50 shuffles) | 65 m | 1.24 | 1.24 |"
        self.row("random", np.mean(many, axis=0), name)

    def truth(self, sites, shift):
        x, y = np.meshgrid(np.arange(0.125, 10, 0.25) + shift, np.arange(0.125, 8, 0.25))
        t = np.column_stack([x.ravel(), y.ravel()])
        inverse = np.linalg.inv(2.8 * np.exp(-cdist(sites, sites) / 1.5) + 0.2 * np.eye(60))
        c = 2.8 * np.exp(-cdist(sites, t) / 1.5)
        one = inverse.sum(axis=0)
        v = 3 - np.sum(c * (inverse @ c), axis=0) + (1 - one @ c) ** 2 / one.sum()
        return sqrt(v.mean()), 100 * np.median(cdist(t, sites).min(axis=1))

    def test_trend(self):
        """A trend adds the square of the change of the mean that the weights do not follow."""
        slope = 0.2  # mg/kg per 100 m, the unit of the coordinates
        squares = []
        for i in range(60):
            train = np.flatnonzero(D[i] > RANGE)
            w, v = predict(train, COV[np.ix_(train, [i])])
            squares.append(v[0] + (slope * (S[i][0] - S[train, 0] @ w[:, 0])) ** 2)
        self.quoted(sqrt(np.mean(squares)), "1.98", "promise an RMSE of 1.98")
        x, y = np.meshgrid(np.arange(0.125, 10, 0.25) + 15, np.arange(0.125, 8, 0.25))
        t = np.column_stack([x.ravel(), y.ravel()])
        w, v = predict(np.arange(60), 2.8 * np.exp(-cdist(S, t) / 1.5))
        self.quoted(sqrt(np.mean(v + (slope * (t[:, 0] - S[:, 0] @ w)) ** 2)), "3.64", "would get 3.64")

    def test_truth(self):
        here, near = self.truth(S, 0)
        far, away = self.truth(S, 15)
        self.quoted(here, "1.22", "| 56 m | 1.22 | |")
        self.quoted(far, "1.82", "| 1051 m | 1.82 | |")
        self.assertAlmostEqual(near, 56, delta=2)
        p = np.random.default_rng(8).uniform([0, 0], [10, 8], (100_000, 2))
        self.assertAlmostEqual(100 * np.median(cdist(p, S).min(axis=1)), 56, delta=0.6)
        self.assertAlmostEqual(away, 1051, delta=3)
        self.assertAlmostEqual(1.24 / far, 2 / 3, delta=0.03)
        self.assertAlmostEqual(far / here, 1.5, delta=0.02)
        # "No better than guessing the average": the plain mean of the 60 samples does as well out there.
        self.assertAlmostEqual(sqrt(3 + COV.mean()), far, delta=0.03)

    def test_samples_in_groups(self):
        sites = note.clustered_sites()
        inverse = np.linalg.inv(2.8 * np.exp(-cdist(sites, sites) / 1.5) + 0.2 * np.eye(60))
        one = inverse.sum(axis=0)
        q = inverse - np.outer(one, one) / one.sum()
        self.quoted(sqrt(np.mean(1 / np.diag(q))), "0.94", "leaving one out promises an RMSE of 0.94")
        self.assertAlmostEqual(self.truth(sites, 0)[0], 1.46, delta=0.01)
        self.assertIn("Over the whole field it is 1.46", NOTE)


class BlocksAndBuffers(Quoted):
    def test_distance_to_the_border(self):
        self.assertAlmostEqual(integrate.quad(lambda t: (1 - 2 * t) ** 2, 0, 0.5)[0], 1 / 6)
        p = np.random.default_rng(0).uniform(0, 450, (200_000, 2))
        self.assertAlmostEqual(np.minimum(p, 450 - p).min(axis=1).mean(), 75, delta=0.5)
        self.assertIn("For a side of 450 m this is 75 m", NOTE)

    def test_fewer_samples(self):
        rng = np.random.default_rng(44)
        v = []
        for i in range(60):
            for _ in range(15):
                train = rng.choice(np.delete(np.arange(60), i), 29, replace=False)
                v.append(predict(train, COV[np.ix_(train, [i])])[1][0])
        self.assertAlmostEqual(sqrt(np.mean(v)), 1.38, delta=0.012)
        self.assertIn("The expected RMSE is 1.38", NOTE)

    def test_line(self):
        y = dict(enumerate([10.0, 11.1, 11.9, 11.9, 11.8, 11.8, 12.2, 13.1, 14.2, 15.2, 15.9]))
        self.assertIn(", ".join(map(str, y.values())), NOTE)
        np.testing.assert_array_equal(list(y.values()), note.LINE)
        left = [i for i in range(11) if min(abs(i - t) for t in (4, 5, 6)) > 2]
        self.assertEqual(left, [0, 1, 9, 10])
        for train, near, trend in [([0, 1, 2, 3, 7, 8, 9, 10], "0.66", "1.02"), (left, "1.94", "1.16")]:
            copied, lined = [], []
            mx, my = np.mean(train), np.mean([y[i] for i in train])
            slope = sum((i - mx) * (y[i] - my) for i in train) / sum((i - mx) ** 2 for i in train)
            for t in (4, 5, 6):
                d = min(abs(i - t) for i in train)
                copied.append(y[t] - np.mean([y[i] for i in train if abs(i - t) == d]))
                lined.append(y[t] - my - slope * (t - mx))
            self.quoted(sqrt(np.mean(np.square(copied))), near, f"| {near} | {trend} |")
            self.quoted(sqrt(np.mean(np.square(lined))), trend)
        self.quoted(sqrt((0.1**2 + 0.7**2 + 0.9**2) / 3), "0.66")

    def test_code_in_the_note(self):
        code = NOTE.partition("```python\n")[2].partition("```")[0]
        printed = []
        exec(code, {"print": printed.append})  # noqa: S102
        self.assertIn("# {}, then {}".format(*printed), code)


class PlacesAndLeaks(Quoted):
    def test_useless_maps(self):
        # Other random maps than in the script, and plain loops over the samples.
        rng = np.random.default_rng(2024)
        root = np.linalg.cholesky(np.exp(-((D / 3) ** 2)) + 1e-6 * np.eye(60))
        scores = []
        for _ in range(150):
            x = root @ rng.normal(size=(60, 6))
            row = []
            for buffer in (0, RANGE):
                sse = sst = 0
                for i in range(60):
                    train = [j for j in range(60) if j != i and D[i, j] > buffer]
                    alike = sorted(train, key=lambda j, i=i, x=x: np.sum((x[i] - x[j]) ** 2))[:5]
                    sse += (Z[i] - Z[alike].mean()) ** 2
                    sst += (Z[i] - Z[train].mean()) ** 2
                row.append(1 - sse / sst)
            scores.append(row)
        scores = np.array(scores)
        for column, text in ((0, "0.26"), (1, "0.37")):
            error = scores[:, column].std() / sqrt(150)
            self.assertAlmostEqual(abs(scores[:, column].mean()), float(text), delta=4 * error)
        result = note.useless_maps()
        self.quoted(100 * result[:, 0].mean(), "26", "on average 26% of the variation")
        self.quoted(100 * np.mean(result[:, 0] > 0), "97", "97% of the sets do better")
        self.quoted(-result[:, 1].mean(), "0.37", "$R^2$ is $-0.37$ on average")

    def test_leak(self):
        def feature(i, pool):
            return np.mean([Z[j] for j in sorted((j for j in pool if j != i), key=lambda j: D[i, j])[:3]])

        for where, text in (("before", "The RMSE is 1.2,"), ("after", "the same predictor gives 1.9.")):
            errors = []
            for test in tiles(5, 4):
                train = [i for i in range(60) if i not in test]
                pool = range(60) if where == "before" else train
                slope, level = np.polyfit([feature(i, pool) for i in train], Z[train], 1)
                errors += [Z[i] - level - slope * feature(i, pool) for i in test]
            self.quoted(sqrt(np.mean(np.square(errors))), text.rstrip(",.").split()[-1], text)

    def test_refitting(self):
        kriging = load("spatial_statistics/kriging")
        once, again = [], []
        model = note.fit(*note.empirical(S, Z))[0]
        for i in range(60):
            keep = np.arange(60) != i
            fresh = note.fit(*note.empirical(S[keep], Z[keep]))[0]
            for m, errors in ((model, once), (fresh, again)):
                errors.append(Z[i] - kriging.krige(S[keep], Z[keep], S[[i]], model=m)[0][0])
        self.quoted(sqrt(np.mean(np.square(once))), "1.23", "from 1.23 to 1.25")
        self.quoted(sqrt(np.mean(np.square(again))), "1.25")


class Reporting(Quoted):
    def test_blocks(self):
        values = {}
        for test in tiles(5, 4):
            center = S[test].mean(axis=0)
            values[center[1] > 4, center[0] > 5] = validate([test])[1]
        ordered = [values[k] for k in sorted(values)]
        for v, text in zip(ordered, ["1.80", "0.90", "2.20", "1.83"]):
            self.quoted(v, text)
        self.assertIn("1.80, 0.90, 2.20 and 1.83", NOTE)
        self.quoted(np.mean(ordered), "1.68")

    def test_uncertainty_of_the_score(self):
        z = np.linalg.cholesky(COV) @ np.random.default_rng(31).normal(size=(60, 2000))
        for buffer, text in ((0, 0.13), (RANGE, 0.31)):
            errors = np.empty_like(z)
            for i in range(60):
                train = [j for j in range(60) if j != i and D[i, j] > buffer]
                errors[i] = z[i] - predict(train, COV[np.ix_(train, [i])])[0][:, 0] @ z[train]
            self.assertAlmostEqual(np.sqrt(np.mean(errors**2, axis=0)).std(), text, delta=0.02)
        self.assertIn("standard deviation of 0.13, and that with the wide buffer with 0.31", NOTE)

    def test_answers(self):
        self.quoted(sqrt((100 + 90) / 110), "1.31")
        self.quoted(sqrt((1 + 9) / 2), "2.24")
        c = np.full((20, 20), 0.2) + 0.8 * np.eye(20)
        self.quoted(c.mean() * 20, "4.8")
        self.quoted(1 / c.mean(), "4.2")
        self.assertGreater(sqrt(4.8), 2)


if __name__ == "__main__":
    unittest.main()
