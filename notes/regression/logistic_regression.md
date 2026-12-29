# Logistic Regression

Ten students have written an examination. We know how many hours each has studied and whether they passed (the data are made up):

| Hours $x$ | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| Passed $y$ | 0 | 0 | 0 | 1 | 0 | 1 | 0 | 1 | 1 | 1 |

More hours help, but they guarantee nothing. One student passed after four hours and one failed after seven. So the sensible question is not *whether* somebody with seven hours passes, but with what *probability*.

One could treat 0 and 1 as numbers and fit a [straight line](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md). It is $-0.13+0.115x$.

![The ten outcomes at 0 and 1 with a straight line that leaves the range from 0 to 1 and an S-shaped logistic curve that stays inside](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/logistic_regression_fit.svg)

For one hour the line predicts a probability of $-0.02$, and for ten hours $1.02$. Probabilities do not work like that. The tenth hour cannot bring as much as the sixth if one already passes almost certainly. *Logistic regression* bends the line so that it approaches 0 and 1 without ever reaching them. (Between about 0.2 and 0.8 the two hardly differ, and there a straight line is an honest and simple alternative.)

## Odds

We need a scale for probabilities that has no ends. The first step are the *odds*, the probability that something happens divided by the probability that it does not:

$$
\text{odds}=\frac p{1-p} .
$$

With $p=0.8$ the odds are $0.8/0.2=4$, or "4 to 1". Odds run from 0 to infinity. Their logarithm runs from minus infinity to infinity and treats success and failure alike:

| $p$ | 0.1 | 0.2 | 0.5 | 0.8 | 0.9 |
|---|--:|--:|--:|--:|--:|
| odds | 0.11 | 0.25 | 1 | 4 | 9 |
| log-odds | −2.20 | −1.39 | 0 | 1.39 | 2.20 |

On this scale a straight line can do no harm. This is the model:

$$
\ln\frac{p(x)}{1-p(x)}=\beta_0+\beta_1x .
$$

The log-odds are also called the *logit* of $p$. Solve for $p$, and the S-shaped *logistic function* appears:

$$
p(x)=\frac{e^{\beta_0+\beta_1x}}{1+e^{\beta_0+\beta_1x}}=\frac1{1+e^{-(\beta_0+\beta_1x)}} .
$$

## Which curve fits best?

Least squares is not the natural measure here. The outcomes are zeros and ones, and their variance $p(1-p)$ is not the same everywhere. Instead we ask for each curve: how probable does it make what actually happened? The curve for which this *likelihood* is largest wins. (The idea of maximum likelihood is introduced in [point estimation](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md).)

Let $p_i$ be the probability that the curve gives to student $i$. If the student passed, the curve has predicted this with probability $p_i$, otherwise with $1-p_i$. Both cases fit into one expression, $p_i^{y_i}(1-p_i)^{1-y_i}$, because one of the exponents is always 0. If the students are independent, the probabilities are multiplied:

$$
L(\beta_0,\beta_1)=\prod_{i=1}^np_i^{y_i}(1-p_i)^{1-y_i} .
$$

The logarithm turns the product into a sum and has its maximum at the same place. It also simplifies nicely. Write $\eta_i=\beta_0+\beta_1x_i$ for the log-odds of student $i$. Since $\ln p_i-\ln(1-p_i)=\eta_i$ and $1-p_i=1/(1+e^{\eta_i})$,

$$
\ell=\sum_i\bigl[y_i\ln p_i+(1-y_i)\ln(1-p_i)\bigr]=\sum_i\bigl[y_i\eta_i-\ln(1+e^{\eta_i})\bigr] .
$$

The derivative of $\ln(1+e^\eta)$ is $e^\eta/(1+e^\eta)$, which is $p$ again. So each student contributes $y_i-p_i$ to the derivative with respect to $\eta_i$, and the chain rule gives the conditions for a maximum:

$$
\frac{\partial\ell}{\partial\beta_0}=\sum_i(y_i-p_i)=0,\qquad\frac{\partial\ell}{\partial\beta_1}=\sum_ix_i(y_i-p_i)=0 .
$$

They look like those of least squares: the residuals add up to zero, also when weighted with $x$. The first says that the fitted probabilities add up to the number of students who passed. But $p_i$ is a curved function of the coefficients, and there is no formula for the solution. One has to approach it step by step.

Fortunately there is only one hill to climb. The second derivative of each term with respect to $\eta_i$ is $-p_i(1-p_i)$, never positive. The log-likelihood curves downwards everywhere and has no side peaks.

## The ten students by hand

Our data are symmetric. Exchange hours $x$ for $11-x$ and passing for failing, and the same table results. The best curve must share this symmetry, so it passes through $p=0.5$ at $x=5.5$, and $\eta_i=b(x_i-5.5)$. Only the slope $b$ is left to be found.

*Newton's method* starts at some value, replaces $\ell$ by the parabola with the same slope and curvature there, and jumps to the top of the parabola. Start with $b=0$, where every $p_i=0.5$. The derivative is

