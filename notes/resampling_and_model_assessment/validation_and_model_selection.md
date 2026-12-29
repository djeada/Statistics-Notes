# Validation and Model Selection

A driver has noted speed and fuel consumption of twenty trips and wants a curve that predicts the consumption at any speed. Consumption is high in slow traffic, lowest at a moderate speed, and climbs again on the motorway. So a straight line is too simple. But how much bend is right? Here are a line, a parabola and a polynomial of degree 9, each fitted by least squares.

![Twenty points of consumption against speed with three curves: a line, a parabola, and a polynomial of degree 9 that dives below the points and shoots up between them](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/validation_and_model_selection_fits.svg)

The polynomial of degree 9 comes closest to the points. At 156 km/h it hits the last trip exactly. At 160 km/h it predicts 50 litres.

A model is not made for the data it has seen. It is made for the next trip. This note shows how badly the first can mislead about the second, how to estimate the error on new data from the data at hand, and in how many ways this estimate can be spoiled.

## The error that only falls

The twenty trips are simulated, with a scatter of $\sigma=0.6$ litres around a known curve. Therefore we can do what is impossible in practice: calculate the true error of every model on new trips at speeds from 30 to 160 km/h. The table gives the [root mean squared error](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/metrics.md), RMSE, in litres per 100 km.

| degree | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| on the twenty trips | 1.21 | 0.76 | 0.61 | 0.56 | 0.56 | 0.54 | 0.51 | 0.49 | 0.49 | 0.45 |
| on new trips | 1.48 | 0.84 | 0.61 | 0.63 | 0.63 | 0.67 | 0.86 | 0.87 | 0.88 | 4.91 |

The first row is the *training error*. It never rises, because a polynomial of degree 3 includes all those of degree 2 and can only fit better. Judged by it, we would always take the most complicated model. The second row falls as long as the model learns the shape of the curve, and rises when it begins to learn the accidents of these twenty trips. The first failure is called *underfitting*, the second *overfitting*. No model gets below 0.6, the scatter of the trips themselves.

How large is the gap? For models that are fitted by least squares it can be calculated. Suppose the model has $d$ coefficients and its form is right. Imagine that every trip is repeated at the same speed, with new scatter.

The new consumption scatters around the true curve with variance $\sigma^2$, and the prediction $\hat y_i$ scatters too, since it was calculated from noisy data. New trip and prediction are independent, so the expected squared error is $\sigma^2+\mathrm{Var}(\hat y_i)$. In least squares the variances of the $n$ predictions add up to $d\sigma^2$: every coefficient brings in one portion of noise. On average over the trips the error on repeated trips is therefore

$$
\sigma^2\left(1+\frac dn\right) .
$$

On the old trips the same scatter helps instead of hurting, because the curve has bent towards the points. The sum of the squared residuals is on average $(n-d)\sigma^2$, that is, per trip,

$$
\sigma^2\left(1-\frac dn\right) .
$$

The training error is too optimistic by $2d\sigma^2/n$. The gap grows with the number of coefficients and shrinks with the amount of data. For the parabola, with $d=3$, it is $2\cdot3\cdot0.36/20=0.108$. Added to the training error $0.606^2=0.367$ this gives 0.475, or an RMSE of 0.69.

This formula flatters the complicated models, because it assumes new trips at the old speeds. Degree 9 has $d=10$ and would get $0.45^2+0.36=0.56$, an RMSE of 0.75. The table says 4.91. Between and beyond the points the polynomial does things that the points cannot reveal.

## Hold some data back

The direct way to estimate the error on new data is to pretend that some of the data are new. Fit on one part, the *training set*, and calculate the error on the other, the *validation set*.

With plenty of data this is all one needs. With twenty trips it depends on luck. We divided them into two halves in 200 random ways and compared the degrees 0 to 5. The validation error of the parabola ran from 0.41 to 2.10, and the degree that looked best was 1, 2, 3, 4 or 5. Moreover, half of the data is lost for fitting.

*Cross-validation* uses every observation for both purposes, but never at the same time. Divide the data at random into $K$ parts, called *folds*. Hold out the first fold, fit on the others and predict the first. Then hold out the second, and so on. After $K$ rounds every observation has been predicted once by a model that had not seen it.

![Left: five rounds of cross-validation, each with another fifth held out as judge. Right: nested cross-validation, in which the fit part of an outer round is divided again to choose the degree](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/validation_and_model_selection_folds.svg)

