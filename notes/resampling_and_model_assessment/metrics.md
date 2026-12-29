# Evaluation Metrics

Two apps predict when a pizza will arrive. On one evening with ten deliveries, app A was nearly right nine times, within 4 minutes, and missed the tenth by 24. App B was wrong by 6 or 7 minutes every single time. Which app is better?

You cannot answer before you know what a wrong prediction costs. If the customer just looks at the clock a little too early, small misses are harmless. If he sits in a meeting and the pizza gets cold at the door, the one big miss is the only one that counts. A *metric* turns predictions and outcomes into one number, and by doing so it settles the question of cost, whether we notice it or not. This note goes through the common metrics, first for predicted numbers and then for predicted classes, and asks each time what they reward.

One rule holds for all of them. Calculate the metric on data that the model has not seen. Why this matters so much is the subject of the [next note](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md).

## Two ways to add up errors

The deliveries are those from the note on [descriptive statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/descriptive_statistics.md), and the predictions are made up too.

| actual $y_i$ | 26 | 34 | 21 | 55 | 23 | 28 | 40 | 18 | 31 | 24 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| app A predicts | 25 | 32 | 22 | 31 | 24 | 27 | 36 | 20 | 30 | 25 |
| app B predicts | 20 | 40 | 27 | 48 | 17 | 34 | 34 | 24 | 37 | 18 |

![Bars of the absolute errors: app A has tiny errors except 24 minutes at the delivery of 55 minutes, app B has 6 or 7 minutes everywhere](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/metrics_errors.svg)

The error of a prediction $\hat y_i$ is $y_i-\hat y_i$. The *mean absolute error* averages the sizes of the errors, the *mean squared error* averages their squares, and its root brings back the unit:

$$
\mathrm{MAE}=\frac1n\sum|y_i-\hat y_i|,\qquad
\mathrm{MSE}=\frac1n\sum(y_i-\hat y_i)^2,\qquad
\mathrm{RMSE}=\sqrt{\mathrm{MSE}} .
$$

For app A the absolute errors add up to 38 and the squares to 606, of which the late pizza alone contributes 576. For app B the sums are 61 and 373.

| | MAE | RMSE |
|---|--:|--:|
| app A | 3.8 min | 7.8 min |
| app B | 6.1 min | 6.1 min |

The MAE prefers A, the RMSE prefers B. Both are calculated correctly. They disagree about the cost: for the MAE, one miss of 24 minutes is as bad as 24 misses of one minute, and for the RMSE it is as bad as 576 of them.

So use the RMSE if large errors do more than proportional harm. Use the MAE if an error costs in proportion to its size, or if a few wild values in the data, wrong readings for example, should not decide the comparison. The MAE is the metric for data *with* outliers that you do not want to dominate. If the outliers are real and are the very cases you care about, it is the wrong one, because it lets a model ignore them.

The RMSE is never smaller than the MAE. The variance of the absolute errors is the mean of their squares minus the square of their mean, that is $\mathrm{MSE}-\mathrm{MAE}^2$, and a variance cannot be negative. The two are equal only if all errors have the same size, as they almost do for app B. A large gap, as for app A, tells you that a few errors are much larger than the rest. Report both, and look at the errors one by one if you can.

Sizes hide the direction. The *mean error*, with signs, is 2.8 minutes for A and 0.1 for B. App A announces the pizzas too early on average, again because of the late one.

## What a metric rewards

A model that is chosen for a low MAE will learn different things from one chosen for a low MSE. Take the simplest model, which predicts the same number $c$ for every delivery. We [have seen](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/descriptive_statistics.md) that the sum of squares is smallest at the mean and the sum of absolute distances at the median. With $c=30$, the mean, the RMSE is 10.4 and the MAE 8.0. With $c=27$, the median, the RMSE is 10.8 and the MAE 7.6. Each metric crowns its own favourite.

