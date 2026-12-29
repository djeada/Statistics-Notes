# Randomness and Trend Tests

These are ten yearly flows of the Nile at Aswan, from 1894 to 1903, in units of $10^8$ cubic meters:

1250, 1260, 1220, 1030, 1100, 774, 840, 874, 694, 940.

Does it matter in which order they stand? If not, the order can be forgotten, and the best forecast for the next year is a mean. If it does, there is something to model. The same question comes back after modeling. The residuals of a good model should be noise, and if their order still tells something, the model has missed it.

All tests in this note answer the question in the same way. Suppose the order does not matter. Then every arrangement of the ten numbers was equally likely, all $10!=3{,}628{,}800$ of them. Pick a feature of the arrangement, find out by counting how it is distributed over all arrangements, and see whether the actual one is unusual. Only the feature differs from test to test, and with it the kind of order that a test can see.

## Turning points

![The ten flows with their median 985: five years above it, then five below; six of the eight inner points are peaks or valleys](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/randomness_tests_ten.svg)

A turning point is a value that is higher than both neighbors or lower than both. Here there are six: 1895, 1897, 1898, 1899, 1901 and 1902. Is that many or few?

Take three neighboring values without ties. They can stand in six orders, all equally likely. The middle one is a turning point if it is the largest or the smallest of the three, and this is so in four of the six. So each of the $n-2$ inner points is a turning point with probability $\frac23$, and the expected number is

$$
E(T)=\frac{2(n-2)}3 .
$$

For the variance we need to know how neighboring points influence each other. Among the 24 orders of four values, both inner points are turning points in 10, so the covariance of neighbors is $\frac{10}{24}-\frac49=-\frac1{36}$. For points two steps apart one counts 54 of the 120 orders of five values, which gives $\frac{54}{120}-\frac49=\frac1{180}$. Points further apart have no value in common and are independent. Each point alone has the variance $\frac23\cdot\frac13=\frac29$. Add up:

$$
\mathrm{Var}(T)=\frac29(n-2)-\frac2{36}(n-3)+\frac2{180}(n-4)=\frac{16n-29}{90}.
$$

For ten values that is 5.33 expected turning points with a standard deviation of 1.21. We found 6. A random order has that many or more in 45% of the cases. This test sees nothing special.

## Runs

Now mark each value as above (+) or below (−) the median 985. The sequence is + + + + + − − − − −. A *run* is an unbroken stretch of equal signs, and here there are only two.

In a random order each arrangement of the five plus and five minus signs is equally likely, and there are $\binom{10}5=252$ of them. Just two have two runs, all plus first or all minus first. So the probability of so few runs is $2/252=0.008$. This test sees a lot.

In general, let $a$ values be above and $b$ below, with $n=a+b$. Two neighbors have different signs with probability $\frac{2ab}{n(n-1)}$, and each change starts a new run. There are $n-1$ pairs of neighbors, so

$$
E(R)=1+\frac{2ab}n,\qquad \mathrm{Var}(R)=\frac{2ab(2ab-n)}{n^2(n-1)} .
$$

Too few runs mean that high values stay together and low ones too. Too many mean that the series jumps to and fro.

## Trend