With five folds and the same candidates, 200 random divisions chose degree 2 in 167 cases, degree 3 in 26 and another one in 7. That is much steadier than halving, though the RMSE of the parabola still varied from 0.63 to 1.16. Repeating the division and averaging costs little and smooths this out.

The extreme case is $K=n$, *leave-one-out*. It has no randomness, and for least squares it does not even need $n$ fits. Let $\hat y_{(i)}$ be the prediction for trip $i$ from a fit without it. If we now replace $y_i$ by this value and fit all $n$ points, nothing changes, since the new point lies on the curve already. So changing $y_i$ to $\hat y_{(i)}$ moves the fit at this point from $\hat y_i$ to $\hat y_{(i)}$. In least squares the fit moves in proportion to the change, with a factor $h_i$, the *leverage* of the point:

$$
\hat y_i-\hat y_{(i)}=h_i\left(y_i-\hat y_{(i)}\right)
\qquad\text{and hence}\qquad
y_i-\hat y_{(i)}=\frac{y_i-\hat y_i}{1-h_i} .
$$

The error on the left-out trip is the ordinary residual, enlarged. For the model of degree 0, the mean, every leverage is $1/n$, and the RMSE grows by the factor $20/19$ from 1.208 to 1.271.

![RMSE against the degree on a logarithmic scale: the training error falls slowly, leave-one-out has its minimum at degree 2 and rises above 50, the error on new trips has its minimum at degree 2 as well](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/validation_and_model_selection_errors.svg)

Leave-one-out finds the parabola, with an RMSE of 0.71. For the high degrees it exaggerates, up to 67 litres. When the trip at 156 km/h is left out, the polynomial has to continue beyond its last point at 136, and there it is lost.

How many folds? With few folds each model is trained on clearly less data than the final one, $n(K-1)/K$ observations, so the estimated error is somewhat too high. With many folds the calculation takes longer. Five or ten is the usual compromise, and when the data are few, take ten or more. The $K$ results are not independent, because any two training sets share most of their data. Their standard deviation divided by $\sqrt K$ is thus only a rough hint of the uncertainty. If several models are within that distance of the best, choose the simplest.

Averages also need care. Squared errors can be summed over all folds and divided by $n$. $R^2$ or $F_1$, calculated fold by fold and averaged, differ from the value for all predictions together. Say which one you report.

## Paying for coefficients: AIC and BIC

The gap $2d\sigma^2/n$ suggests another way. Do not hold anything back, but add the expected optimism to the training error. *Akaike's information criterion* does this for every model that is fitted by maximum likelihood. With the largest value $L$ of the likelihood and $k$ estimated parameters,

$$
\mathrm{AIC}=-2\log L+2k .
$$

For a regression with normal scatter $-2\log L$ is $n\log(\mathrm{SSE}/n)$ plus a constant that is the same for all models. The variance $\sigma^2$ is estimated as well, so a polynomial has $k=d+1$. For the parabola

$$
\mathrm{AIC}=20\log0.367+2\cdot4=-20.05+8=-12.05 ,
$$

and for degree 3 it is $-23.19+10=-13.19$. The smaller value wins, so AIC prefers degree 3, narrowly.

The derivation holds for large $n$. When $k$ is more than a small fraction of $n$, the penalty is too low, and one should use the corrected version

$$
\mathrm{AICc}=\mathrm{AIC}+\frac{2k(k+1)}{n-k-1} .
$$

It gives $-9.38$ for degree 2 and $-8.90$ for degree 3, and the parabola wins. The *Bayesian information criterion* replaces the 2 by $\log n$, here $\log20=3.00$:

$$
\mathrm{BIC}=-2\log L+k\log n .
$$

It comes from another question: which model has the highest probability, given the data? If the true model is among the candidates, BIC finds it when $n$ grows, while AIC keeps choosing too large a model now and then. AIC aims at good predictions, whether or not any of the models is true. For our trips BIC says $-8.06$ and $-8.21$, practically a tie.

Only differences between the values mean anything, and only for the same observations of the same response. Models for $y$ and for $\log y$ cannot be compared this way without a correction. And a criterion ranks the candidates. It does not say that the best of them is good.

One data set proves little. So we simulated 500 sets of twenty trips, let each rule choose a degree from 0 to 9, and looked up the true error of its choice on new trips.

