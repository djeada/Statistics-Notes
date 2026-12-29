"""Recalculate the numbers quoted in notes/.../validation_and_model_selection.md (about 15 seconds)."""

import contextlib
import io
import re
import unittest
from math import log, sqrt

import numpy as np
import statsmodels.api as sm
from load import ROOT, load
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GroupKFold, KFold, LeaveOneOut, cross_val_predict, cross_val_score
from sklearn.neighbors import KNeighborsClassifier, NearestCentroid
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures

note = load("resampling_and_model_assessment/validation_and_model_selection")
TEXT = (ROOT / "notes/resampling_and_model_assessment/validation_and_model_selection.md").read_text()
V, Y = note.SPEED.astype(float), note.FUEL
X = ((V - 95) / 65)[:, None]


def polynomial(degree):
    return make_pipeline(PolynomialFeatures(degree), LinearRegression())


def row(label):
    line = re.search(rf"^\| {re.escape(label)} \|(.*)\|$", TEXT, re.MULTILINE).group(1)
    return [float(v.strip().rstrip("%")) for v in line.split("|")]


class Trips(unittest.TestCase):
    def test_training_error_and_new_trips(self):
        speeds = 30 + 130 * (np.arange(20_000) + 0.5) / 20_000
        truth = 3 + 100 / speeds + 0.00025 * speeds**2
        for d, train, new in zip(range(10), row("on the twenty trips"), row("on new trips")):
            model = polynomial(d).fit(X, Y)
            self.assertAlmostEqual(np.sqrt(np.mean((Y - model.predict(X)) ** 2)), train, delta=0.0051)
            error = np.mean((model.predict(((speeds - 95) / 65)[:, None]) - truth) ** 2)
            self.assertAlmostEqual(sqrt(0.36 + error), new, delta=0.006 if d < 9 else 0.05)

    def test_degree_nine_at_the_edge(self):
        ends = polynomial(9).fit(X, Y).predict([[(156 - 95) / 65], [1.0]])
        self.assertAlmostEqual(ends[0], Y[-1], delta=0.005)
        self.assertAlmostEqual(ends[1], 50, delta=0.5)

    def test_optimism_formula(self):
        x = np.vander(V / 100, 3)
        hat = x @ np.linalg.pinv(x)
        self.assertAlmostEqual(np.trace(hat), 3)
        mean = x @ [4, -5, 7]
        rng = np.random.default_rng(1)
        y = mean + 0.6 * rng.normal(size=(100_000, 20))
        fit = y @ hat
        train = np.mean((y - fit) ** 2)
        new = np.mean((mean + 0.6 * rng.normal(size=y.shape) - fit) ** 2)
        self.assertAlmostEqual(train, 0.36 * (1 - 3 / 20), delta=0.002)
        self.assertAlmostEqual(new, 0.36 * (1 + 3 / 20), delta=0.002)
        self.assertAlmostEqual(new - train, 0.108, delta=0.002)
        self.assertAlmostEqual(0.606**2, 0.367, delta=0.0005)
        self.assertAlmostEqual(sqrt(0.367 + 0.108), 0.69, delta=0.005)
        self.assertAlmostEqual(0.45**2 + 0.36, 0.56, delta=0.005)
        self.assertAlmostEqual(sqrt(0.5616), 0.75, delta=0.005)

    def test_leave_one_out(self):
        errors = [
            np.sqrt(np.mean((Y - cross_val_predict(polynomial(d), X, Y, cv=LeaveOneOut())) ** 2))
            for d in range(10)
        ]
        self.assertEqual(int(np.argmin(errors)), 2)
        for d, quoted, delta in ((0, 1.271, 0.0005), (2, 0.71, 0.005), (3, 0.78, 0.005), (9, 67, 0.5)):
            self.assertAlmostEqual(errors[d], quoted, delta=delta)
        self.assertAlmostEqual(1.208 * 20 / 19, 1.271, delta=0.001)

    def test_divisions(self):
        def scores(folds, part):
            out = []
            for seed in range(200):
                cv = KFold(folds, shuffle=True, random_state=seed)
                splits = [next(cv.split(X))] if part else cv
                kwargs = {"cv": splits, "scoring": "neg_mean_squared_error"}
                out.append([sqrt(-cross_val_score(polynomial(d), X, Y, **kwargs).mean()) for d in (1, 2, 3)])
            return np.array(out)

        five, half = scores(5, False), scores(2, True)
        self.assertAlmostEqual(five[:, 1].min(), 0.63, delta=0.03)
        self.assertAlmostEqual(five[:, 1].max(), 1.16, delta=0.25)
        self.assertLess(half[:, 1].min(), 0.5)
        self.assertGreater(half[:, 1].max(), 1.4)
        self.assertGreater(np.mean(five.argmin(1) == 1), 0.75)
        self.assertLess(np.mean(half.argmin(1) == 1), 0.65)

    def test_quoted_divisions(self):
        rng = np.random.default_rng(1)
        for k, part, low, high, counts in (
            (5, slice(None), 0.63, 1.16, [0, 2, 167, 26, 5]),
            (2, slice(1), 0.41, 2.10, None),
        ):
            table = []
            for _ in range(200):
                folds = note.make_folds(20, k, rng)[part]
                table.append([note.cross_validation(V, Y, d, folds) for d in range(6)])
            table = np.array(table)
            self.assertAlmostEqual(table[:, 2].min(), low, delta=0.005)
            self.assertAlmostEqual(table[:, 2].max(), high, delta=0.005)
            if counts:
                self.assertEqual(np.bincount(table.argmin(1)).tolist(), counts)
            else:
                self.assertEqual(sorted(set(table.argmin(1))), [1, 2, 3, 4, 5])


