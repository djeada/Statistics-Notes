# Quizzes on Time Series Analysis

Cards on trends and seasons, stationarity, autocorrelation, ARIMA models and forecasts, with one question each and a short answer behind it. In the formulas $w_t$ is white noise with the variance $\sigma_w^2$.

## Time Series Components

<details>
<summary>What makes a list of numbers a time series?</summary>

The order carries information. If the values are shuffled, mean and histogram stay the same, but one can no longer see that wet years follow wet years. The usual formulas for independent observations ignore the order and often give standard errors that are too small.

</details>

<details>
<summary>What is the difference between a season and a cycle?</summary>

A season has a fixed, known period, such as a week or a year, so the date of the next peak is known. A cycle goes up and down as well, but at irregular intervals, like sunspots or the economy. Seasonal models can only describe the first.

</details>

<details>
<summary>When do you multiply trend and season instead of adding them?</summary>

When the swings grow with the level. If the summer peak is always 20% above the trend, the season is a factor of 1.2. Taking logarithms turns the product into a sum.

</details>

## Stationarity

<details>
<summary>What is a stationary time series?</summary>

One whose law does not change over time: the mean and the variance are constant, and the covariance of $x_t$ and $x_{t-h}$ depends only on the distance $h$. The curve itself may be restless. A trend, a fixed season or a random walk breaks the rule.

</details>

<details>
<summary>When is an AR(1) process stationary?</summary>

The process $x_t = c + \phi x_{t-1} + w_t$ settles down if $\phi$ lies between $-1$ and 1. Then each deviation from the mean $c/(1 - \phi)$ shrinks by the factor $\phi$ per step. For $\phi = 1$ every shock stays forever, and the series is a random walk.

</details>

<details>
<summary>How do the ADF test and the KPSS test differ?</summary>

In their null hypotheses. The ADF test starts from a unit root, that is a random walk, and the KPSS test from a stationary series. So a small p-value means the opposite in each. With short series often neither rejects, and then the question stays open.

</details>

<details>
<summary>When do you take differences, and when do you subtract a fitted line?</summary>

Differences are right if the shocks add up, as in a random walk with drift. A line is right if the series scatters around it with fading errors. Differencing a line with white noise removes the trend but doubles the variance of the noise.

</details>

<details>
<summary>How do you notice that one difference too many was taken?</summary>

The standard deviation grows instead of falling, and the autocorrelation at lag 1 becomes strongly negative. Differences of white noise have the value $-0.5$ there.

</details>

## Autocorrelation and Partial Autocorrelation

<details>
<summary>What does the autocorrelation at lag h say?</summary>

How strongly values $h$ steps apart move together: $\rho(h) = \gamma(h)/\gamma(0)$, where $\gamma(h)$ is the autocovariance. It lies between $-1$ and 1, and only straight-line relations count.

</details>

<details>
<summary>What does the band in a plot of autocorrelations mean?</summary>

For independent values about 95% of the sample autocorrelations lie between $-1.96/\sqrt n$ and $1.96/\sqrt n$. With 100 values these limits are $\pm 0.196$. One bar in twenty lies outside by chance, so a single one is no discovery.

</details>

<details>
<summary>What does the partial autocorrelation add?</summary>

It shows what lag $h$ contributes when all shorter lags are already used. In an AR(1) process with $\phi = 0.7$ values two steps apart have the correlation 0.49, but the partial one is 0, since the connection only runs through the value in between.

</details>

<details>
<summary>How do AR and MA processes differ in ACF and PACF?</summary>

In an AR($p$) process the autocorrelations fade and the partial ones stop after lag $p$. In an MA($q$) process it is the other way round. If both fade, a mixed model is a candidate.

</details>

## Moving Averages

<details>
<summary>How long should a moving average be to remove a season?</summary>

Exactly one period or a multiple of it: 7 days for a weekly pattern, 12 months for a yearly one. Any other length lets a part of the season through. For an even length the two ends get half weights, so that the window has a middle.

</details>

<details>
<summary>What is the difference between a smoothing average and an MA model?</summary>

The average in a chart is the mean of observed values and says nothing about how they arose. An MA model such as $x_t = \mu + w_t + \theta w_{t-1}$ builds the series from shocks that nobody sees, and $\theta$ has to be estimated.

</details>

<details>
<summary>How far ahead can an MA(q) model forecast?</summary>

Exactly $q$ steps. After that all shocks in the equation lie in the future, and the forecast is the mean $\mu$. An AR forecast approaches the mean gradually instead.

</details>

<details>
<summary>What does invertible mean for an MA(1) model?</summary>