| rule | typical RMSE on new trips (median) | RMSE above 1 |
|---|--:|--:|
| smallest training error | 1.88 | 73% |
| one half held back | 0.68 | 7% |
| five folds | 0.67 | 5% |
| leave-one-out | 0.67 | 8% |
| AIC | 0.72 | 27% |
| AICc | 0.66 | 2% |
| BIC | 0.67 | 10% |
| best degree, known only to us | 0.64 | 0% |

Trusting the training error is a disaster. Any honest rule comes close to the best possible, and the uncorrected AIC is the weakest of them, because twenty observations are too few for it. Where a likelihood exists and the form of the noise is plausible, AICc is quick and good. Cross-validation needs fewer assumptions, works with any metric and with models that have no likelihood, and is the usual choice.

## The winner's score is too good

Suppose cross-validation has picked the best of many models. May we report its score as the error to expect? No. The score was used to choose, and the winner won partly by luck.

To measure this effect, we made data with nothing in them. Forty persons, twenty of them ill, and 150 measurements that are pure random numbers. Fifty models each use three of the measurements and assign a person to the group whose mean is nearer. All fifty have a true accuracy of 50%. We calculated the five-fold accuracy of each and took the best. In 300 repetitions this best score was 70% on average.

![Left: the best of 50 models reports about 70% accuracy on pure noise, nested cross-validation about 50%. Right: with genes chosen before the folds the report is about 97%, chosen inside the folds about 48%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/validation_and_model_selection_optimism.svg)

The choice has to be judged by data that took no part in it. The simplest way is a *test set*. Put a part of the data aside before anything else, choose among the models by cross-validation on the rest, and use the test set once, at the end. If you look, change the model and look again, it has become another validation set.

When there are too few data for that, *nested cross-validation* applies the same idea in rounds, as in the right half of the diagram above. In each outer round, a complete search with its own inner folds takes place on the fit part, and the winner is judged on the outer fold. In our experiment this gave 50% on average, the truth. The outer rounds may choose different models, and that is fine. What is judged is not one model but the whole recipe "search like this, then fit". For the final model, apply the recipe to all data.

## Leaks

A *leak* is any path by which information about the held-out data reaches the model. The score then looks wonderful, and the model fails in use.

The most expensive leak in practice is choosing variables before the division. Again the data are pure noise: 50 patients, half of them ill, and 5,000 genes. We chose the 20 genes that correlate most with the illness, using all patients, and then ran a careful ten-fold cross-validation on these 20. Average accuracy over 200 repetitions: 97%. The true accuracy on new patients is 50%. Among 5,000 random columns there are always some that fit all fifty patients by chance, *including those in the test folds*. When the 20 genes are chosen anew in every round from the training patients alone, cross-validation reports 48%. (This follows a well-known warning example in *The Elements of Statistical Learning* by Hastie, Tibshirani and Friedman.)

The rule is simple. Everything that is learned from the data belongs inside the folds: choosing variables, replacing missing values by a mean, scaling, choosing a threshold. Not all of it does equal harm. When we only scaled the columns with all patients instead of the training patients, the accuracy did not change measurably. Steps that look at the response are the dangerous ones. But it is easier to keep the rule than to judge each case, and in scikit-learn a pipeline does it for you.

The second kind of leak hides in the rows. Twenty people were measured on ten visits each, and we want to recognize an illness. In our simulation the illness has nothing to do with the measurements, but each person has typical values that change little from visit to visit. The model looks up the most similar visit in the training data and gives the same diagnosis. With folds of visits it is right in 96% of the cases. It has recognized the *person*, whose other visits are in the training set. With folds of whole people it is right in about 47%.