The same holds within every group of similar cases. Squared error asks for the *mean* of what may happen, absolute error for the *median*. If you add up predictions, for example to plan the hours of the couriers, you need means. The medians add up to 270 minutes, the pizzas took 300. A model chosen by MAE would underestimate the work on every evening with a long tail of late deliveries. So decide which of the two you need, then fit and judge with the matching metric.

## Compared to what? The coefficient of determination

Is an RMSE of 6.1 minutes good? That depends on how much the times vary in the first place. $R^2$ compares the model with the laziest one, which always predicts the mean $\bar y$:

$$
R^2=1-\frac{\mathrm{SSE}}{\mathrm{SST}}=1-\frac{\sum(y_i-\hat y_i)^2}{\sum(y_i-\bar y)^2} .
$$

For the ten deliveries SST is 1072. App A reaches $1-606/1072=0.43$ and app B $1-373/1072=0.65$. A value of 1 means no errors, a value of 0 means no better than the mean.

A linear regression with an intercept can always fall back on the mean, so on the data it was fitted to its $R^2$ lies between 0 and 1. On new data no such limit exists. Suppose that on a quiet evening the pizzas take 22, 25, 27, 24 and 22 minutes, and somebody still predicts 30 for all of them. The squared errors add up to $64+25+9+36+64=198$, the squared distances from the mean 24 only to 18, and $R^2=1-198/18=-10$. That looks like a catastrophe. The RMSE on this evening is 6.3 minutes, better than the 10.4 on the busy one. $R^2$ is low because there was so little variation to explain.

So $R^2$ is a ratio and not a measure of the size of errors. Do not compare it between data sets with different spread, and do not read a high value as proof that the form of the model is right. A straight line through a clearly curved cloud can have $R^2=0.9$; a [look at the residuals](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md) shows the curve. If all outcomes are equal, SST is zero and $R^2$ is undefined.

On the training data $R^2$ never falls when predictors are added, even useless ones. *Adjusted* $R^2$ compares variances instead of sums. With $k$ predictors it is

$$
R_{adj}^2=1-\frac{\mathrm{SSE}/(n-k-1)}{\mathrm{SST}/(n-1)} ,
$$

and one more predictor raises it exactly if the square of its t statistic is larger than 1. That is a low hurdle: about a third of useless predictors clear it. It does not replace a test on new data. More about it in [multiple regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md). For metrics relative to a naive forecast, or in percent, see [forecast evaluation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md).

## Four kinds of outcomes

Now the prediction is a class. A spam filter gives each mail a score between 0 and 1, and mails with a score of at least 0.5 go to the spam folder. Ten mails, five of them really spam, received these scores.

![Scores of ten mails on a line with the threshold at 0.5: two spam mails, 0.15 and 0.40, lie below it, and one good mail, 0.70, above](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/metrics_threshold.svg)

With a yes-or-no answer there are two ways to be right and two ways to be wrong. The class we search for is called *positive*, however unpleasant it is. The table of the four counts is the *confusion matrix*.

| | marked as spam | delivered |
|---|---|---|
| really spam | 3 true positives (TP) | 2 false negatives (FN) |
| really good | 1 false positive (FP) | 4 true negatives (TN) |

*Accuracy* is the share of right answers, $(3+4)/10=0.7$. It treats both mistakes alike, and we will see that this can be absurd. The other metrics look at one row or one column.

$$
\mathrm{recall}=\frac{TP}{TP+FN}=\frac35,\qquad
\mathrm{specificity}=\frac{TN}{TN+FP}=\frac45,\qquad
\mathrm{precision}=\frac{TP}{TP+FP}=\frac34
$$

*Recall*, also called sensitivity or true positive rate, looks at the first row: how much of the spam was caught? *Specificity* looks at the second row: how many of the good mails were left alone? Its complement, here $1/5$, is the *false positive rate*. *Precision* looks at the first column: if I open the spam folder, how much of it is really spam?