A trend would show in the correlation between the values and the time. We replace the values by their ranks, so that a single extreme year cannot decide everything. The ranks of our ten flows, from the smallest to the largest, are 9, 10, 8, 6, 7, 2, 3, 4, 1, 5. Without ties, the rank correlation (Spearman's) can be calculated from the differences between rank and position:

$$
\hat\rho_s=1-\frac{6\sum(\text{rank}-\text{position})^2}{n(n^2-1)}=1-\frac{6\cdot298}{10\cdot99}=-0.81 .
$$

If the order is random, this is the correlation between $1,\dots,n$ and a shuffled $1,\dots,n$. Its mean is 0 and its variance exactly $1/(n-1)$, so the standard deviation is $\frac13$ for ten values. A correlation of $-0.81$ or stronger, in either direction, occurs in 0.7% of all orders.

![Distributions over all orders of ten values: 6 turning points are in the middle, 2 runs and a rank correlation of minus 0.81 are at the edge](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/randomness_tests_null.svg)

The same ten numbers, three answers. (The two small p-values should not be taken at face value. We picked these ten years because we knew that something happened in the middle. They are here to be counted by hand.)

## Autocorrelation: the Ljung-Box statistic

The [autocorrelation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) $\hat\rho(h)$ measures how values $h$ steps apart move together. To test many lags at once, one could add up the squares. But how large would they be for pure noise?

For independent normal values with mean 0 there is an exact answer. Divide the series by its length $\sqrt{\sum x_t^2}$ and call the result $u_t$. Then $\sum u_t^2=1$, the direction of $u$ is purely random, and

$$
\hat\rho(h)=\sum_{t=1}^{n-h}u_tu_{t+h}.
$$

This is a sum of $n-h$ products. They have mean zero and are uncorrelated, since every $u_t$ could as well have the opposite sign. So the variance is $n-h$ times $E(u_1^2u_2^2)$. To find this number, square the equation $\sum u_t^2=1$. On the left there are $n$ terms $u_t^4$ and $n(n-1)$ terms $u_s^2u_t^2$. For normal variables the fourth power has three times the expectation of the mixed product. So $\bigl(3n+n(n-1)\bigr)E(u_1^2u_2^2)=1$, and

$$
\mathrm{Var}\bigl(\hat\rho(h)\bigr)=\frac{n-h}{n(n+2)} .
$$

Now divide each squared autocorrelation by its variance and add the first $m$ of them:

$$
Q=n(n+2)\sum_{h=1}^m\frac{\hat\rho(h)^2}{n-h}.
$$

This is the Ljung-Box statistic. The strange factors have a simple purpose: each term has the expected value 1, so noise gives $Q\approx m$. In long series the $\hat\rho(h)$ are nearly normal and nearly independent, and then $Q$ follows the [chi-square distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) with $m$ degrees of freedom. The older Box-Pierce statistic $n\sum\hat\rho(h)^2$ uses $1/n$ for all variances, which is too large, so its values are too small in short series.

For a test, $m$ should be large enough to reach the lags that matter and small enough not to bury them among useless ones. About 10 is common, two full periods if there is a season, and not more than a fifth of $n$.

The mean was subtracted from our data, and they need not be normal. For a hundred values this makes little difference, as the simulations below show.

## A hundred years of the Nile

The complete record from 1871 to 1970 has 100 values. For so many, the counts are practically normal, and $z=(\text{count}-\text{mean})/\text{standard deviation}$ will do.

| Statistic | Random order | Nile | p-value | Without the step | p-value |
| --- | ---: | ---: | ---: | ---: | ---: |
| turning points | 65.3 ± 4.2 | 66 | 0.87 | 66 | 0.87 |
| runs | 51 ± 5.0 | 30 | 0.00002 | 44 | 0.16 |
| rank correlation with time | 0 ± 0.10 | −0.44 | 0.00001 | 0.03 | 0.78 |
| Ljung-Box, 10 lags | 10 ± 4.5 | 88.1 | below 0.00001 | 13.0 | 0.23 |

Look at the first column of p-values. By the turning points the record is perfectly random. The other three tests say that this is out of the question.

And which order did they find? The rank test says "trend". The Ljung-Box test says "autocorrelation", with $\hat\rho(1)=0.50$ alone contributing 25.6 to $Q$. Both are misleading. Up to 1898 the mean flow was 1098, from 1899 on it was 850. The level fell once, and it stayed there. If we subtract from each part its own mean, nothing remarkable is left (the columns on the right).

So a rejection says that *something* is there. It does not say what. Whoever had fitted an autoregressive model here because Ljung-Box rejected, or a falling line because of the rank test, would have described a sudden step by a wrong mechanism. Look at the [plot](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/time_series.md) first.

## Residuals have fewer degrees of freedom

Suppose we have fitted an AR(2) model and test its residuals. The coefficients were chosen so that the residuals are as small as possible, and for this they must be nearly uncorrelated with the two preceding values. So the first two residual autocorrelations are not as variable as in noise: they have been pushed toward zero by the fit. In 10,000 simulated series of length 200 with a correct AR(2) model, their standard deviations were 0.31 and 0.47 of the value for noise. At the lags 3 to 5 the share was between 0.85 and 0.96.

![Left: for noise the simulated Ljung-Box statistics follow the chi-square curve with 10 degrees of freedom. Right: for residuals of a fitted AR(2) model they lie further left and follow the curve with 8](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/randomness_tests_degrees.svg)

As in regression, each estimated coefficient costs a degree of freedom. For the residuals of an ARMA($p,q$) model one uses $m-p-q$. A mean or constant does not count, seasonal AR and MA terms do. The simulation shows what happens otherwise. All models were right, so 5% should be rejected:

| Lags $m$ | rejected with $m$ degrees of freedom | with $m-2$ |
| ---: | ---: | ---: |
| 3 | 0.5% | 5.3% |
| 5 | 1.1% | 4.8% |
| 10 | 1.8% | 4.6% |
| 20 | 2.8% | 5.1% |

Without the correction the test is too kind to the model, most of all with few lags. Programs do not know where the series comes from, so you have to tell them:

```python
from statsmodels.stats.diagnostic import acorr_ljungbox

acorr_ljungbox(residuals, lags=[10], model_df=2)   # the default is model_df=0
```

If the model also contains other explanatory variables together with lagged values of $x_t$, the simple correction is not enough. Then use the Breusch-Godfrey test (`acorr_breusch_godfrey`), which repeats the regression with lagged residuals as additional variables.

## What each test can see

The table comes from simulated series of 100 values. In each row the order matters in a different way, except in the first. The numbers say how often a test at the level 5% notices it.

![Table of rejection rates: turning points and runs react to autocorrelation at lag 1, the rank test to slope and step, Ljung-Box with 20 lags to a dependence at lag 12, only the test of the squares to volatile periods](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/randomness_tests_power.svg)

Read the rows. If each value carries over 30% of the last one, Ljung-Box with 5 lags finds it in 58% of the cases, the runs test in 49%, the turning points in 27%. If the dependence sits at lag 12 only, five lags are blind to it and 20 lags find it. A gentle slope is a matter for the rank test, which finds it in 80%, while no other test gets beyond 22%. For a step in the middle the rank test is excellent too, although it was made for trends.

The last row is a series without any autocorrelation, but with calm and restless periods, as in [financial returns](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/financial_time_series_models.md). Here one applies the Ljung-Box statistic to the *squares* of the deviations (McLeod and Li). A large deviation of either sign gives a large square, so the squares are correlated when the restless times come in groups. For residuals of an ARMA model this version needs no correction of the degrees of freedom. Note that the ordinary Ljung-Box test with 5 lags also rejects in 18% of these series, although their autocorrelations are zero. The variance formula above was derived for independent values, and these are uncorrelated but not independent.

Why not simply use all tests? Because each has its own chance of a false alarm. For six independent tests it adds up to $1-0.95^6=0.26$, more than one in four. In the simulated noise at least one of our six rejected in 25% of the series. So decide beforehand what you are afraid of, and choose the test that sees it. After a fit of the mean this is Ljung-Box on the residuals. Before trusting the intervals it is the test of the squares. The turning points, the weakest of all here, are useful mainly because one can count them in a plot.

## Questions

**1.** The signs relative to the median are + + − − + − −. How many runs are there, how many does one expect, and is this suspicious?

<details>
<summary>Answer</summary>

Four runs: ++, −−, +, −−. With three plus and four minus signs one expects $1+2\cdot3\cdot4/7=4.43$. Of the $\binom73=35$ arrangements 19 have at most four runs, a share of 54%. It could not be more ordinary.

</details>

**2.** After fitting an ARMA(1,1) model, the Ljung-Box statistic with 10 lags is 17.0. Your program prints $p=0.074$. Are the residuals in order?

<details>
<summary>Answer</summary>

The program compared with 10 degrees of freedom. Two coefficients were estimated, so 8 are right, and then $p=0.030$. At the level 5% something is left in the residuals. Draw their autocorrelations to see at which lags.

</details>

**3.** An archive has rounded the 100 Nile flows to hundreds. The number of turning points falls from 66 to 44, and $z=-5.1$. Has the rounding created persistence?

<details>
<summary>Answer</summary>

It has created ties. In 23 cases two neighboring years now have the same value, and equal neighbors are not a turning point by the definition above. The calculation $4/6=2/3$ assumed that there are no ties. So the test rejects because an assumption is violated, and the Nile is not to blame. With heavily rounded data or counts, do not use this test.

</details>

**4.** The residuals of a model for 100 values give a Ljung-Box p-value of 0.30. The author writes: "The residuals are white noise." What do you say?

<details>
<summary>Answer</summary>

The test did not find a correlation, but it could easily have missed one. In the simulation it overlooked an autocorrelation of 0.3 in 42% of the series of this length. And it looks only for correlation, only at the lags that were included. Volatile periods or a dependence at the seasonal lag could remain. "We found no autocorrelation up to lag 10" is what can be said.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/modeling_and_diagnostics.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/randomness_tests.ipynb).