So divide the data the way the future will divide them. If the model is meant for new patients, hold out patients. If it is meant for next month, train on the past and test on what came later, as described under [forecast evaluation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md) and in the lesson on [backtesting](https://github.com/djeada/Statistics-Notes/blob/main/course/24-backtesting-and-forecast-accuracy/theory.md). If it is meant for places without measurements, hold out whole regions, see [spatial validation](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_validation.md). Shuffling single rows is right only when the rows are independent of each other.

## In Python

```python
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import GridSearchCV, KFold, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import PolynomialFeatures, StandardScaler

speed = [37, 42, 50, 54, 54, 64, 66, 69, 81, 85, 86, 103, 108, 112, 115, 117, 119, 125, 136, 156]
fuel = [6.5, 5.9, 5.8, 5.8, 5.0, 6.1, 6.8, 4.7, 4.8, 5.1, 6.5, 6.7, 7.5, 7.5, 7.3, 7.4, 7.3, 8.2, 7.7, 9.5]
X, y = np.array(speed)[:, None], np.array(fuel)

model = make_pipeline(StandardScaler(), PolynomialFeatures(), LinearRegression())
inner = KFold(4, shuffle=True, random_state=1)
search = GridSearchCV(
    model, {"polynomialfeatures__degree": range(1, 7)}, cv=inner, scoring="neg_mean_squared_error"
).fit(X, y)
print("chosen:", search.best_params_, " score of the winner:", round((-search.best_score_) ** 0.5, 2))

outer = KFold(5, shuffle=True, random_state=1)
nested = -cross_val_score(search, X, y, cv=outer, scoring="neg_mean_squared_error")
print("nested:", round(nested.mean() ** 0.5, 2))
print("prediction for 100 km/h:", search.predict([[100]]).round(2))
```

```text
chosen: {'polynomialfeatures__degree': 3}  score of the winner: 0.77
nested: 1.02
prediction for 100 km/h: [6.51]
```

The nested estimate is higher than the winner's score, as one would expect. For the chosen curve we know the true RMSE, 0.63 from the table. Both estimates are too high here, because the only trip above 136 km/h decides much of the score. An error estimated from twenty observations is itself uncertain, and nesting removes the bias of the choice but not this uncertainty.

## What to report

A score needs its context: how many independent units there were and how they were divided, what was searched, which metric was used, and how a *baseline* did on the same folds. The baseline is something that anybody could do, such as the mean of the training data for squared error, the median for absolute error, the most frequent class, or last week's value in a time series. It too must be calculated from the training part only. For the trips the baseline is degree 0 with 1.27, and against it the 0.71 of the parabola means something.

Look also at parts of the data. A good average can hide a model that fails for a small group.

And finally, the best predictor is not an explanation. A model may predict well with a variable that causes nothing, and a causal model may predict worse than its rival. If the question is what would happen *if we changed something*, no score on held-out data answers it. That needs an experiment or the assumptions discussed under [multiple regression and confounding](https://github.com/djeada/Statistics-Notes/blob/main/course/13-multiple-regression-and-confounding/theory.md).

## Questions

**1.** A model with 4 coefficients has a training error (MSE) of 9.0 with 40 observations. The scatter variance is about 10. What error do you expect on new observations at the same values of the predictors? How many observations bring the gap down to 0.5?

<details>
<summary>Answer</summary>

The gap is $2\cdot4\cdot10/40=2$, so about 11. For a gap of 0.5 one needs $n=2\cdot4\cdot10/0.5=160$ observations.

</details>

**2.** In the simulation of the 50 models, what would happen to the best score if there were 400 persons instead of 40?

<details>
<summary>Answer</summary>

It would move towards 50%. The accuracy of a single useless model scatters around 50% with a standard deviation of roughly $\sqrt{0.25/n}$, which is 7.9 points for 40 persons and 2.5 for 400. The best of 50 lies about 2 to 2.5 standard deviations above the middle, so near 70% in the first case and near 56% in the second. The winner's luck shrinks with $n$ and grows with the number of candidates.

</details>

**3.** A colleague replaces missing incomes by the mean income of the complete data set and then divides the data. Is this a leak? Is it a serious one?

<details>
<summary>Answer</summary>

It is a leak, since the mean contains the held-out incomes. With many observations it is a tiny one: one mean from a thousand values hardly tells anything about a single row, and the response was not used. Replacing the values by the mean *of people with the same outcome* would be serious, because the outcome would then be readable from the predictor.

</details>

**4.** Leave-one-out gives an RMSE of 0.71 for the parabola and 0.78 for degree 3. Is the parabola significantly better?

<details>
<summary>Answer</summary>

These numbers do not show it. Both rest on the same twenty trips, and the difference comes from a few of them, above all the one at 156 km/h. On new trips the two are practically equal, 0.61 and 0.63. When models are this close, take the simpler one, not because it is proved to be better but because little is lost.

</details>

**5.** A team tests 30 versions of its model on the same test set over a year and publishes the last one with its test score. What is wrong, and what could they have done?

<details>
<summary>Answer</summary>

After the first look the test set began to steer the development. The final score is the score of a winner and probably too good. They should have compared the versions by cross-validation on the development data and kept the test set for the last step. If that is no longer possible, new data must be collected, and in many applications they arrive by themselves: the trips of next month.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/resampling_and_model_assessment/validation_and_model_selection.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/resampling_and_model_assessment/validation_and_model_selection.ipynb).
