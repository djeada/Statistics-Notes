# Forecast Evaluation and Backtesting

It is New Year 2010, and we want the sea temperature off the coast of Ecuador and Peru for the next twelve months. Two simple forecasts are at hand. The first gives for each month the mean of that month in all earlier years. Meteorologists call this *climatology*. The second notes that December was 0.51 °C warmer than usual and expects the sea to stay that much above the usual value. This is called *persistence*.

| 2010 | measured | climatology | error | persistence | error |
| --- | ---: | ---: | ---: | ---: | ---: |
| January | 24.70 | 24.39 | 0.31 | 24.89 | −0.19 |
| February | 26.16 | 25.83 | 0.33 | 26.34 | −0.18 |
| March | 26.54 | 26.24 | 0.30 | 26.75 | −0.21 |
| April | 26.04 | 25.38 | 0.66 | 25.88 | 0.16 |
| May | 24.75 | 24.15 | 0.60 | 24.66 | 0.09 |
| June | 23.26 | 22.83 | 0.43 | 23.33 | −0.07 |
| July | 21.11 | 21.75 | −0.64 | 22.26 | −1.15 |
| August | 19.49 | 20.87 | −1.38 | 21.37 | −1.88 |
| September | 19.28 | 20.61 | −1.33 | 21.11 | −1.83 |
| October | 19.73 | 20.88 | −1.15 | 21.39 | −1.66 |
| November | 20.44 | 21.54 | −1.10 | 22.05 | −1.61 |
| December | 22.07 | 22.70 | −0.63 | 23.21 | −1.14 |

![The measured temperature of 2010 with both forecasts: until June persistence is closer, from July on the sea is much colder than either forecast and climatology is closer](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecast_evaluation_year.svg)

In every month until June persistence was closer, and in every month afterwards climatology. So which one is better? One year cannot tell. We need a fair measure, many repetitions, and an idea of how much of the difference is luck.

The data are monthly means from 1950 to 2010, included in `statsmodels` as `elnino`. The methods are kept simple on purpose. Everything here works in the same way for [more elaborate ones](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md).

## One number for many errors

The error is the actual value minus the forecast, $e_t=y_t-\hat y_t$. A positive error means that the forecast was too low. Three summaries are common:

$$
\mathrm{ME}=\frac1n\sum e_t,\qquad \mathrm{MAE}=\frac1n\sum|e_t|,\qquad \mathrm{RMSE}=\sqrt{\frac1n\sum e_t^2} .
$$

The mean error, or *bias*, shows whether the forecasts lean to one side. For climatology it is −0.30 in 2010: too high on average, though half of the year was too low. The MAE is the typical size of a miss, 0.74 for climatology and 0.85 for persistence. The RMSE gives large misses more weight, and here it is 0.83 against 1.12.

MAE and RMSE do not only differ in taste. The MAE is smallest for the median of what may happen, the RMSE for the mean. The note on [metrics](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/metrics.md) shows this, and helps with the choice. Take the measure that fits the number you want to forecast.

## The trouble with percentages

The *mean absolute percentage error*, MAPE, divides each error by the actual value. It seems to be made for comparing series with different units. But look at what happens to climatology, over all the forecasts we shall make below:

| Unit | MAPE of climatology |
| --- | ---: |
| °C | 3.43% |
| °F | 1.97% |
| K | 0.28% |

The forecasts are the same, only the thermometer has changed. A percentage makes sense only where zero means "nothing", as for sales or lengths. And there the actual value can be zero, or near it, and a single such month makes the MAPE infinite or enormous.

There is a third problem, less visible. If the forecast is 15 and the truth is 10, the error is 50%. If the forecast is 10 and the truth is 15, it is 33%. A forecast that is too low can never be off by more than 100% (for positive values), one that is too high has no limit. So the MAPE rewards forecasts that are too low. Let the demand be 1, 2 or 6, each with probability one third. The mean is 3 and the median 2. The MAPE is 100% for the forecast 3, 56% for 2, and only 44% for 1. Whoever is paid by MAPE will order too little.

A better way to a number without units is to divide by the error of a simple rule on the same series. The *mean absolute scaled error*, MASE, takes the seasonal naive rule, "as twelve months ago", in the training data:

$$
\mathrm{MASE}=\frac{\mathrm{MAE}}{q},\qquad q=\frac1{T-m}\sum_{t=m+1}^{T}|y_t-y_{t-m}| .
$$

Here $m$ is the length of the season and $T$ the number of training values. For our series up to 1979, $q=1.17$ °C. In °F both the numerator and $q$ grow by the factor 1.8, and the MASE stays the same. Zeros do no harm as long as the training data are not constant.

Read it with care. A MASE below 1 says that the errors are smaller than those of the simple rule *in the training period*. If the later period is calmer, everybody gets below 1, the simple rule as well. And for forecasts many steps ahead of a growing series, the simple rule itself is far above 1. So always calculate the simple rule on the test data too, as we do now.

## Backtesting: forecast the past