Recall and precision are easy to mix up, because both have the 3 on top. They are two [conditional probabilities](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/conditional_probability.md) in opposite directions, "marked, given spam" and "spam, given marked". Readers who know [hypothesis tests](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md) will recognize the rows: with "good mail" as the null hypothesis, the false positive rate corresponds to the type I error rate and recall to the power.

The $F_1$ score packs precision $P$ and recall $R$ into one number, their harmonic mean:

$$
F_1=\frac{2}{\frac1P+\frac1R}=\frac{2\thinspace TP}{2\thinspace TP+FP+FN}=\frac{6}{6+1+2}=0.67 .
$$

The harmonic mean lies near the smaller of the two, so neither can be bought with the other. True negatives do not appear in it, which is sensible when they are plentiful and uninteresting. But $F_1$ has decided for you that precision and recall are equally important. Often they are not.

With more than two classes one calculates the metrics for each class and then has to average. If the recall is 0.9 for a class with 90 mails and 0.2 for one with 10, the *macro* average, over classes, is 0.55. Pooling all mails (*micro* average) gives $(81+2)/100=0.83$. The first number shows that a small class is served badly, the second hides it. State which one you use.

## Where to put the threshold

Nothing is sacred about 0.5. A low threshold catches more spam and more good mail with it.

| threshold | TP | FP | recall | precision | cost |
|---|--:|--:|--:|--:|--:|
| 0.9 | 1 | 0 | 0.2 | 1 | 4 |
| 0.8 | 2 | 0 | 0.4 | 1 | 3 |
| 0.5 | 3 | 1 | 0.6 | 0.75 | 11 |
| 0.2 | 4 | 3 | 0.8 | 0.57 | 28 |

For the last column somebody had to say what the mistakes cost. A good mail lost in the spam folder is worse than a spam mail in the inbox, let us say nine times as bad. At the threshold 0.5 that makes $1\cdot9+2\cdot1=11$. With these costs 0.8 is the best of the four, although its accuracy is the same 0.7 as at 0.5, and its $F_1$ is lower.

If the score is a true probability $p$ of being spam, the best threshold follows without trying. Marking the mail costs $9(1-p)$ on average, delivering it costs $1\cdot p$. Marking is better as soon as $9(1-p)$ is less than $p$, so for $p$ above 0.9. In general, with costs $c_{FP}$ and $c_{FN}$,

$$
\text{mark if}\quad p>\frac{c_{FP}}{c_{FP}+c_{FN}} .
$$

A threshold of 0.5 is the right one only when both mistakes are equally bad. In a test for a dangerous and curable disease the costs are turned round, and one acts at a small $p$.

## All thresholds at once: ROC and precision-recall curves

To compare two filters before the threshold is fixed, move it from high to low and record what happens. The *ROC curve* plots recall against the false positive rate.

![Left: ROC curve of the ten mails as a staircase over a grid of 25 cells, 20 of them below the curve. Right: precision at each recall, with a coloured area of 0.835](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/metrics_roc.svg)

We start at the bottom left with a threshold so high that nothing is marked. Whenever the threshold passes a spam mail, the curve goes up by $1/5$; when it passes a good mail, it goes right by $1/5$. A perfect filter would first go all the way up. A filter that guesses would move along the diagonal.

The area under the curve, *AUC*, has a neat meaning. Each good mail owns a column of the grid, and the height of the curve in this column is the share of spam that was passed before, that is, the spam with a higher score. So every cell below the curve is a pair of a spam mail and a good mail in the right order. Here 20 of the 25 pairs are in the right order, and $AUC=20/25=0.8$. In words: the AUC is the probability that a random spam mail scores higher than a random good one (a tie counts one half).

The AUC judges the order and nothing else. It does not know which threshold you will use, and it counts regions of the curve in which nobody would ever operate the filter. If a false positive rate above 0.1 is out of the question, compare the curves to the left of 0.1.

