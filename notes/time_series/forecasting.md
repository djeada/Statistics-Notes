# Forecasting with Time Series

A bicycle shop has to order for next year. These are its sales per quarter (made-up numbers):

| | spring | summer | autumn | winter |
| --- | ---: | ---: | ---: | ---: |
| year 1 | 21 | 35 | 44 | 28 |
| year 2 | 25 | 42 | 54 | 31 |
| year 3 | 29 | 47 | 58 | 38 |

How many will it sell in each quarter of year 4? A forecast has to decide which part of the past will continue. The last value? The season? The growth? Each method in this note is one answer to that question. We begin with answers that need no calculation worth the name, go on to exponential smoothing, which learns while it runs, and then let all of them compete on eight real series.

## Four rules that cost nothing

The *mean* of all twelve values is 37.7. This is a good forecast if the series scatters around a fixed level, and here it does not.

The *last value*, 38, also called the naive forecast, is right for a series that wanders without a preferred direction, such as a [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md). It lets everything before the last value go.

The *last season* repeats year 3: 29, 47, 58, 38. This is the seasonal naive forecast.

The *drift* adds the average change of the past. Without a season it is the line through the first and the last point, $x_T+h\frac{x_T-x_1}{T-1}$ for $h$ steps ahead. Here the slope is $(38-21)/11=1.55$ per quarter. With a season one compares equal quarters. On average they rose by 5.5 per year, so the forecast is 34.5, 52.5, 63.5, 43.5.

![Sales of three years and four forecasts for the fourth: the mean and the drift line miss the season, the last season misses the growth, last season plus rise has both](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecasting_rules.svg)

These rules are more than a warm-up. Any other method has to beat them, and often enough it does not.

When is the last value better than the mean? Suppose the series is [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) with mean $\mu$, variance $\gamma(0)$ and autocorrelation $\rho$ at the distance $h$ of the forecast. Consider all forecasts of the form $\mu+a(x_T-\mu)$. With $a=0$ this is the mean, with $a=1$ the last value. The squared error has the expectation

$$
\gamma(0)\left(1-2a\rho+a^2\right).
$$

For the mean this is $\gamma(0)$, for the last value $2\gamma(0)(1-\rho)$. So the last value wins if $\rho$ is larger than one half. Best of all is $a=\rho$, with the error $\gamma(0)(1-\rho^2)$: go back toward the mean, by as much as the series usually forgets. An [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) does exactly this.

## Exponential smoothing: a level that learns

Between "only the last value" and "all values equally" lies a compromise. Keep an estimate of the present level, $\ell_t$. When a new value arrives, compare it with the forecast and move the level by a share $\alpha$ of the surprise:

$$
e_t=x_t-\ell_{t-1},\qquad \ell_t=\ell_{t-1}+\alpha e_t .
$$

If the level is 100, the new value 110 and $\alpha=0.3$, the level becomes 103. The forecast for all future times is the present level. This is *simple exponential smoothing*, SES.

The name comes from the weights. Written as $\ell_t=\alpha x_t+(1-\alpha)\ell_{t-1}$, the rule can be inserted into itself again and again:

$$
\ell_t=\alpha x_t+\alpha(1-\alpha)x_{t-1}+\alpha(1-\alpha)^2x_{t-2}+\dots
$$

With $\alpha=0.3$ the last values count 0.3, 0.21, 0.147, and so on. Each is worth 70% of its successor. The mean is the case where all weights are equal, the naive forecast the case $\alpha=1$.

![Left: forecasts of the Nile flow with three values of alpha; 0.02 lags behind the fall of 1899 for decades, 0.9 chases every year, 0.25 is in between. Right: the RMSE is lowest at 0.25 and flat around it](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecasting_ses.svg)

Which $\alpha$? The one that would have forecast best so far. For the yearly flow of the Nile from 1871 to 1970 we start with the first value, try all $\alpha$ and calculate the errors one year ahead. The RMSE, the root of the mean squared error, is smallest at $\alpha=0.25$, with 143.5. For $\alpha=1$, the last value, it is 167.3. The standard deviation of the whole series is 169, so repeating the last value is hardly better than quoting the mean. This fits the rule above, since the autocorrelation at lag 1 is 0.50. The minimum is flat: anything between 0.15 and 0.4 does nearly as well.

SES is a model in disguise. From $x_t=\ell_{t-1}+e_t$ follows

$$
x_t-x_{t-1}=\ell_{t-1}-\ell_{t-2}+e_t-e_{t-1}=e_t-(1-\alpha)e_{t-1},
$$