We have 61 years. So we can place ourselves at the end of 1979, use only what was known then, and forecast the next twelve months. Then we move one month forward and do it again, up to the end of 2009. This is a *backtest*. The moment from which we look ahead is the *origin*, and the distance is the *horizon*.

```python
def backtest(y, forecast, first, steps, window=None):
    errors = []
    for origin in range(first, len(y) - steps + 1):
        start = 0 if window is None else origin - window
        errors.append(y[origin : origin + steps] - forecast(y[start:origin], steps))
    return np.array(errors)     # one row per origin, one column per step ahead
```

The function `forecast` gets nothing but the past. This is the best protection against using the future by mistake.

We get 361 origins with twelve errors each. Averaged over everything, the MAE is 0.82 for climatology, 0.91 for persistence and 1.17 for the rule "as last year" (MASE 0.70, 0.77 and 1.00). But the average hides the main result:

![Mean absolute error by months ahead: climatology stays at 0.82, persistence rises from 0.35 to 1.18 and crosses climatology between four and five months, last year is flat near 1.17](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecast_evaluation_horizon.svg)

One month ahead persistence is more than twice as good as climatology. After four months the advantage is gone, and after a year persistence is as bad as "last year". What the sea is like today says much about the next month and little about the next winter. So "which is better?" has the answer "that depends on how far ahead", and errors should be reported by horizon. (Someone who needs all twelve months can go from the one to the other by letting the deviation shrink with the distance.)

### Expanding or sliding?

At each origin we used the whole past, so the window *expands*. One can also use only the latest $W$ values, a *sliding* window. More data mean less noise in the estimates, but older data may come from a world that no longer exists.

![Left: expanding windows always begin at the first value, sliding windows keep their length and move. Right: for the Nile the error is lowest with a window of ten years, higher with 30, and much higher with all years](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecast_evaluation_windows.svg)

The flow of the Nile fell around 1899. Suppose we forecast each year from 1901 to 1970 by a mean of the past. With all years so far the RMSE is 178. The high values from before the fall are never forgotten. With the last 30 years it is 155, with the last ten 144, and with only five it rises again to 147, because the mean of five values is noisy. For the sea temperature there is no such break, and a window of 20 years is no better for climatology than the whole past. If you try several windows and keep the best, the choice belongs to the method, and its quality has to be measured on later data.

### Knowledge from the future

A backtest is worthless if the future leaks into it. The obvious way is to fit a model on everything and then "forecast" the last years. Subtler ways are common: scaling with the mean of the whole series, seasonal factors from all years, data in their revised form that nobody had at the time, or tomorrow's weather as a predictor.

Smoothing is a treacherous case. Take a random walk with steps of variance $\sigma^2$. Nobody can forecast its next value with an error below $\sigma$. Now replace every value by the mean of itself and its two neighbors, and use the smoothed value of today as the forecast for tomorrow. With the steps $w_t$ and $w_{t+1}$ the error is

$$
x_{t+1}-\frac{x_{t-1}+x_t+x_{t+1}}3=\frac{2w_{t+1}+w_t}3,
$$

with the standard deviation $\sigma\sqrt{5}/3=0.75\sigma$. The impossible has improved by 25%, because a third of tomorrow was already in the forecast.

## Do the intervals keep their promise?

A forecast without uncertainty is half a forecast. How wide should the interval be? The simplest source is an earlier backtest. We forecast in the same way from every month between January 1960 and January 1979, take the RMSE for each horizon, and use $\pm1.28$ RMSE as an 80% interval for the years from 1980 on. Then we count how often the truth lies inside. This share is the *coverage*.

One month ahead, the persistence interval is 1.14 °C wide and covers 80.3%. Very good. But look closer.

![Left: errors one month ahead with the 80% band, misses in red, more of them in some years. Right: the share inside by calendar month, from 60 percent in April to 90 percent in December](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecast_evaluation_coverage.svg)

In April only 60% are inside, from June to January 83% to 90%. The sea is less predictable in spring, and an interval with the same width all year is then too narrow, and too wide in the other months. The right coverage on average can be the sum of two mistakes. So count separately for seasons, for horizons, and for quiet and restless times. With 30 values per month such shares are uncertain, though, by about ±14 points for a true 80%.

Coverage alone is also too easy to satisfy. The climatology interval covers 81.4%, but it is 2.42 °C wide, more than twice as wide as the other. Between two intervals that keep their promise, the narrower one is better. The *interval score* puts both into one number. It is the width, plus a fine of $2/\alpha$ times the distance for each value outside, where $\alpha$ is 0.2 for an 80% interval. Small is good:

| Months ahead | climatology: width, inside, score | persistence: width, inside, score |
| --- | --- | --- |
| 1 | 2.42, 81.4%, 4.42 | 1.14, 80.3%, 1.60 |
| 3 | 2.42, 81.4%, 4.42 | 2.10, 77.8%, 3.21 |
| 6 | 2.42, 81.4%, 4.42 | 2.95, 81.7%, 4.38 |
| 12 | 2.43, 80.9%, 4.43 | 3.84, 77.3%, 6.23 |

Why intervals widen with the horizon, and what model-based intervals leave out, is explained under [ARIMA models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md).

## Is the difference real?

