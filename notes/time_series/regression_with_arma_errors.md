# Regression with ARMA Errors

On the same day of nine successive years somebody measured how deep the water stands in a village well, in centimetres below a mark on the wall (made-up numbers):

```text
34  31  31  35  46  48  49  44  42
```

Is the water sinking? A straight line through the nine points falls by 2 cm a year, and the [regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md) output calls this significant, with $p=0.019$. But look at how the points lie around the line.

![Left: nine depths with a fitted line that falls by 2 cm a year. Right: the residuals 2, -3, -5, -3, 6, 6, 5, -2, -6 form long runs of equal sign](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/regression_with_arma_errors_well.svg)

They do not jump around it at random. Three low values follow each other, then three high ones. A wet winter fills the ground for more than one year, so a well that is too full this year will probably be too full next year. The formula behind $p=0.019$ assumes that every year brings news of its own. Here it does not, and nine such years tell us less than nine independent ones.

This note measures how much less, shows how to notice the problem, and gives two remedies: correct the standard error, or put the memory of the errors into the model.

## Two kinds of error

Write the depth as a line plus an error, and let the error have a memory:

$$
y_t=\beta_0+\beta_1x_t+u_t,\qquad u_t=\phi u_{t-1}+w_t .
$$

Here $x_t$ is the year $1,\ldots,9$. The *regression error* $u_t$ is the distance from the true line. It follows an [AR(1) model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md): the share $\phi$ of the last error is still there, and the *innovation* $w_t$ is added. Only the $w_t$ are white noise, independent of everything before.

The difference is easy to see in the last year. Its residual is $-6$, and the one before was $-2$. If $\phi=0.5$, then $-1$ of the $-6$ could have been predicted, and only $-5$ was new.

## What the memory does to the standard error

The least squares slope is a weighted sum of the observations. With $S_{xx}=\sum(x_t-\bar x)^2$ its error is

$$
b_1-\beta_1=\sum_tc_tu_t,\qquad c_t=\frac{x_t-\bar x}{S_{xx}} .
$$

If the predictor has nothing to do with the errors, the average of this is 0. The slope is still unbiased. Its variance is the double sum of all $c_sc_t\mathrm{Cov}(u_s,u_t)$. For independent errors only the terms with $s=t$ remain, and they add up to the familiar $\sigma_u^2/S_{xx}$. With a memory the other terms stay. Sort them by the distance $h$ between $s$ and $t$, and write $\rho(h)$ for the autocorrelation of the errors and $r_x(h)$ for that of the predictor:

$$
\mathrm{Var}(b_1)=\frac{\sigma_u^2}{S_{xx}}\Bigl[1+2\sum_{h\geq1}\rho(h)r_x(h)\Bigr] .
$$

The bracket is the factor by which the usual formula is wrong. It contains a *product*. Correlated errors do harm only if the predictor is correlated in time as well.

For AR(1) errors $\rho(h)=\phi^h$. If the predictor is AR(1) with the coefficient $a$, the geometric series gives the factor $(1+a\phi)/(1-a\phi)$. A predictor that changes slowly, like the year itself, behaves almost as $a=1$, and the factor becomes

$$
\frac{1+\phi}{1-\phi}.
$$

For $\phi=0.6$ this is 4. The true standard error is twice the printed one, and 100 years with such errors say as much about a trend as 25 independent years. (For a trend over exactly 100 years the double sum gives 3.78, because the longest distances are missing.)

![Histogram of 10,000 simulated slopes with true slope zero; the bell curve claimed by the usual standard error is only half as wide](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/regression_with_arma_errors_slopes.svg)

The figure shows 10,000 simulated series of 100 years without any trend and with $\phi=0.6$. The slopes scatter around zero, but twice as widely as the usual standard error says. A slope that should look significant in 5% of the series does so in 32% of them. This is the danger: not a wrong line, but too much confidence in it. The next figure repeats the experiment for other values of $\phi$. (HAC and GLS are the two remedies that we discuss below.)

![False alarms at the 5% level against the memory of the errors: for a time trend the usual test rises to 65%, HAC to 43% and GLS to 19%; for a white noise predictor all stay close to 5%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/regression_with_arma_errors_false_alarms.svg)

On the right, the predictor is white noise, and the usual test is right for every $\phi$, just as the product in the formula says. Time series regressions seldom are so lucky. Incomes, temperatures and prices all change slowly.