and this is [ARIMA(0,1,1)](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) with $\theta=\alpha-1$. The derivation there also gives the uncertainty, which exponential smoothing alone does not mention. The standard error for $h$ steps ahead is $\sigma\sqrt{1+(h-1)\alpha^2}$. For the Nile, a 95% interval is about ±281 for the next year and ±352 for the tenth.

## Holt-Winters by hand

Our shop has growth and a season, so one level is not enough. We keep three things in mind: the level $\ell$, the slope $b$ per quarter, and one seasonal value $s$ for each of the four quarters. The forecast adds them up, and each of the three takes its share of the surprise:

```math
\begin{aligned}
e_t &= x_t-(\ell_{t-1}+b_{t-1}+s_{t-4})\\
\ell_t &= \ell_{t-1}+b_{t-1}+\alpha e_t\\
b_t &= b_{t-1}+\alpha\beta e_t\\
s_t &= s_{t-4}+\gamma e_t
\end{aligned}
```

This is the *additive Holt-Winters method*. Without the season it is called Holt's method. In many books the equations are written as weighted means, for example $b_t=\beta(\ell_t-\ell_{t-1})+(1-\beta)b_{t-1}$. That is the same: insert $\ell_t-\ell_{t-1}=b_{t-1}+\alpha e_t$.

We need values to start with. The mean was 32 in year 1 and 38 in year 2, so the slope is $6/4=1.5$ per quarter. The mean 32 belongs to the middle of year 1. A line through it with this slope has the values 29.75, 31.25, 32.75, 34.25 in the four quarters. So we begin with the level 34.25, and the seasonal values are the distances from the line: $-8.75$, 3.75, 11.25, $-6.25$.

Let $\alpha=0.4$, $\beta=0.25$ and $\gamma=0.3$. Then the level takes 0.4 of each surprise, the slope 0.1 and the season 0.3. The forecast for the spring of year 2 is $34.25+1.5-8.75=27.0$. The shop sold 25, a surprise of $-2$. So the level becomes $35.75-0.8=34.95$, the slope $1.5-0.2=1.3$, and the seasonal value of spring $-8.75-0.6=-9.35$. In this way it goes on:

| Quarter | sold | forecast | surprise | level | slope | season |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| year 2, spring | 25 | 27.0 | −2.0 | 34.95 | 1.30 | −9.35 |
| summer | 42 | 40.0 | 2.0 | 37.05 | 1.50 | 4.35 |
| autumn | 54 | 49.8 | 4.2 | 40.23 | 1.92 | 12.51 |
| winter | 31 | 35.9 | −4.9 | 40.19 | 1.43 | −7.72 |
| year 3, spring | 29 | 32.3 | −3.3 | 40.31 | 1.10 | −10.33 |
| summer | 47 | 45.8 | 1.2 | 41.91 | 1.23 | 4.72 |
| autumn | 58 | 55.6 | 2.4 | 44.08 | 1.46 | 13.22 |
| winter | 38 | 37.8 | 0.2 | 45.61 | 1.48 | −7.67 |

For year 4 we take the last level, add the slope once, twice, three and four times, and add the latest seasonal value of each quarter. For spring this is $45.61+1.48-10.33=36.8$, and then 53.3, 63.3 and 43.9.

![Sales, the forecasts made one quarter before with red lines to the actual values, the slowly rising level, and the forecast for year 4](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecasting_holt_winters.svg)

```python
from statsmodels.tsa.exponential_smoothing.ets import ETSModel

model = ETSModel(shop[4:], trend="add", seasonal="add", seasonal_periods=4, initialization_method="known",
                 initial_level=34.25, initial_trend=1.5, initial_seasonal=[-8.75, 3.75, 11.25, -6.25])
print(model.smooth([0.4, 0.1, 0.3]).forecast(4).round(1).tolist())   # [36.8, 53.3, 63.3, 43.9]
```

The three numbers are the shares of the surprise, so the second one is $\alpha\beta$. Conventions differ, also for $\gamma$: where the seasonal value is updated with $x_t-\ell_t$, our 0.3 corresponds to $0.3/(1-\alpha)=0.5$. The older class `ExponentialSmoothing` gives 43.8 for the last quarter. In version 0.15 its forecast ignores the most recent update of one seasonal value.

