# Moving Average Models

A gauge in a brook shows the water level every noon. The rain of a day raises the level on that day, and half as much on the next, when the water from the slopes arrives. Then it is gone. (The brook is invented.) You have only the record of the gauge, nobody has measured the rain. How are the levels of neighboring days related, and how far ahead can you say anything about them?

Write $w_t$ for the rain of day $t$, as the deviation from its average, in units that raise the level by 1 cm. With a normal level of 10 cm,

$$
X_t=10+w_t+0.5w_{t-1}.
$$

For the rain 2, −1, 0, 1, −1 on five days, after an average day, the levels are 12, 10, 9.5, 11 and 9.5. On the third day, for instance, $10+0+0.5\cdot(-1)=9.5$.

In an [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) the level itself is handed on from day to day, and an influence never disappears completely. Here only the *random influences* are handed on, and for a fixed time. The general form, a moving average model of order $q$ or MA($q$), is

$$
X_t=\mu+w_t+\theta_1w_{t-1}+\ldots+\theta_qw_{t-q},
$$

with [white noise](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stochastic_processes_and_white_noise.md) $w_t$ of variance $\sigma_w^2$. The $w_t$ are often called shocks. We write all terms with plus signs. Some books and programs use minus signs, so look at the full equation before you compare a $\theta$.

The name is unfortunate. The weights $1,\theta_1,\ldots,\theta_q$ need not add up to 1 and may be negative, so in general nothing is averaged.

## Variance and covariances

All we need is that shocks of different days are uncorrelated. The mean of $X_t$ is $\mu$, since the shocks have the mean 0. (So here the constant *is* the mean, unlike the intercept of an autoregressive model.) The variance is the sum of the variances of the terms. For the brook with $\sigma_w^2=1$,

$$
\gamma(0)=1^2+0.5^2=1.25 .
$$

For the covariance of two neighboring days, look for the shocks they share:

$$
X_t-10=w_t+0.5w_{t-1},\qquad X_{t+1}-10=w_{t+1}+0.5w_t .
$$

Only $w_t$ occurs in both, with the weights 1 and 0.5. All other products have the expectation zero. So $\gamma(1)=1\cdot0.5=0.5$, and the correlation is $\rho(1)=0.5/1.25=0.4$. Two days further apart share no shock at all: $\gamma(2)=0$, and the same holds for every longer lag.

The figure shows the same count for $X_t=w_t+0.7w_{t-1}-0.35w_{t-2}$, an MA(2). Shift the weights against each other, multiply where they overlap, and add.

![Three pairs of rows with the weights -0.35, 0.7 and 1, shifted by one, two and three days: two shocks are shared at lag 1 with covariance 0.455, one at lag 2 with covariance -0.35, none at lag 3](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/moving_average_models_overlap.svg)

At lag 1 this gives $1\cdot0.7+0.7\cdot(-0.35)=0.455$, at lag 2 $1\cdot(-0.35)=-0.35$, and from lag 3 on nothing. In general, with $\theta_0=1$,

$$
\gamma(h)=\sigma_w^2\sum_{j=0}^{q-h}\theta_j\theta_{j+h}\quad\text{for }0\leq h\leq q,\qquad\gamma(h)=0\quad\text{for }h>q .
$$

Nothing in this formula depends on $t$. A moving average is therefore [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) for any values of the $\theta_j$, without a condition like the triangle of the autoregressive models.

The exact zero after lag $q$ is the fingerprint of the model. In a sample the [autocorrelations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) there are only near zero, inside a band. The partial autocorrelations do not stop but fade.

```python
from statsmodels.tsa.arima_process import ArmaProcess

print(ArmaProcess(ar=[1], ma=[1, 0.5]).acf(4))          # 1, 0.4, 0, 0
print(ArmaProcess(ar=[1], ma=[1, 0.7, -0.35]).acovf(4)) # 1.6125, 0.455, -0.35, 0
```

## Neighbors can never be strongly correlated

For an MA(1) with any $\theta$ the calculation above gives