$$
\sum_i(x_i-5.5)(y_i-0.5)=(4+6+8+9+10)-5\cdot5.5=9.5 ,
$$

because the deviations $x_i-5.5$ add up to zero and only those who passed remain. The curvature is $-\sum_i(x_i-5.5)^2p_i(1-p_i)=-82.5\cdot0.25=-20.6$. The jump leads to $b=9.5/20.6=0.461$. The next steps, each with new probabilities, give 0.628, 0.674, 0.677 and 0.677. The intercept is $-5.5\cdot0.6767=-3.722$:

$$
\ln\frac{\hat p}{1-\hat p}=-3.722+0.677x .
$$

```python
import numpy as np
import statsmodels.api as sm

hours = np.arange(1, 11)
passed = np.array([0, 0, 0, 1, 0, 1, 0, 1, 1, 1])
fit = sm.Logit(passed, sm.add_constant(hours)).fit(disp=False)
print("coefficients:   ", fit.params.round(3))
print("standard errors:", fit.bse.round(3))
print("log-likelihood: ", round(fit.llf, 3), " without hours:", round(fit.llnull, 3))
```

```text
coefficients:    [-3.722  0.677]
standard errors: [2.348 0.398]
log-likelihood:  -4.335  without hours: -6.931
```

(Be careful with scikit-learn: its `LogisticRegression` adds a penalty by default, which makes the slope smaller.)

For seven hours the log-odds are $-3.722+7\cdot0.6767=1.015$ and the probability is $1/(1+e^{-1.015})=0.73$. The student with seven hours failed nevertheless. That does not refute the model. It expects such a student to fail in about one of four cases.

## Reading the slope: odds ratios

One hour more adds 0.677 to the log-odds. So it *multiplies the odds* by $e^{0.677}=1.97$. This factor is the *odds ratio*. In our example each hour roughly doubles the odds of passing, whether it is the second or the tenth. That is what the straight line for the log-odds means.

It does not double the probability. The effect on the probability depends on where one stands. If the odds are multiplied by $a$, the probability $p$ becomes

$$
\frac{ap}{1-p+ap} .
$$

![Probability before and after the odds are doubled: 0.1 becomes 0.18, 0.5 becomes 0.67, 0.9 becomes 0.95](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/logistic_regression_odds.svg)

From 0.1 it rises by 8 points, from 0.5 by 17 and from 0.9 by 5. In the example the sixth hour raises the probability from 0.42 to 0.58, but the tenth only from 0.91 to 0.95. The curve is steepest in the middle, where its slope is $\beta_1p(1-p)=\beta_1/4$. This gives a quick rule: *divide the coefficient by 4* to get the largest change in probability per unit, here $0.677/4=0.17$.

Newspapers like to turn an odds ratio of 2 into "twice as likely". For rare events this is nearly right: 0.010 becomes 0.0198. For frequent ones it is wrong. From 0.5 to 0.67 is a factor of 1.33.

## How sure are we?

The curvature of the log-likelihood shows how sharply the data determine the slope. A pointed hill excludes the neighbouring values, a flat one does not. The inverse of the curvature at the top is the estimated variance of $b$. Here the curvature is 6.32, so the estimated standard error is $1/\sqrt{6.32}=0.398$. In general one inverts the matrix $X^TWX$, where $X$ is the design matrix as in [multiple regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md) and $W$ is diagonal with the entries $p_i(1-p_i)$.

Programs use it for the *Wald test*, $z=0.677/0.398=1.70$ with the p-value 0.089, and the interval $0.677\pm1.960\cdot0.398$ from $-0.10$ to $1.46$.

A second way compares the likelihoods themselves. Without any influence of the hours, every student has the probability 0.5 and $\ell=10\ln0.5=-6.931$. The best curve reaches $-4.335$. Twice the difference, $5.19$, follows approximately a [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) with one degree of freedom if the slope is really 0. This *likelihood-ratio test* gives the p-value 0.023.

![Left: log-likelihood of the ten students against the slope, with its maximum at 0.677 and a lopsided 95 percent interval; right: for separated data the log-likelihood rises for ever](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/logistic_regression_likelihood.svg)

Why do the two disagree? The left panel shows it. The hill is lopsided and falls more steeply towards 0 than towards large slopes. The Wald test replaces it by a symmetric parabola. The likelihood interval contains all slopes whose log-likelihood is at most $3.84/2=1.92$ below the top. It runs from 0.08 to 1.81, or from 1.08 to 6.1 for the odds ratio. In large samples both methods agree. In small ones trust the likelihood ratio more, but not too much, since the chi-square distribution is also only an approximation. In any case ten students tell little: an hour may multiply the odds by 1.1 or by 6.

## More than one predictor

The students had also taken practice exams, in the same order 0, 1, 2, 3, 0, 2, 3, 1, 4 and 2. As in linear regression we simply add a term,

$$
\ln\frac{\hat p}{1-\hat p}=-4.530+0.618x_1+0.613x_2 .
$$

