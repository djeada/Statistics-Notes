# Time Series Modeling

Put yourself at the end of 1949. On your desk lies the yearly number of sunspots since 1700, and somebody wants to know the number for 1950. The last two years had 136.3 and 134.7. Will it stay there, or is the peak over?

To answer, we need a rule that takes the past and returns the next value, together with an idea of how wrong it will be. Such a rule is a model. This note builds one from the first plot to the last check. At each step the data get a chance to object, and twice they do.

The numbers come with the Python library statsmodels (`statsmodels.datasets.sunspots`) and run to 2008. We put the years from 1950 on aside before doing anything else. Whatever we decide, we decide with the first 250 years. The other 59 are for the end.

## Look before you calculate

![Yearly sunspots since 1700: waves of about eleven years with narrow high peaks and flat valleys near zero; below, the square roots of the same values with rounder peaks](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/time_series_modeling_look.svg)

Three things can be seen without any calculation.

There is a wave, but no calendar. From one maximum to the next it takes 11 years on average, but the distance varies between 7 and 17 years. This is a difference to ice cream sales, which peak every summer. A [seasonal model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/seasonality_and_trends.md) needs a fixed period, and there is none here.

There is no trend that would have to be removed. The level rises and falls over decades, but it always comes back. So we may try a [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) model. A series that wanders off, or grows, has to be [differenced](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) first.

And the scatter depends on the level. Near zero the numbers hardly move, near the peaks they jump by 50. A model with one constant error size cannot describe both. For counts, the variance often grows in proportion to the mean, and then the square root helps. A small change $\Delta$ of the number $S$ changes the root by about $\Delta/(2\sqrt S)$. If the typical size of $\Delta$ is proportional to $\sqrt S$, the level cancels. So from now on we model

$$
x_t=\sqrt{S_t},
$$

the lower picture, and square the forecasts at the end. This also prevents forecasts below zero.

## Which past years matter

The left picture shows the [autocorrelations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) of $x_t$ until 1949, that is, the correlations with the values 1, 2, 3, ... years earlier. They form a wave that slowly gets smaller. The right picture shows the partial autocorrelations: what lag $h$ adds when the lags 1 to $h-1$ are already used.

![Autocorrelations: a damped wave with a minimum at lag 5 and a maximum at lag 11. Partial autocorrelations: 0.82 at lag 1, minus 0.65 at lag 2, then small ones, with 0.21 at lag 9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/time_series_modeling_correlations.svg)

The first two partial autocorrelations, 0.82 and $-0.65$, are far larger than all others. This is the pattern of an [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) with two lags,

$$
x_t=c+\phi_1x_{t-1}+\phi_2x_{t-2}+w_t,
$$

where $w_t$ is white noise, the part of year $t$ that no earlier year announces. The bars at the lags 6 to 9 stick out of the gray band as well, though only a little. We note them and go on with the simple proposal.

## Fit the first candidate

The predecessors of each year are known numbers, so $c$, $\phi_1$ and $\phi_2$ can be found by ordinary least squares. Every year is one row: its value on the left, a 1 and the two previous values on the right.

Later we want to compare with models of up to 20 lags. For a fair comparison all of them must predict the same years. So the years 1700 to 1719 serve only as predecessors, and each model is fitted to the 230 years from 1720 to 1949.

```python
import numpy as np
from statsmodels.datasets import sunspots

x = np.sqrt(sunspots.load_pandas().data["SUNACTIVITY"].to_numpy())
t = np.arange(20, 250)                                    # 1720 to 1949
rows = np.column_stack([np.ones(230), x[t - 1], x[t - 2]])
b = np.linalg.lstsq(rows, x[t], rcond=None)[0]
print(b.round(4))   # [ 1.9164  1.3984 -0.7035]
```

With this, the forecast for 1950 is

$$
\hat x_{1950}=1.9164+1.3984\sqrt{134.7}-0.7035\sqrt{136.3}=1.916+16.230-8.213=9.93,
$$

and $9.93^2=99$ sunspots. The model says that the peak is over. In fact the number was 83.9.

The coefficients can be read. The large positive one continues the present level, the negative one brakes: after two high years the next one is pulled down. Together they make a wave. Its period follows from the solutions of $\lambda^2=1.3984\lambda-0.7035$, which are complex, with absolute value 0.84 and an angle of $33.5^\circ$. So the wave needs $360/33.5=10.7$ years for one turn and shrinks by 16% per year if no new noise feeds it. Nobody told the model about eleven years.

Least squares works here because the predecessors have been observed. In a model with [moving average](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md) terms the right-hand side contains earlier noise values, which no table holds, and one needs the likelihood instead. Software often uses the likelihood for pure autoregressive models too, and then the first years count as well. That changes the coefficients slightly, here to 1.405 and $-0.694$. If you cannot reproduce a published number, look there first.

## Ask the residuals