If both the predictor and the errors are [random walks](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md), the sum in the bracket never settles, and longer series make the matter worse. [Lesson 14](https://github.com/djeada/Statistics-Notes/blob/main/course/14-spurious-correlation-and-autocorrelation/theory.md) of the course shows such spurious regressions.

## Noticing it: the Durbin-Watson statistic

Neighbouring residuals that resemble each other have small differences. The Durbin-Watson statistic compares the squared differences with the squared residuals:

$$
d=\frac{\sum_{t=2}^{n}(e_t-e_{t-1})^2}{\sum_{t=1}^{n}e_t^2} .
$$

For the well the differences are $-5,-2,2,9,0,-1,-7,-4$ with the squares $25+4+4+81+0+1+49+16=180$. The squared residuals add up to 184. So $d=180/184=0.98$.

Multiply out the numerator to see what is a normal value. It contains the sum of the squares twice (apart from the two ends) and minus twice the sum of the products $e_te_{t-1}$. Therefore

$$
d\approx2(1-r_1),
$$

where $r_1$ is the autocorrelation of the residuals at lag 1. Independent errors give values near 2, positive correlation gives values towards 0, and negative correlation values towards 4. For a line through nine points with independent errors, a value of 0.98 or less has a probability of just 0.9% (simulated). The memory in the well is no accident.

The statistic sees only the first lag. Plot the [autocorrelation function](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) of the residuals as well, and test several lags together with the [Ljung-Box test](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/randomness_tests.md). And if yesterday's $y$ is among the predictors, $d$ is pulled towards 2 and no longer gives a warning.

## Remedy one: remove the memory

If we knew $\phi$, we could undo it. Subtract $\phi$ times last year's equation from this year's:

$$
y_t-\phi y_{t-1}=\beta_0(1-\phi)+\beta_1(x_t-\phi x_{t-1})+w_t .
$$

The right side ends in $w_t$, which is white noise. So the usual regression is allowed again, for the transformed data. Both sides have to be transformed, and the intercept that comes out is $\beta_0(1-\phi)$.

Estimate $\phi$ from the residuals, by regressing each one on the one before. The products of neighbours are $-6+15+15-18+36+30-10+12=74$, and the squares of the first eight residuals add up to 148:

$$
\hat\phi=\frac{74}{148}=0.5 .
$$

Now take half of last year's value from each value. The transformed years are $2-0.5=1.5$, then $3-1=2$, and so on.

| Year | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| $x_t-0.5x_{t-1}$ | 1.5 | 2 | 2.5 | 3 | 3.5 | 4 | 4.5 | 5 |
| $y_t-0.5y_{t-1}$ | 14 | 15.5 | 19.5 | 28.5 | 25 | 25 | 19.5 | 20 |

The line through these eight points has the slope $18.75/10.5=1.79$ with the standard error 1.49. Its intercept is 15.07, so $\hat\beta_0=15.07/0.5=30.1$. The t statistic is 1.20. This is the *Cochrane-Orcutt* method. One can calculate new residuals from the new line, estimate $\phi$ again, and repeat until nothing changes.

We have paid with the first year, which has no predecessor. For a trend this is expensive, because the end points say the most about a slope. But year 1 can be kept. The error $u_1$ has the variance $\sigma_w^2/(1-\phi^2)$, more than the other rows. Multiply the whole first row by $\sqrt{1-\phi^2}=0.866$, and it has the same variance as the rest. With this ninth row (the *Prais-Winsten* method) the slope is 1.56 with a standard error of 0.86, and $p=0.11$.

So the honest answer about the well is: perhaps. The data are compatible with a decline of 3 cm a year and with none at all. The first analysis claimed to know more than it did.

### The same thing with matrices

*Generalized least squares* (GLS) is the general form of this trick. If the errors have the covariance matrix $\Sigma$, then

$$
\hat\beta=(X^\top\Sigma^{-1}X)^{-1}X^\top\Sigma^{-1}y
$$

is the best linear unbiased estimator. For AR(1) errors the entries of $\Sigma$ are proportional to $\phi^{|s-t|}$, and the formula does exactly what we did with nine rows:

```python
import numpy as np
import statsmodels.api as sm

t = np.arange(1, 10)
depth = np.array([34, 31, 31, 35, 46, 48, 49, 44, 42])
X = sm.add_constant(t)
gaps = np.abs(np.subtract.outer(t, t))

models = {"OLS": sm.OLS(depth, X), "GLS": sm.GLS(depth, X, sigma=0.5**gaps)}
for name, model in models.items():
    fit = model.fit()
    print(f"{name}: slope {fit.params[1]:.2f}, SE {fit.bse[1]:.2f}, p = {fit.pvalues[1]:.3f}")
```

```text
OLS: slope 2.00, SE 0.66, p = 0.019
GLS: slope 1.56, SE 0.86, p = 0.114
```

"Best" means the smallest variance, and the gain depends on the predictor once more. For a trend it is small. With $\phi=0.8$ and 100 observations the variance of the GLS slope is 92% of that of ordinary least squares. For a white noise predictor it is only about 24%. There the usual standard error was right, but it was the right standard error of a wasteful estimate.

Even GLS does not hold its level when the memory is long. In the simulation it gives 12% false alarms at $\phi=0.8$ and 19% at $\phi=0.9$. The reason is $\hat\phi$. A fitted line follows the errors a little, so the residuals look less correlated than the errors were, and $\hat\phi$ comes out too small. For 100 years and $\phi=0.9$ it averages 0.83. For nine years it is almost useless: with a true $\phi$ of 0.5 the estimates scatter around 0. That our well shows 0.5 suggests that its real memory is longer still, and the p-value of 0.11 is, if anything, too small.

## Remedy two: a standard error that allows for the memory

Sometimes the slope from ordinary least squares is good enough and only its standard error has to be repaired. Then we do not need a model for the errors. Take the double sum for the variance and put in the residuals. With $s_t=(x_t-\bar x)e_t$ the *Newey-West* estimate is

$$
\widehat{\mathrm{Var}}(b_1)=\frac{1}{S_{xx}^2}\Bigl[\sum_ts_t^2+2\sum_{h=1}^{L}\Bigl(1-\frac{h}{L+1}\Bigr)\sum_ts_ts_{t-h}\Bigr] .
$$

Only lags up to $L$ are used, since products over long distances are mostly noise. The weights fall towards 0 and make sure that the result cannot be negative. Such standard errors are called HAC, for *heteroskedasticity and autocorrelation consistent*, because they also allow for a variance that changes.

"Consistent" is a promise for long series. For our nine years and $L=1$ the formula gives 0.58, less than the usual 0.66, although it ought to be larger. In the simulation with 100 years and $L=4$ (a common rule of thumb for this length), HAC halves the false alarms at $\phi=0.6$ from 32% to 16%, but does not bring them down to 5%. The cut at lag 4 loses a part of the memory, and the residuals have less of it than the errors. More lags are no cure, because each one adds noise: with $L=12$ it is 18%. Even with 500 years and $L=12$, one slope in ten is a false alarm. For a trend with a few dozen observations do not rely on HAC.

There is a second difference. HAC repairs the statement about $\beta_1$. It says nothing about how the errors go on, and so it does not improve a forecast.

## The forecast uses the last error

What will the depth be in year 10? The line says $30+2\cdot10=50$. But last year the water stood 6 cm higher than the line expected, and half of this should still be there:

$$
\hat y_{10}=50+0.5\cdot(-6)=47,\qquad\hat y_{11}=52+0.25\cdot(-6)=50.5 .
$$

The correction halves with every year, and the forecast returns to the line. To use the regression alone would mean to forget what was seen last year. (With the GLS line the first forecast is 45.5. The arithmetic is the same.)

In this example the predictor is the calendar, and next year's value is known. With any other predictor the forecast needs a future $x$. The note on [dynamic regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/dynamic_regression.md) deals with that.

## Other memories than AR(1)

The errors can follow any [ARMA model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md),

$$
u_t=\phi_1u_{t-1}+\cdots+\phi_pu_{t-p}+w_t+\theta_1w_{t-1}+\cdots+\theta_qw_{t-q},
$$

or, with the backshift operator, $\phi(B)(y_t-\beta_0-\beta_1x_t)=\theta(B)w_t$. The signs of the $\theta_j$ are plus here, as in statsmodels and R. Some books write minus, so compare the equations before you compare the numbers.

The computer estimates the line and the memory together by maximum likelihood. Choose the order as for any ARMA model, from the autocorrelations of the residuals and with an information criterion, and keep it small. Then check the *innovations* $\hat w_t$, not the residuals of the line. The latter are supposed to be correlated. It is their unpredictable part that must look like white noise.

If $\phi$ comes out close to 1, the errors wander like a random walk. Then take differences on both sides and regress $y_t-y_{t-1}$ on $x_t-x_{t-1}$. In the ARIMA notation this is $d=1$ for the errors.

## First suspect the line

Here are real data: the yearly flow of the Nile at Aswan from 1871 to 1970, which comes with statsmodels. Is the flow declining? The code fits a line with AR(1) errors.

```python
import statsmodels.api as sm

nile = sm.datasets.nile.load_pandas().data
fit = sm.tsa.ARIMA(nile["volume"], exog=nile["year"] - 1870, order=(1, 0, 0)).fit()
print(fit.params.round(2).to_dict())
print(fit.bse.round(2).to_dict())
```

```text
{'const': 1056.53, 'year': -2.72, 'ar.L1': 0.37, 'sigma2': 19075.75}
{'const': 42.57, 'year': 0.81, 'ar.L1': 0.1, 'sigma2': 2879.83}
```

Three methods agree on a loss of 2.7 units ($10^8$ cubic metres) a year. The standard error is 0.52 by the usual formula, 0.70 with HAC and 0.81 with AR(1) errors, and in every case the decline is significant. The innovations pass the Ljung-Box test ($p=0.48$ for ten lags). We could stop here, and we would be wrong.

![Left: yearly flow of the Nile with a falling line and with a step from 1098 to 850 in 1899. Right: the residuals around the line are correlated at lags 1 and 2, those around the step are not](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/regression_with_arma_errors_nile.svg)

The flow did not decline steadily. It fell once, around 1899, from an average of 1098 to one of 850, and then stayed there. A regression on this step has a sum of squared residuals 28% smaller than the line. The Durbin-Watson statistic rises from 1.25 to 1.67, and the autocorrelation at lag 1 falls from 0.37 to 0.16. Most of the "memory" was a mean of the wrong shape. The two descriptions make different forecasts as well. The line expects a drier river every year, the step does not.

Correlated residuals are a symptom. The cause can be a real memory, but also a bend, a step, a season or a predictor that was left out. An AR(1) term covers all of them politely. So plot the residuals against time and look for a better mean first. (We chose 1899 by looking at the data. A fair test of a step has to take this search into account, see [lesson 27](https://github.com/djeada/Statistics-Notes/blob/main/course/27-change-point-detection/theory.md).)

One assumption was used throughout: the errors have nothing to do with the predictor. No standard error can help if a hidden cause moves both. GLS even asks for more than ordinary least squares, because its rows mix this year's error with last year's predictor. If $x$ reacts to earlier values of $y$, as a price reacts to earlier sales, GLS can be biased where ordinary least squares is not. Then the feedback belongs into the model, see [multivariate time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/multivariate_time_series.md).

## Questions

**1.** The mean temperature of a month is calculated from 30 daily values with the standard deviation 3 degrees and AR(1) errors with $\phi=0.8$. What is the standard error of the mean? What would the usual formula say?

<details>
<summary>Answer</summary>

The mean is a regression on a constant, a predictor with perfect memory. The usual formula gives $3/\sqrt{30}=0.55$ degrees. The factor for the variance is $(1+0.8)/(1-0.8)=9$, so the standard error is about three times as large, 1.6 degrees. The month is too short for the limit to be exact. The complete sum gives the factor 7.67 and a standard error of 1.52. Either way, 30 days are worth about four independent ones.

</details>

**2.** To get rid of the correlation, a colleague keeps only every second of 100 yearly values. The errors are AR(1) with $\phi=0.6$, and he looks for a trend. Has he solved the problem?

<details>
<summary>Answer</summary>

No. The remaining errors have the correlation $0.6^2=0.36$, and the factor is still $1.36/0.64=2.1$. His standard error is too small by $\sqrt{2.1}=1.46$ instead of 2. He has lost little information: 50 values with the factor 2.1 are worth 23.5 independent ones, 100 values with the factor 4 are worth 25. Neighbours that repeat each other can be dropped cheaply, but the standard error has to be corrected in both cases.

</details>

**3.** The residuals of a trend regression alternate in sign, and $d=3.4$. Is the usual standard error of the slope too small or too large?

<details>
<summary>Answer</summary>

Too large. From $d\approx2(1-r_1)$ follows $r_1\approx-0.7$. With $\phi=-0.7$ the factor is $0.3/1.7=0.18$, and the true standard error is only 0.42 times the printed one. Errors that alternate cancel each other. Such a pattern is rare in nature and common in bookkeeping, for example when a sale is booked in one month and corrected in the next.

</details>

**4.** Somebody removes the memory only from the left side and regresses $y_t-0.5y_{t-1}$ on the year $x_t$. What does the slope estimate?

<details>
<summary>Answer</summary>

For $x_t=t$ the transformed predictor is $t-0.5(t-1)=0.5t+0.5$. So the transformed $y$ rises by $0.5\beta_1$ per year, and the slope estimates half of the trend. For the well it is 0.89 instead of 1.79. For a predictor other than time it would not even be a fixed fraction, because last year's $x$ would be missing from the equation.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/dynamic_regression.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/regression_with_arma_errors.ipynb).