The *precision-recall curve* on the right asks the question of the person who has to work through the marked cases. Its area, calculated as the average of the precision at each found spam mail, is called *average precision*, here $(1+1+0.75+0.8+0.625)/5=0.835$. A filter that guesses has a precision equal to the share of spam, so the baseline is not 0.5 but that share. Some programs join the points by straight lines and get a slightly different area. Say which definition you use.

## When the positives are rare

Suppose a larger filter has a recall of 0.9 and a false positive rate of 0.1. In a mailbox where half of the mail is spam, the precision is 0.9. Now install the same filter where the share of spam $\pi$ is smaller. Of all mails, $0.9\pi$ are caught spam and $0.1(1-\pi)$ are good mails that were marked, so

$$
\mathrm{precision}=\frac{0.9\pi}{0.9\pi+0.1(1-\pi)} .
$$

For $\pi=0.1$ this is 0.5. For $\pi=0.01$ it is $0.009/(0.009+0.099)=0.083$: eleven of twelve mails in the spam folder are good. The filter has not changed. There are just so many good mails that a tenth of them outnumbers all spam.

![Left: one ROC curve, the same for every mailbox. Right: precision-recall curves for 50%, 10% and 1% spam, which fall from 0.9 to 0.5 to 0.08 at recall 0.9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/metrics_prevalence.svg)