That its shocks can be calculated from the observed past, which requires $\theta$ between $-1$ and 1. The values $\theta = 0.5$ and $\theta = 2$ give the same autocorrelations, and programs report the invertible one, 0.5.

</details>

<details>
<summary>Why can smoothing create cycles that do not exist?</summary>

Neighbouring averages share most of their values. A 9-day average of pure noise has the correlation $8/9 = 0.89$ between neighbours, so it wanders in slow waves. Look for cycles in the raw series.

</details>

## ARIMA Models

<details>
<summary>What do the three numbers in ARIMA(p, d, q) mean?</summary>

$p$ is the number of past values in the equation, $d$ the number of differences taken before, and $q$ the number of past shocks. An ARIMA(0,1,0) model is a random walk, and ARIMA(0,1,1) gives the forecasts of simple exponential smoothing.

</details>

<details>
<summary>What does the backshift operator do?</summary>

It takes the previous value: $Bx_t = x_{t-1}$. So $(1 - B)x_t$ is the difference to the last month and $(1 - B^{12})x_t$ the one to the same month a year ago. One may multiply such brackets like ordinary polynomials.

</details>

<details>
<summary>What does a seasonal ARIMA model add?</summary>

A difference and AR or MA terms at multiples of the season, such as the lags 12 and 24 for months. With one ordinary and one yearly difference the first 13 months are used up.

</details>

<details>
<summary>Why do the forecast intervals of a random walk keep growing?</summary>

Every shock stays in the series, so the error after $h$ steps is a sum of $h$ shocks with the variance $h\sigma_w^2$. The width grows like $\sqrt h$: nine days ahead it is three times as large as for tomorrow. For a stationary model it approaches a limit instead.

</details>

<details>
<summary>May the AIC be used to choose the number of differences?</summary>

No. The likelihood of the values and that of their differences describe different data and cannot be compared. Choose $d$ from plots and unit root tests, and then compare models with the same $d$ by the AIC.

</details>

## Seasonal Decomposition

<details>
<summary>What does a decomposition do?</summary>

It splits a series into trend, season and remainder. The classical method takes a centered average over one year as the trend and then averages the deviations of all Januaries, all Februaries and so on. STL does the same with local curves and lets the season change slowly.

</details>

<details>
<summary>What are seasonally adjusted values?</summary>

The series without its season. If the third quarter has the factor 1.5 and sales of 60, the adjusted value is $60/1.5 = 40$. If the fourth has the factor 0.6 and sales of 30, it is 50, so business improved although sales fell.

</details>

## Forecasting

<details>
<summary>Which simple rules should every forecast be compared with?</summary>

The last value, the same season of last year, the mean, and the last value plus the average change. They cost nothing. A model that does not beat the best of them on later data is not worth its trouble.

</details>

<details>
<summary>How does simple exponential smoothing learn?</summary>

It moves its level by the share $\alpha$ of each surprise. If the level is 50, the new value 60 and $\alpha = 0.2$, the level becomes 52. The weights of older values shrink by the factor $1 - \alpha$ per step.

</details>

<details>
<summary>When do you need Holt-Winters?</summary>

When the series has a trend and a season. Simple smoothing forecasts the same value for all future months, Holt's method adds a slope, and Holt-Winters adds a slope and a season.

</details>

<details>
<summary>What does an AR(1) model forecast far ahead?</summary>

Its mean. The deviation of today shrinks by the factor $\phi$ per step: with the mean 10, $\phi = 0.5$ and today's value 18 the forecasts are 14, 12, 11 and so on.

</details>

## Evaluation Metrics

<details>
<summary>What is the difference between MAE and RMSE?</summary>

The MAE is the mean of the absolute errors, the RMSE the root of the mean squared error, so large misses count more. For the errors $-1$, 2 and 0 they are 1 and 1.29. The RMSE is never smaller than the MAE.

</details>

<details>
<summary>When does the percentage error MAPE mislead?</summary>

When actual values are zero or close to it, because it divides by them, and when the zero of the scale is arbitrary, as in degrees Celsius. It also favors forecasts that are too low: an actual value of 50 with the forecast 100 counts as 100%, the reverse as only 50%.

</details>

<details>
<summary>What does the MASE compare?</summary>

The mean absolute error of a method with that of the rule "same as last season" on the training data. A value of 1.5 means an error 1.5 times as large. Also calculate the simple rule on the test data, because the test period may be harder or easier.

</details>

<details>
<summary>Why must a forecast not be tested on randomly deleted values?</summary>

A gap has known neighbours on both sides, the future only on one. Move the starting point through the past instead, forecast from each one with earlier data only, and report the errors for each distance.

</details>