![Hours and practice exams of the ten students with the lines on which the predicted probability is 0.1, 0.3, 0.5, 0.7 and 0.9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/logistic_regression_two_predictors.svg)

Among students with the same number of practice exams, an hour multiplies the odds by $e^{0.618}=1.86$. Among students with the same number of hours, a practice exam multiplies them by $e^{0.613}=1.85$. For 5 hours and 2 exams the model gives the log-odds $-4.530+3.090+1.226=-0.214$ and the probability 0.45.

Is the second predictor needed? The log-likelihood rises from $-4.335$ to $-4.034$. Twice the difference is 0.60 and the p-value 0.44. The data do not show that practice exams help beyond the hours. They do not show the opposite either, for the standard error of 0.84 leaves room for large effects.

All that was said about [confounding and collinearity](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md) applies here, too. But one thing is new. In linear regression a coefficient stays the same if one adds a predictor that is uncorrelated with the others. In logistic regression it generally moves away from zero (question 2). Odds ratios from studies with different sets of predictors are therefore not directly comparable.

## When it fails

*Separation.* Suppose that everybody with more than five hours had passed and everybody else had failed. One would expect a perfect fit, but there is none. The steeper the curve, the better it describes the data, and the log-likelihood approaches 0 without reaching it (right panel above). The estimate is infinite. A program stops at some large slope with a giant standard error, sometimes with a warning. This is common in small samples with several predictors, where a combination of them may separate the groups although no single one does. A penalty on large coefficients, as in [validation and model selection](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md), or an exact method then gives a finite answer. It answers a slightly different question.

*The log-odds are not a straight line.* If too much studying the night before does harm, one needs $x^2$ or another shape. A plot of zeros and ones hardly shows this. Form groups with similar $x$ and compare the observed share in each with the prediction.

*Dependent observations.* Ten attempts of one student are not ten students.

*The proportion of ones was chosen.* Studies of a rare disease often take, say, 100 ill and 100 healthy people. Then the odds of being ill are inflated by a constant factor, the ratio of the two sampling rates. The logarithm of the factor is added to $\beta_0$, and the slopes stay as they are. That the odds ratio survives this sort of sampling is one reason why medicine uses it so often. The predicted probabilities do not survive it (question 4).

## From probabilities to decisions

The model gives a probability. To turn it into "pass" or "fail" one must choose a threshold, and 0.5 is only a habit. If overlooking a case is worse than a false alarm, the threshold should be lower. How to judge the resulting decisions with precision, recall and the ROC curve, and how to check if the probabilities themselves are right, is explained in the note on [metrics](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/metrics.md).

For more than two outcomes there are two extensions. *Multinomial* regression handles categories without order, such as car, train and bicycle. It chooses one as the reference and fits separate coefficients for the log-odds of each other category against it. *Ordinal* regression handles ordered ones, such as poor, fair and good. It models the odds of being at or below each level, with one common slope and a separate intercept for each step.

## Questions

**1.** A newspaper writes that a course makes students "three times as likely" to pass, because the odds ratio is 3. Without the course 40 percent pass. What is the right statement?

<details>
<summary>Answer</summary>

The odds rise from $0.4/0.6=0.667$ to 2, so the probability becomes $2/3$. That is 1.67 times as likely, not three times, and an increase of 27 percentage points. With a base rate of 40 percent, three times as likely is not even possible.

</details>

**2.** In beginners, training raises the success rate from 0.10 to 0.25, in advanced players from 0.75 to 0.90. Each group makes up half of those with and half of those without training. Calculate the odds ratios for each group and for all together.

<details>
<summary>Answer</summary>

Beginners: the odds rise from $1/9$ to $1/3$. Advanced: from 3 to 9. The odds ratio is 3 in both. Together the rate rises from $0.425$ to $0.575$, and the odds ratio is $(0.575/0.425)^2=1.83$. There is no confounding, since the level is unrelated to training. An average of S-curves is flatter than each of them. So 3 and 1.83 are both right, one for a player of known level and one for the whole population.

</details>

**3.** The output of a program shows a slope of 38 with a standard error of 5900 and a p-value of 0.99. A colleague deletes the predictor because it is "not significant". Is that wise?

<details>
<summary>Answer</summary>

Such numbers are the signature of separation. The predictor may be the best of all, since it divides the outcomes perfectly. The likelihood has no maximum, the parabola of the Wald test is meaningless, and so is the p-value. A plot of the outcome against the predictor will show it. The likelihood-ratio test still works: compare the log-likelihood, here nearly 0, with that of the model without the predictor.

</details>

**4.** A study with 100 ill and 100 healthy people estimates a probability of 0.5 for a certain patient. In the population one person in 1000 is ill. What is the patient's probability?

<details>
<summary>Answer</summary>

In the population there are 999 healthy people for each ill one, in the study one. The study has inflated the odds by the factor 999. The patient's odds are not 1 but $1/999$, which gives the probability 0.001. In the model this means subtracting $\ln999=6.9$ from the intercept. The slopes and odds ratios need no correction.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/regression/logistic_regression.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/regression/logistic_regression.ipynb).