$$
\rho(1)=\frac\theta{1+\theta^2}.
$$

![The correlation of neighbors as a function of theta rises to 0.5 at theta = 1 and falls again; the values 0.5 and 2 both give 0.4](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/moving_average_models_limit.svg)

A large $\theta$ does not mean a strong correlation. Since $(1-\theta)^2\geq0$, we have $2\theta\leq1+\theta^2$, and therefore $\rho(1)\leq1/2$. In the same way $\rho(1)\geq-1/2$. If a series has a first autocorrelation of 0.8, an MA(1) cannot describe it. The best case is $\theta=1$, where half of the shocks in $X_t$ are also in $X_{t+1}$.

The curve shows a second peculiarity. Each value of $\rho(1)$ below the limit is reached twice, for example 0.4 by $\theta=0.5$ and by $\theta=2$. The data cannot tell the two apart. The note on [invertibility](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/invertibility.md) explains which one is chosen and why.

## Forecasts reach q steps, and no further

After the fifth day, what is the level tomorrow? The rain of tomorrow is unknown, and its best forecast is 0. But half of today's rain of −1 is still on its way: $10+0.5\cdot(-1)=9.5$. For the day after tomorrow, both rainfalls that matter lie in the future. The forecast is the mean, 10, and it stays there. The standard deviation of the error is 1 for tomorrow and $\sqrt{1.25}=1.12$ from then on.

We cheated a little, because today's rain is not in the record. It can be reconstructed. Solve the equation for the last shock,

$$
w_t=x_t-10-0.5w_{t-1},
$$

and start with $w_0=0$. From the levels 12, 10, 9.5, 11, 9.5 follow $w_1=2$, $w_2=0-1=-1$, $w_3=-0.5+0.5=0$, and then 1 and −1. This is the rain we started with.

## Estimation: the predictors are invisible

This reconstruction is also the key to the estimation. In an autoregressive model the predictors are past values, and one regression does it. Here the predictors are the shocks. They can only be calculated if $\theta$ is known, and $\theta$ is what we want.

As an example take the yearly changes of the flow of the [Nile](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md), 99 values. Their autocorrelation is $-0.40$ at lag 1 and close to zero afterwards. There is a simple reason for a negative value. If each year's flow is a slowly moving level plus an independent fluctuation $e_t$, the change contains $e_t-e_{t-1}$, and the next change $e_{t+1}-e_t$. They share $e_t$ with opposite signs. A constant level would give exactly $-0.5$.

One might solve $\theta/(1+\theta^2)=-0.40$ and get $\theta=-0.50$. The other way is to try many values. For each candidate $\theta$ calculate the shocks one after the other, add up their squares, and keep the $\theta$ with the smallest sum.

![Left: the sum of squared shocks as a function of theta has a flat minimum at -0.75, while the value from the autocorrelation lies at -0.50; right: in 4,000 simulated series the estimates by least squares scatter closely around -0.73, those from the autocorrelation widely and off center](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/moving_average_models_nile.svg)

The minimum is at $-0.75$. Maximum likelihood, which treats the unknown first shock more carefully, gives $-0.73$:

```python
import numpy as np
import statsmodels.api as sm
from statsmodels.tsa.arima.model import ARIMA

flow = sm.datasets.nile.load_pandas().data["volume"].to_numpy()
fit = ARIMA(np.diff(flow), order=(0, 0, 1), trend="n").fit()
print(fit.params.round(2))     # theta -0.73, noise variance 20600
print(fit.forecast(3).round(1))   # 58.4, 0, 0
```

Why not use the simple way through $r_1$? The right panel compares both on 4,000 simulated series of the same length with $\theta=-0.73$. The estimates by least squares have a standard deviation of 0.08. Those from $r_1$ scatter almost twice as much and are off center, and in a third of the series they do not exist at all, because $r_1$ falls beyond $\pm0.5$. One autocorrelation contains only a part of the information.

