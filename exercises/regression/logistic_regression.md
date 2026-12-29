# Logistic Regression: Exercises

These problems belong to the note [Logistic Regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/logistic_regression.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/regression/logistic_regression.ipynb).

## 1. Seeds in a warm room

Seeds were kept warm for $x$ days, and the model for the probability of germination is $\ln\frac{\hat p}{1-\hat p}=-3+0.5x$ (invented). After how many days is $\hat p=0.5$? What is $\hat p$ after 8 days? Compare the gain from day 2 to day 3 with that from day 6 to day 7. How long does it take from 10% to 90%?

<details>
<summary>Solution</summary>

The log-odds are zero for $x=6$, and there $\hat p=0.5$. After 8 days they are 1, and $\hat p=1/(1+e^{-1})=0.73$.

From day 2 to day 3 the probability rises from 0.12 to 0.18, by 0.06, and from day 6 to day 7 from 0.50 to 0.62, by 0.12. The step on the log-odds scale is 0.5 in both cases, and the odds are multiplied by $e^{0.5}=1.65$. The quick rule of dividing by 4 gives $0.5/4=0.125$, the gain in the middle.

The log-odds of 0.1 and 0.9 are $-2.20$ and 2.20. The distance of 4.39 takes $4.39/0.5=8.8$ days. In general the slope tells how *wide* the transition is, and the point $-\beta_0/\beta_1$ where it lies.

</details>

## 2. A regression with two dots

Of 100 people exposed to a dust, 30 have a cough, and of 100 others 10. Fit a logistic regression with the predictor $x=1$ for exposed and 0 for the others, without a computer. Give the 95% interval for the odds ratio with $\mathrm{SE}(b_1)=\sqrt{\frac1{30}+\frac1{70}+\frac1{10}+\frac1{90}}$. Why can no iteration be necessary?

<details>
<summary>Solution</summary>

Two coefficients for two groups can match any two probabilities. The conditions for the maximum demand that the residuals $y_i-\hat p_i$ add up to zero over all people and over the exposed ones. So the fitted probabilities are the observed shares, 0.10 and 0.30.

For $x=0$ the log-odds are $b_0=\ln\frac{10}{90}=-2.197$. For $x=1$ they are $\ln\frac{30}{70}$, and

```math
b_1=\ln\frac{30/70}{10/90}=\ln3.86=1.350 .
```

The slope is the logarithm of the odds ratio in the table. The standard error is 0.398, so the interval for $\beta_1$ is $1.350\pm0.780$, and for the odds ratio it goes from 1.8 to 8.4.

The method therefore contains the analysis of a table with two rows and two columns. What it adds is that age, smoking and other predictors can join in.

</details>

## 3. Age hardly matters?

In a study of a heart disease the slope for age, in years, is 0.05 with a tiny p-value. The slope for smoking (0 or 1) is 0.7. Somebody concludes: "Smoking is fourteen times as important as age." What is wrong? Compare a person of 30 with one of 70. If the risk at 30 is 2%, what is it at 70?

<details>
<summary>Solution</summary>

The two slopes have different units. The first belongs to one *year*, the second to the whole step from non-smoker to smoker.

One year multiplies the odds by $e^{0.05}=1.05$. Forty years multiply them by $e^{40\cdot0.05}=e^2=7.4$, not by $40\cdot1.05$, and not by $1+40\cdot0.05$ either. Smoking multiplies them by $e^{0.7}=2.0$. Between 30 and 70, age matters far more than smoking.

At 30 the odds are $0.02/0.98=0.0204$. At 70 they are $0.0204\cdot7.4=0.151$, and the risk is $0.151/1.151=0.13$. That is six and a half times the risk at 30, a little less than the factor for the odds. All this assumes that each year counts the same between 30 and 70, which should be checked before one speaks about forty years.

</details>

## 4. Four observations by hand

The data are $x=0,1,2,3$ with $y=0,1,0,1$. Calculate the log-likelihood of the curve with $\beta_0=-1$, $\beta_1=1$, and of the model in which every probability is 0.5. The best curve has $b_0=-1.362$, $b_1=0.908$ and the log-likelihood $-2.347$. Do the data show an influence of $x$?