The residual $e_t=x_t-\hat x_t$ is what the model did not see coming. If the model has understood the series, the residuals are noise, and no earlier value helps to predict them. Whatever pattern they contain is a pattern that we missed.

![Autocorrelations of the residuals: with lags 1 and 2 the bars at lags 9, 11 and 12 are outside the band; with lags 1, 2 and 9 only the one at lag 20 touches it](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/time_series_modeling_residuals.svg)

The left picture is the first objection. The correlations at the lags 9, 11 and 12 are 0.16, 0.15 and 0.17. Each of them is small. But they stand together, and at a place that makes sense: one cycle ago. The [Ljung-Box test](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/randomness_tests.md) puts the first 20 lags into one number and gives $p=0.006$. A model with two lags forgets faster than the sun does.

The partial autocorrelations showed the largest leftover at lag 9. So we add this one lag:

$$
x_t=0.719+1.257x_{t-1}-0.540x_{t-2}+0.173x_{t-9}+w_t .
$$

Its residuals are on the right. The group around lag 10 has disappeared, and the test gives $p=0.23$. The bar at lag 20 just touches the edge. Among twenty bars one is expected to do so by chance.

The test only says that something is left, not what to add. The next section examines whether lag 9 was a sensible answer.

## What a further lag has to pay

Why not use all lags from 1 to 20? Because an additional lag *always* makes the training error smaller, even if it is useless. Least squares could set its coefficient to zero and keep the old error, and it will find something slightly better.

![Left: with more lags the error on the fitted years falls steadily, the error on the years set aside is lowest around nine lags. Right: AIC and BIC against the number of lags, with the model with lags 1, 2 and 9 below both curves](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/time_series_modeling_overfitting.svg)

The usual remedy is to demand a price for each parameter. With $L$ the likelihood, $k$ the number of parameters and $n$ the number of predicted values,

$$
\mathrm{AIC}=-2\log L+2k,\qquad \mathrm{BIC}=-2\log L+k\log n .
$$

The smaller value is better. Where the prices 2 and $\log n$ come from is told in [validation and model selection](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md). For normal noise the first term is

$$
-2\log L=n\left(\log(2\pi)+1+\log\frac{\mathrm{SSE}}n\right),
$$

with SSE the sum of the squared residuals. In the model with two lags $\sqrt{\mathrm{SSE}/n}=1.117$, so $-2\log L=230(1.838+1+0.221)=703.6$. It has four parameters, three coefficients and the variance of the noise. This gives an AIC of $703.6+8=711.6$ and a BIC of $703.6+4\cdot5.438=725.3$.

| Lags | Parameters | Training RMSE | AIC | BIC | Ljung-Box, 20 lags |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1, 2 | 4 | 1.117 | 711.6 | 725.3 | 0.006 |
| 1 to 9 | 11 | 1.022 | 684.6 | 722.4 | 0.16 |
| 1, 2, 9 | 5 | 1.044 | **682.3** | **699.5** | 0.23 |
| 1 to 20 | 22 | 0.987 | 690.7 | 766.3 | |

Among the models that use all lags up to some $p$, both criteria choose $p=9$. The step from two to nine lags lowers $-2\log L$ by 40.9 and costs 14 or 38.1. But most of the gain comes from a single one of the seven new lags. The model with 1, 2 and 9 keeps 31.2 of the 40.9 and pays for one parameter. It wins by both criteria.

Two warnings. The criteria may only be compared between models of the *same values in the same years*. The AIC of a model for $S_t$ instead of $\sqrt{S_t}$ is 1888. This does not mean that it is worse, for the likelihood of other numbers in other units is another quantity. And lag 9 won a competition: we chose it because it looked best among many. Its price of one parameter is therefore too low. An honest judge must not have seen the competition.

## The years that were set aside

This judge is the record from 1950 to 2008. All coefficients stay as they were in 1949. For each year we forecast 1, 2, 5 and 10 years ahead with the numbers known at that time, square the result and compare it with what happened. A model must also beat rules that cost nothing. We take three: the last value, the value eleven years before the year in question, and the mean of all earlier years.

| RMSE in sunspots | 1 year | 2 years | 5 years | 10 years |
| --- | ---: | ---: | ---: | ---: |
| last value | 33.2 | 59.0 | 98.6 | 35.7 |
| eleven years ago | 37.4 | 37.7 | 38.6 | 34.3 |
| mean so far | 56.7 | 57.2 | 58.5 | 52.2 |
| lags 1, 2 | 20.5 | 37.7 | 58.2 | 49.3 |
| lags 1 to 9 | 16.3 | 27.7 | 37.1 | 28.8 |
| lags 1, 2, 9 | 17.1 | 27.7 | 34.5 | 28.1 |
| lags 1 to 20 | 17.0 | 29.5 | 40.7 | 33.1 |

![Left: forecasts one year ahead follow the observed cycles from 1950 to 2008, with a band that is wide at the peaks. Right: error against the forecast distance, where the model with three lags stays below the rule eleven years ago, and the model with two lags is far above it from three years on](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/time_series_modeling_forecasts.svg)