Recall and the false positive rate each look at one true class only, so the ROC curve does not depend on the mixture. Its area here is 0.965 in all three mailboxes. That is an advantage if you want to describe the filter, and a trap if you want to know how useful it is in a certain place. Precision answers the second question, and a precision without the share of positives behind it is worthless. This is [Bayes' theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md) at work. The course lesson on [false alarms](https://github.com/djeada/Statistics-Notes/blob/main/course/29-false-alarms-and-detection-performance/theory.md) follows it through a monitoring system.

And accuracy? With 1% spam our filter is right in 90% of the cases. A filter that delivers everything is right in 99%. For rare classes accuracy rewards doing nothing.

## Is the probability true?

If a filter says 0.8, then about 80% of such mails should be spam. This property is called *calibration*. The cost rule for the threshold depends on it, and the AUC cannot see it, since any increasing change of the scores keeps their order.

A metric for probabilities has to make honesty the best policy. Suppose the true probability is $q$ and the filter says $p$. The *log loss* charges $-\log p$ if the mail is spam and $-\log(1-p)$ if not. On average that is

$$
L(p)=-q\log p-(1-q)\log(1-p),\qquad L'(p)=\frac{p-q}{p(1-p)} .
$$

The slope is negative below $q$ and positive above, so the average loss is smallest for $p=q$. The *Brier score*, the mean of $(y-p)^2$ with $y$ equal to 1 or 0, has the same property, because squared error asks for the mean and the mean of $y$ is $q$. The absolute error does not. It asks for the median, which is 0 or 1, and so it rewards a filter that turns every 0.6 into a 1.

For our ten mails the log loss is 0.55 and the Brier score 0.19. The first number means little by itself. Compare it with the 0.69 of a filter that always says 0.5. The log loss punishes certainty: whoever says 0.001 about a mail that turns out to be spam pays 6.9 for it, and whoever says 0 pays infinitely much. The Brier score never charges more than 1.

We simulated 20,000 mails with honest probabilities and then made them more extreme, by multiplying the log-odds $\log\frac p{1-p}$ by 3.

![Share of spam against the stated probability: the calibrated filter follows the diagonal, the overconfident one is too flat, with 16% spam where it says 2% and 83% where it says 98%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/metrics_calibration.svg)

The AUC is the same for both. The log loss rises from 0.50 to 0.71, which is worse than always saying 0.5, although the order of the mails is still excellent. A flat curve like the orange one is typical of models that have learned their training data too well. It can often be repaired by a second small model that is fitted on fresh data and turns the stated probabilities into observed shares.

## In Python

```python
import numpy as np
from sklearn import metrics

spam = np.array([1, 1, 1, 1, 1, 0, 0, 0, 0, 0])
score = np.array([0.95, 0.85, 0.60, 0.40, 0.15, 0.70, 0.30, 0.25, 0.10, 0.05])
marked = score >= 0.5
print(metrics.confusion_matrix(spam, marked))
print("precision", metrics.precision_score(spam, marked), " recall", metrics.recall_score(spam, marked))
print("AUC", metrics.roc_auc_score(spam, score), " AP", round(metrics.average_precision_score(spam, score), 3))
print("log loss", round(metrics.log_loss(spam, score), 3), " Brier", round(metrics.brier_score_loss(spam, score), 3))
```

```text
[[4 1]
 [2 3]]
precision 0.75  recall 0.6
AUC 0.8  AP 0.835
log loss 0.554  Brier 0.192
```

Note that scikit-learn puts the negatives in the first row.

Every metric calculated from a sample is an estimate. Our recall of 0.6 comes from five spam mails, and its exact 95% confidence interval runs from 0.15 to 0.95. For a rare class, count the positives before you believe the second decimal. Intervals for shares are explained under [confidence intervals](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md), and the [bootstrap](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/resampling.md) provides them for AUC and $F_1$.

## Questions

**1.** On test data with 100 positives and 100 negatives a classifier gets TP = 70, FN = 30, FP = 20 and TN = 80. In use there will be 100 positives among 10,100 cases. What precision do you expect there?

<details>
<summary>Answer</summary>

On the test data it is $70/90=0.78$. In use the 10,000 negatives produce $0.2\cdot10{,}000=2000$ false positives, so the precision is $70/2070=0.034$. Recall 0.7 and specificity 0.8 carry over, provided that the cases themselves are similar. Precision, accuracy and $F_1$ do not.

</details>

**2.** An app always predicts the same as app B plus 6 minutes. How do the mean error, the MSE and the correlation between prediction and truth change?

<details>
<summary>Answer</summary>

Every error decreases by 6. The mean error goes from 0.1 to $-5.9$. The MSE is the variance of the errors plus the square of the mean error. The variance stays at $37.3-0.01=37.29$, so the MSE becomes $37.29+34.81=72.1$. The correlation does not change at all. It is blind to a constant shift and to a wrong scale, which makes it a poor metric for predictions.

</details>

**3.** A filter has an AUC of 0.2 on a large test set. Is it useless?

<details>
<summary>Answer</summary>

No. It puts 80% of the pairs in the wrong order. Use one minus the score, and the AUC is 0.8. Most likely somebody has confused the two classes. A useless filter has an AUC near 0.5.

</details>

**4.** What does a constant prediction of the probability, equal to the share $\pi$ of positives, reach in Brier score, and why should every report mention this number?

<details>
<summary>Answer</summary>

A share $\pi$ of the cases costs $(1-\pi)^2$ and the rest $\pi^2$, together $\pi(1-\pi)^2+(1-\pi)\pi^2=\pi(1-\pi)$. For $\pi=0.01$ this is 0.0099. A model with the Brier score 0.0095 looks excellent, but it is hardly better than knowing the share. As with $R^2$, one needs the baseline.

</details>

**5.** Two sellers forecast demand. Unsold bread costs 1 euro a loaf, and a missing loaf costs 3 euros in lost profit. Should they judge forecasts by MAE or by RMSE?

<details>
<summary>Answer</summary>

By neither. Both treat a loaf too many like a loaf too few. Charge 3 for each missing loaf and 1 for each left over. By the argument that led to the median, moving the order up by one loaf pays as long as the probability of selling it is more than $1/4$. So the best order is the 75% quantile of the demand. This is called the *pinball* or quantile loss.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/resampling_and_model_assessment/metrics.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/resampling_and_model_assessment/metrics.ipynb).