<details>
<summary>Solution</summary>

The log-odds are $-1,0,1,2$, and the probabilities of $y=1$ are 0.269, 0.5, 0.731 and 0.881. What happened was no, yes, no, yes, so

```math
\ell=\ln0.731+\ln0.5+\ln0.269+\ln0.881=-2.447 .
```

Without any influence $\ell=4\ln0.5=-2.773$. The curve is better, and the best one is better still, but not by much. The largest loss comes from the third observation. The curve expected a success with probability 0.731, and a failure occurred.

The likelihood-ratio statistic is $2\cdot(2.773-2.347)=0.85$, and the chi-square distribution with one degree of freedom gives the p-value 0.36. The data show nothing. With four observations this is no surprise.

</details>

## 5. Proof of a perfect model

A bank has fitted a logistic regression to 100 former customers, of whom 62 paid back their loan. The report says: "The average of the predicted probabilities is 0.62, exactly the share of those who paid. This proves how well the model works." What does it prove?

<details>
<summary>Solution</summary>

Nothing. The first condition for the maximum is $\sum_i(y_i-\hat p_i)=0$. Every logistic regression with an intercept, fitted by maximum likelihood, has an average prediction equal to the share of successes in its own data. This is also true if the predictor is the last digit of the telephone number. A model without any predictor, which gives everybody 0.62, does it too.

Better questions are whether customers with a prediction near 0.9 paid back in about 90% of the cases and those near 0.3 in about 30% (*calibration*), and whether the payers received higher predictions than the others (*discrimination*). Both should be asked with customers who were not used for the fit. The note on [metrics](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/metrics.md) shows how.

On new customers even the average can be wrong, for instance after a rise in unemployment.

</details>

## 6. Coughing or not coughing

In problem 2 a colleague codes the outcome the other way round, 1 for *no* cough. What happens to the coefficients, to the odds ratio and to the fitted probabilities? Compare this with the ratio of the two risks.

<details>
<summary>Solution</summary>

The probability of not coughing is $1-p$, and

```math
\ln\frac{1-p}{p}=-\ln\frac p{1-p}=-\beta_0-\beta_1x .
```

All coefficients change their sign. The odds ratio becomes its reciprocal, $1/3.86=0.26$, and the fitted probabilities are 0.90 and 0.70 instead of 0.10 and 0.30. The two models say the same.

The risk ratio does not behave like this. For coughing it is $0.30/0.10=3$. For not coughing it is $0.70/0.90=0.78$, and that is not one third. "Three times the risk of a cough" and "22% less chance of staying healthy" describe the same table, and the first sounds far more dramatic. This symmetry is a good property of the odds ratio. Its weakness is that hardly anybody can imagine odds.

</details>

## 7. Who gets a tutor?

The model of the note, $-3.722+0.677x$, gives the ten students these probabilities of passing after 1 to 10 hours: 0.05, 0.09, 0.16, 0.27, 0.42, 0.58, 0.73, 0.84, 0.91, 0.95. The students with 1, 2, 3, 5 and 7 hours failed. A school wants to offer tutoring to those at risk. A student who fails without having been offered help costs four times as much as an unnecessary tutor. Below which probability of passing should the school offer help? Compare the costs with those of the threshold 0.5.

<details>
<summary>Solution</summary>

Let a needless tutor cost 1. Without an offer the expected cost is $4(1-p)$, with an offer it is $p$, since the tutor is needless if the student would pass anyway. An offer is better if

```math
p<4(1-p),\qquad\text{that is}\qquad p<0.8 .
```

With the threshold 0.5 the students with up to 5 hours get a tutor. One of the five would have passed (4 hours), and the one with 7 hours fails without help. The cost is $1+4=5$. With the threshold 0.8 the seven students with up to 7 hours get one. Two did not need it (4 and 6 hours), nobody is missed, and the cost is 2.

The model is the same. Only the decision has changed, and it follows from the costs and not from the statistics. The comparison is a little flattering, because the ten students were also used to fit the curve.

</details>