The forecast says that the flow rises by 58 in 1971, from 740 to 798, and does not change after that. The model takes most of the last drop for a fluctuation that will not last. This is the ARIMA(0,1,1) model, and its forecast is that of [simple exponential smoothing](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md) with the weight $1+\theta=0.27$ for the newest value.

The order $q$ is chosen as for autoregressive models: the autocorrelations suggest candidates, an information criterion compares them, and the remaining shocks must look like white noise. See [time series modeling](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/time_series_modeling.md).

## Not the moving average of a chart

In a price chart, "moving average" means something else: the mean of the last $k$ *observed* values, or an exponentially weighted one. This is a tool for smoothing. It has no unknown shocks and no parameters to estimate, and it makes no statement about how the data arose. [Lesson 8](https://github.com/djeada/Statistics-Notes/blob/main/course/08-moving-averages-and-exponential-smoothing/theory.md) of the course deals with it.

But there is a connection that is worth knowing. Smooth white noise with the mean of the last nine values. Each result is $\frac19(w_t+\ldots+w_{t-8})$, so apart from the scale this is an MA(8) with all $\theta_j=1$.

![Above 160 independent random numbers, below the mean of the last nine, which moves in long waves that look like cycles](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/moving_average_models_smoother.svg)

The lower curve seems to have booms and recessions. None of them exists in the numbers above. Neighboring means share eight of nine values and have the correlation $8/9=0.89$. The correlation falls in a straight line and reaches zero at lag 9. Whoever smooths a series first and then looks for cycles or correlations in the result finds what the smoothing has put there.

## Questions

**1.** For a series of 500 values, $r_1=0.62$ and all later autocorrelations lie within the band. Is an MA(1) a good model?

<details>
<summary>Answer</summary>

No. An MA(1) has at most $\rho(1)=0.5$, and with 500 values the error of $r_1$ is well below 0.1. Moreover, no stationary process can have $\rho(1)=0.62$ and zeros afterwards, as question 3 of the note on the [autocovariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocovariance_function.md) shows for 0.6. So some of the later autocorrelations cannot be zero, even if none of them stands out. Try a model with two or more lags and look at the partial autocorrelations.

</details>

**2.** Every day a shop reports the sales of the last seven days. The sales of single days are independent with equal variance. What is the correlation between today's and yesterday's report, and between today's and that of a week ago?

<details>
<summary>Answer</summary>

Two neighboring reports share six of seven days, so the correlation is $6/7=0.86$. After seven days they share nothing, and it is 0. The reports look like a stable trend, but the high correlation says only that they are made of the same numbers. To see whether anything has changed, compare reports that are a week apart.

</details>

**3.** Calculate $\gamma(0)$, $\rho(1)$ and $\rho(2)$ of $X_t=w_t+0.4w_{t-1}+0.4w_{t-2}$ with $\sigma_w^2=1$. What does the model forecast three steps ahead?

<details>
<summary>Answer</summary>

$\gamma(0)=1+0.16+0.16=1.32$, $\gamma(1)=0.4+0.4\cdot0.4=0.56$ and $\gamma(2)=0.4$. So $\rho(1)=0.424$ and $\rho(2)=0.303$. The two coefficients are equal, but the first autocorrelation is larger, because two pairs of weights overlap at lag 1. Three steps ahead all shocks are in the future, and the forecast is the mean 0.

</details>

**4.** A machine fills bottles. The operator corrects the setting after every bottle by exactly the last deviation from the target. The deviations without corrections would be independent $w_t$. What does he achieve?

<details>
<summary>Answer</summary>

Let $s_t$ be the setting for bottle $t$, as a deviation from the right one. The bottle deviates by $s_t+w_t$, and he subtracts just this, so the new setting is $s_t-(s_t+w_t)=-w_t$. The next bottle then deviates by $w_{t+1}-w_t$. This is an MA(1) with $\theta=-1$. Its variance is $2\sigma_w^2$, twice as much as if he had done nothing, and neighbors have the correlation $-0.5$. Reacting to pure noise doubles its variance.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/dependence_and_identification.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/moving_average_models.ipynb).