Three months ahead, the MAE is 0.82 for climatology and 0.70 for persistence. Is this more than luck? For each origin calculate the difference of the losses, $d_t=|e_t^{\mathrm{clim}}|-|e_t^{\mathrm{pers}}|$. If both forecasts are equally good, its expectation is zero. So we test whether the mean $\bar d=0.122$ is compatible with zero. This is the idea of the *Diebold-Mariano test*. Any loss will do, also squares or costs in euros.

It would be a [t-test](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md) of the mean if the $d_t$ were independent. They are not. The forecasts for March, April and May are all hit by the same warm spring, and warm periods last for months. The variance of a mean of $n$ correlated values is

$$
\mathrm{Var}(\bar d)\approx\frac1n\left(\gamma(0)+2\sum_{k=1}^{K}\gamma(k)\right),
$$

with the autocovariances $\gamma(k)$ of $d_t$. How many lags $K$? The errors of the best possible forecast $h$ steps ahead are uncorrelated from lag $h$ on, because they share no surprises. So the original recipe takes $K=h-1$. But real forecasts are not the best possible. Climatology ignores the present, and its errors are related over many months even one step ahead. We take twelve lags, with weights that fall with the lag (the *Newey-West* estimator).

![Left: the difference three months ahead, with two huge peaks in favor of persistence in 1983 and 1997 to 1998. Right: the mean difference by horizon; the honest intervals are about twice as wide as the naive ones and contain zero from three to six months](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/forecast_evaluation_difference.svg)

For three months ahead, the mean is 2.62 standard errors away from zero if we pretend that the values are independent, and only 1.19 with the correlation. The "significant" advantage dissolves. The left picture shows why. It comes mostly from two episodes, the strong El Niño events of 1982–83 and 1997–98. 361 origins contain far fewer independent experiences. For one month ahead the advantage of persistence survives (3.83), and from seven months on so does that of climatology. In between, the data do not decide.

Ignoring the correlation is a serious mistake. We simulated 4,000 times 120 origins of a series for which both forecasts, the mean and the last value, are equally good. A test at the 5% level that assumes independence found a difference in 5% of the cases for one step ahead, in 21% for three steps, and in 54% for twelve. The Diebold-Mariano test with $h-1$ lags and the usual correction for small samples (by Harvey, Leybourne and Newbold) gave 5%, 6% and 12%. This is much better, but for long horizons and short histories it still finds too much.

The test has other limits as well. It compares two series of forecasts, not two models. If one model contains the other, the theory needs changes, because under the null hypothesis both make the same forecasts in the long run. If you compare twenty methods and test the best against the baseline, the p-value is far too small, since the best was [chosen for its luck](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md). And every test speaks about the period it has seen. No calculation shows that the next thirty years will be like the last thirty.

So the honest order is: fix the measure, the horizon and the baseline first, choose among the methods on one part of the past, and use the latest part once, for the chosen method and the baseline. The course practices this in lessons on [baselines](https://github.com/djeada/Statistics-Notes/blob/main/course/21-naive-and-seasonal-naive-forecasts/theory.md), [backtesting](https://github.com/djeada/Statistics-Notes/blob/main/course/24-backtesting-and-forecast-accuracy/theory.md) and [intervals](https://github.com/djeada/Statistics-Notes/blob/main/course/25-prediction-intervals-and-forecast-uncertainty/theory.md).

## Questions

**1.** The actual values are 10, 12, 9 and 0, the forecasts 9, 14, 9 and 2. Calculate ME, MAE, RMSE and MAPE.

<details>
<summary>Answer</summary>

The errors are 1, −2, 0, −2. ME $=-3/4=-0.75$, MAE $=5/4=1.25$, RMSE $=\sqrt{9/4}=1.5$. The MAPE does not exist, because the last error would be divided by zero. Leaving out this value would hide one of the two largest misses.

</details>

**2.** A colleague reports MASE 0.8 for a new model on last year's sales. What do you ask?

<details>
<summary>Answer</summary>

What the seasonal naive rule reached on the same months. If last year was calm, it may have reached 0.75, and the model is worse than the free alternative. Also the horizon: 0.8 for one month ahead is a different achievement from 0.8 for a year ahead.

</details>

**3.** Someone gives the interval from −100 to 100 °C four times out of five, and otherwise an interval of width zero. What are its coverage and its interval score at the level of 80%?

<details>
<summary>Answer</summary>

The coverage is 80%, as promised, and the forecast is useless. The score sees it: the width alone contributes $0.8\cdot200=160$, and the fifth case adds ten times the miss. Climatology has 4.42.

</details>

**4.** The differences $d_t$ have the autocorrelations 0.8, 0.6, 0.4 and 0.2 at the lags 1 to 4, and zero afterwards. How many independent values are 361 of them worth?

<details>
<summary>Answer</summary>

The variance of the mean is larger by the factor $1+2(0.8+0.6+0.4+0.2)=5$. So 361 values are worth about 72, and the standard error is larger by $\sqrt5=2.24$ than the naive one.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/forecasting_and_evaluation.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/forecast_evaluation.ipynb).