One year ahead, our model halves the error of the last value. The unnoticed cycle matters most further ahead. At five years the model with two lags is as bad as the mean, and far worse than copying the number from eleven years ago. The one additional lag repairs this. The 20 lags, which fitted the old years best, are not best in any column.

But compare with "eleven years ago" at five years: 34.5 against 38.6. All our work buys 11% there. Whoever needs only the rough size of the next cycle can copy the last one. That a simple rule comes so close is worth knowing, and one learns it only by asking. How to run and judge such comparisons is the subject of [forecast evaluation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md).

The band in the left picture is $\hat x_t\pm1.96s$ with $s=1.053$, squared. It contains 55 of the 59 values, 93% instead of the promised 95%.

## What is still wrong

The model passes the test for correlation. It has not become true by that.

The *squares* of its residuals are correlated ($p=0.004$ for ten lags). Large errors come in groups, so the band should be wider in some years than in others. The square root has also done a little too much: before, the residuals scattered 1.5 times as much in the upper half of the fitted values as in the lower half, and now it is 0.75 times.

A deeper fault is the shape of the wave. On average the sunspots need 4.3 years from a minimum to the maximum and 7.0 years back. A linear model with normal noise cannot do this. Its behavior is fixed by the mean and the autocovariances, and these are the same forward and backward in time, so its cycles rise as slowly as they fall. No number of lags will change that. It would take a nonlinear model, and whether it is worth the trouble must again be decided on years that it has not seen.

This is the normal end of modeling. We stop not because the model is right, but because we know what it can do, how far ahead, and where it fails.

## Other pictures, other models

The sunspots needed neither differences nor a season. The path is the same for other series, only the candidates change.

| What the plot shows | Where to go |
| --- | --- |
| a level that wanders and does not return | differences and [ARIMA](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) |
| a fixed season, with or without a trend | [seasonal ARIMA](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) or [Holt-Winters](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md) |
| a second series that explains the first | [dynamic regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/dynamic_regression.md) |
| several series that influence each other | [vector autoregression](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/multivariate_time_series.md) |
| calm and restless periods around a constant mean | [volatility models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/financial_time_series_models.md) |
| a sudden change that stays | explain it first, then model the part after it, or both parts with a step |

To practise the check of residuals on a regression with daily data, see [lesson 15](https://github.com/djeada/Statistics-Notes/blob/main/course/15-residual-analysis-and-model-diagnostics/theory.md) of the course.

## Questions

**1.** A model with two lags is fitted by least squares to the six values 1, 2, 1.5, 3, 2.5, 4. The result is $\hat x_t=0.328+0.080x_{t-1}+1.195x_{t-2}$, and no residual is larger than 0.19. Is this a good model?

<details>
<summary>Answer</summary>

Six values give four rows, and three coefficients were fitted to them. Almost any numbers can be hit that way, so the small residuals prove nothing.

Look also at what the equation does next. The solutions of $\lambda^2=0.080\lambda+1.195$ are 1.13 and $-1.05$. Both are larger than 1 in absolute value, so the model explodes: it predicts 3.6, 5.4, 5.1, 7.2 and reaches 58.7 after 20 steps. Least squares does not care whether the model is stationary. You have to look.

</details>

**2.** Two models of the same 50 values have $\log L=-100$ with 3 parameters and $\log L=-96$ with 6. Which one do you take?

<details>
<summary>Answer</summary>

The AIC is $200+6=206$ against $192+12=204$ and prefers the larger model. The BIC is $200+3\cdot3.912=211.7$ against $192+6\cdot3.912=215.5$ and prefers the smaller one. The correction for small samples, $\mathrm{AICc}=\mathrm{AIC}+2k(k+1)/(n-k-1)$, gives 206.5 against 206.0, practically a tie.

So these numbers do not decide. Look at the residuals of both, and compare the forecasts for later values. If nothing speaks against the smaller model, take it.

</details>

**3.** Squaring the forecast 9.93 gave 99 sunspots. Is this the expected number?

<details>
<summary>Answer</summary>

Not quite. If $X$ is normal with mean $m$ and variance $\sigma^2$, then $X^2$ has the mean $m^2+\sigma^2$. The square $m^2$ is the median (as long as $m$ is well above zero), because squaring keeps the order. Here $\sigma^2$ is about 1.3, so the difference is one sunspot. With logarithms instead of roots it can be large, as shown in [forecasting](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md).

</details>

**4.** Somebody tries 200 models and reports the one with the smallest error in the years from 1950 to 2008. What is this error worth?

<details>
<summary>Answer</summary>

It is too small. The years that were set aside have now been used to choose, just as the training years were before. The best of 200 results contains luck, and the luck will not repeat itself. Choose with the years before 1950, for instance with the AIC or with forecasts for 1900 to 1949, and use the last part once.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/modeling_and_diagnostics.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/time_series_modeling.ipynb).