class Criteria(unittest.TestCase):
    def test_information_criteria(self):
        constant = 20 * (log(2 * np.pi) + 1)
        for d, aic, aicc, bic in ((2, -12.05, -9.38, -8.06), (3, -13.19, -8.90, -8.21)):
            fit = sm.OLS(Y, np.vander(X[:, 0], d + 1)).fit()
            k = d + 2  # statsmodels does not count the variance as a parameter
            self.assertAlmostEqual(fit.aic + 2 - constant, aic, delta=0.005)
            self.assertAlmostEqual(
                fit.aic + 2 - constant + 2 * k * (k + 1) / (20 - k - 1), aicc, delta=0.0051
            )
            self.assertAlmostEqual(fit.bic + log(20) - constant, bic, delta=0.005)
        self.assertAlmostEqual(20 * log(0.606**2), -20.05, delta=0.05)
        self.assertAlmostEqual(-20.05 + 8, -12.05)
        self.assertAlmostEqual(-23.19 + 10, -13.19)
        self.assertAlmostEqual(log(20), 3.00, delta=0.005)

    def test_rules_on_new_data(self):
        names, errors, _ = note.compare_rules(np.random.default_rng(77))
        labels = {
            "training error": "smallest training error",
            "half and half": "one half held back",
            "leave one out": "leave-one-out",
            "best possible": "best degree, known only to us",
            "5 folds": "five folds",
        }
        for i, name in enumerate(names):
            median, share = row(labels.get(name, name))
            tolerance = 0.25 if name == "training error" else 0.03
            self.assertAlmostEqual(np.median(errors[:, i]), median, delta=tolerance)
            self.assertAlmostEqual(100 * np.mean(errors[:, i] > 1), share, delta=6)


class Optimism(unittest.TestCase):
    def test_genes(self):
        rng = np.random.default_rng(5)
        wrong, right = [], []
        y = np.repeat([0, 1], 25)
        cv = KFold(10, shuffle=True, random_state=0)
        for _ in range(15):
            x = rng.normal(size=(50, 5000))
            best = SelectKBest(f_classif, k=20)
            wrong.append(cross_val_score(NearestCentroid(), best.fit_transform(x, y), y, cv=cv).mean())
            right.append(cross_val_score(make_pipeline(best, NearestCentroid()), x, y, cv=cv).mean())
        self.assertAlmostEqual(np.mean(wrong), 0.97, delta=0.02)
        self.assertAlmostEqual(np.mean(right), 0.48, delta=0.07)

    def test_quoted_simulations(self):
        rng = np.random.default_rng(6)
        for function, repetitions, first, second in (
            (note.leakage, 50, 0.97, 0.48),
            (note.tuning, 100, 0.70, 0.50),
            (note.patients, 200, 0.96, 0.47),
        ):
            means = np.mean([function(rng) for _ in range(repetitions)], axis=0)
            self.assertAlmostEqual(means[0], first, delta=0.012)
            self.assertAlmostEqual(means[1], second, delta=0.04)
        before, inside = np.mean([note.scaling(rng) for _ in range(200)], axis=0)
        self.assertLess(abs(before - inside), 0.01)

    def test_patients_with_sklearn(self):
        rng = np.random.default_rng(7)
        who = np.repeat(np.arange(20), 10)
        rows, people = [], []
        for _ in range(60):
            y = rng.permutation(np.repeat([0, 1], 10))[who]
            x = rng.normal(size=(20, 5))[who] + 0.3 * rng.normal(size=(200, 5))
            nearest = KNeighborsClassifier(1)
            rows.append(cross_val_score(nearest, x, y, cv=KFold(5, shuffle=True, random_state=0)).mean())
            people.append(cross_val_score(nearest, x, y, cv=GroupKFold(5), groups=who).mean())
        self.assertAlmostEqual(np.mean(rows), 0.96, delta=0.015)
        self.assertAlmostEqual(np.mean(people), 0.47, delta=0.06)

    def test_questions(self):
        self.assertEqual((2 * 4 * 10 / 40, 2 * 4 * 10 / 0.5), (2, 160))
        self.assertAlmostEqual(100 * sqrt(0.25 / 40), 7.9, delta=0.05)
        self.assertAlmostEqual(100 * sqrt(0.25 / 400), 2.5)
        rng = np.random.default_rng(8)
        winner = np.mean([note.tuning(rng, n=400)[0] for _ in range(40)])
        self.assertAlmostEqual(100 * winner, 56, delta=1)

    def test_code_in_the_note(self):
        code, output = re.search(r"```python\n(.*?)```\n\n```text\n(.*?)```", TEXT, re.DOTALL).groups()
        printed = io.StringIO()
        with contextlib.redirect_stdout(printed):
            exec(code, {})  # noqa: S102
        self.assertEqual(printed.getvalue(), output)


if __name__ == "__main__":
    unittest.main()