In practice one does not choose the parameters by hand but lets the program minimize the squared surprises of the past, or maximize the likelihood of the equivalent model. Twelve values are far too few for that. [Lesson 23](https://github.com/djeada/Statistics-Notes/blob/main/course/23-exponential-smoothing-models/theory.md) does it in a spreadsheet, with a longer daily series.

Two variants are worth knowing. If the season grows with the level, so that autumn is always 30% above it and not always 13 bicycles, use the *multiplicative* form, in which the seasonal value is a factor, or work with logarithms. And if you do not believe that growth goes on forever, use a *damped* slope. With $\varphi$ a little below 1, the steps ahead add $\varphi b,\varphi^2b,\varphi^3b,\dots$ instead of $b$ each time. The forecast then approaches a ceiling $\frac{\varphi}{1-\varphi}b$ above the present level.

## Eight real series

Now the competition. All methods get the first 60% of a series to estimate their parameters. Then they forecast from every later time, always with the values known by then. For the yearly series they look 5 years ahead, for the quarterly ones 8 quarters, for the monthly ones 12 months.

Two methods join. An *autoregression* predicts the next change from the previous ones by least squares, with the number of lags chosen by the AIC (up to 12, or 25 for monthly data). A *random forest* gets the same lags and the same task, and answers with the average of many decision trees. The last column is the average of the forecasts of four methods: drift, damped Holt, autoregression and forest. For the two monthly series, drift and the smoothing methods include the season.

![Table of eight series and ten methods. The mean is hopeless for series with a trend. Each of the other methods is close to the best for some series and far from it for others; the average is near the best except for the Nile and the sunspots](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecasting_comparison.svg)

Each number is the mean absolute error over all starting points and distances, divided by the average error of the rule "last season" (or "last value") one step ahead in the first 60% of the data. This makes series with different units comparable. [Forecast evaluation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md) explains this scale. Dark means close to the best of the row.

No method wins everywhere. For the interest rate nothing beats the last value. For the Nile the best is SES, whose level can move while its forecast stays flat. Holt's method fails there, because it takes the fall in the first 60 years for a slope and extends it into the future. On the sunspots all smoothing methods fail. They know level, slope and season, but this [cycle has no fixed length](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/time_series_modeling.md), and only methods with lags can follow it.

So the answer to "which method is best?" is a question: what does your series carry over? Look at the plot, name what persists, take the method that carries exactly this, and test it against the simple rule.

## Combining forecasts

The last column has an attractive property. It is the best in only two rows, but in six of the eight it is within 15% of the best, and nobody had to know in advance which method that would be.

This is partly arithmetic. For two forecasts with the errors $e_1$ and $e_2$, the average has the error $\frac12(e_1+e_2)$, and

$$
\left|\frac{e_1+e_2}2\right|\le\frac{|e_1|+|e_2|}2 .
$$

So the average is never worse than its members are *on average*. It is truly better whenever one forecast is too high and the other too low. For the GDP the four members have the errors 1.18, 1.36, 1.14 and 1.19, and their average has 1.08, less than each of them.

How much one can gain depends on how similar the errors are. If both have the variance $\sigma^2$ and the correlation $\rho$, the average has the variance $\frac{1+\rho}2\sigma^2$. At $\rho=0.5$ the standard deviation falls by 13%, at $\rho=0.9$ by only 3%. So combine methods that are different, not five versions of the same one. And the inequality does not promise more than it says. On the sunspots two of the four members know nothing of the cycle, and the average (2.00) is far behind the autoregression (1.12).

Should better members get more weight? In theory yes. In practice the weights have to be estimated from few and correlated errors, and equal weights are often just as good. Anyone who wants to tune them must do it on data that are not used for the final test.

## When machine learning pays

A random forest, boosted trees and neural networks do not know what time is. For them one builds a table. Each row holds what was known at some moment, such as the last values, the month, the price, tomorrow's holiday, and next to it the value to predict. For several steps ahead there are two ways. Either the model is applied step by step and gets its own forecasts as input, as in our comparison, or one trains a separate model for each distance.

The most important thing to understand about trees is on the left.

![Left: a forest trained on CO2 levels until 1987 predicts a flat line at 349 ppm in 1995, far below the data, while a forest trained on changes follows them. Right: with 15 simulated training days linear regression is slightly better, from 60 days on the forest is ahead and approaches the noise limit](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecasting_machine.svg)

A tree predicts averages of training values. It can never go beyond the largest value it has seen. Trained on CO₂ levels, the forest is left behind by the rising series, and its score is 8.50 instead of 0.37. When it is given the changes instead, which stay in their old range, it does as well as the best. The algorithm is the same. The work of the forecaster made the difference.

Even so, it did not beat a simple autoregression by more than 8% on any of our eight series, and lost to it on others. That is typical for single, short series. In the M4 competition of 2018, with 100,000 series, the six pure machine learning methods did poorly: none was better than a simple combination of three smoothing methods, and most of the best entries were [combinations of statistical methods](https://pure.unic.ac.cy/en/publications/the-m4-competition-results-findings-conclusion-and-way-forward/).

The picture turns when there is something to learn that the simple methods cannot express. On the right the demand for ice cream is simulated: heat counts only above 20 degrees, and twice as much on weekends. A linear regression on temperature and weekend cannot bend, and it stays at an error of about 17 however long it is trained. The forest finds the bend and the interaction from the data. With 15 days it is slightly worse, with 60 it is better, and with four years its error is 11, when 10 is unavoidable noise. (Whoever suspects the threshold can put it into the regression and needs no forest.)

So machine learning pays with many rows, with variables that say more about tomorrow than the past values do, with effects that bend and interact, and with thousands of related series that can be learned together. The M5 competition was of this kind, [42,840 related sales series of Walmart](https://econpapers.repec.org/RePEc:eee:intfor:v:38:y:2022:i:4:p:1346-1364) with prices and calendar, and its winner used boosted trees. Neural networks with a memory for sequences (LSTM, GRU) need still more data. For one series of a few hundred values, all of them are the wrong end to begin with.

One condition is easily overlooked. If the model uses temperature, then tomorrow's temperature must be known today, or it must itself be forecast, with its own error. More on this in [dynamic regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/dynamic_regression.md).

## Which number is the forecast

The future value has a distribution, and a forecast picks one number from it. If errors are punished by their square, the best choice is the mean of the distribution, if by their size, the median. If too few bicycles cost three times as much as too many, it is the 75% quantile. For a symmetric distribution mean and median agree. Otherwise you have to say which one you report.

This matters most after a logarithm. Suppose a model for $\log x$ gives the forecast 4.6 with a standard error of 0.3. Then $e^{4.6}=99.5$ is the *median* of $x$, because the exponential function keeps the order. The mean is $e^{4.6+0.3^2/2}=104.1$, since the function stretches the upper half more than the lower one. Someone who adds up twelve such monthly medians to a yearly total comes out too low by about 4%. The limits of an interval can simply be transformed, as they are quantiles.

## Questions

**1.** A series has autocorrelation 0.3 between neighbors. Compare the expected squared errors of the mean, of the last value and of the best mixture for the next step.

<details>
<summary>Answer</summary>

In units of the variance: 1 for the mean, $2(1-0.3)=1.4$ for the last value, and $1-0.3^2=0.91$ for $\mu+0.3(x_T-\mu)$. The last value is clearly worse than the mean here, and the best mixture gains only 5% in RMSE. Weak dependence is hardly worth a model.

</details>

**2.** For SES with $\alpha=0.05$ and 30 values, somebody starts with $\ell_1=x_1$. Why is this a problem?

<details>
<summary>Answer</summary>

After 29 updates the first value still has the weight $0.95^{29}=0.23$, more than four times the weight 0.05 of the latest one. One accidental number decides a quarter of the forecast. With a small $\alpha$ and few data, start with the mean of several values, or let the program estimate the starting level together with $\alpha$.

</details>

**3.** The shop asks for a forecast five years ahead. What do Holt-Winters and its damped form with $\varphi=0.9$ say about the level?

<details>
<summary>Answer</summary>

The level is 45.61 now and the slope 1.48 per quarter. In 20 quarters the undamped method adds $20\cdot1.48=29.6$ and arrives at 75. The damped one adds $1.48\cdot\frac{0.9(1-0.9^{20})}{1-0.9}=11.7$ and arrives at 57, and it can never add more than $9\cdot1.48=13.3$. The data of three years cannot decide between the two. The choice is an assumption about the business, and it should be stated as one.

</details>

**4.** Sales are 40 per month and 48 in December. The business doubles. What does an additive season predict for December, what a multiplicative one?

<details>
<summary>Answer</summary>

The additive value is $+8$, so $80+8=88$. The factor is 1.2, so $80\cdot1.2=96$. For sales, 96 is usually closer to the truth, because the season is a matter of the customers, and their number has doubled. An additive method would notice this slowly, one December at a time.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/forecasting_and_evaluation.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/forecasting.ipynb).
