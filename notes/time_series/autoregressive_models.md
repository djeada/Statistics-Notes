# Autoregressive Models

It is noon and the thermometer shows 2 °C. For this time of the year 5 °C is normal. What do you forecast for tomorrow?

"5 °C" ignores what you see. "2 °C" assumes that tomorrow copies today. Experience suggests something in between: the cold will not disappear overnight, but it will probably ease. A model that says this in numbers is

$$
X_t=5+0.7\thinspace(X_{t-1}-5)+w_t .
$$

Of today's deviation from normal, 70% remains tomorrow, and a new random influence $w_t$ is added. For today's 2 °C the forecast is $5+0.7\cdot(-3)=2.9$ °C. (The weather is invented. It is the same as in the note on the [autocovariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocovariance_function.md).)

This is a [regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md) of the series on its own past, an *autoregressive model*. The general form with $p$ lags, AR($p$) for short, is

$$
X_t=c+\phi_1X_{t-1}+\phi_2X_{t-2}+\ldots+\phi_pX_{t-p}+w_t ,
$$

where $w_t$ is [white noise](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stochastic_processes_and_white_noise.md) with the variance $\sigma_w^2$, uncorrelated with everything that came before. What makes the model more than a regression is that each output becomes the next input. A single cold day affects all the days after it.

## One lag: mean, variance and memory

Sort the constants in our example, and the equation reads $X_t=1.5+0.7X_{t-1}+w_t$. The *intercept* 1.5 is not the mean. To find the mean from $c$ and $\phi$, take expectations on both sides. In a [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) series $X_t$ and $X_{t-1}$ have the same mean $\mu$, so $\mu=c+\phi\mu$ and

$$
\mu=\frac c{1-\phi}=\frac{1.5}{0.3}=5 .
$$

The same idea gives the variance. $X_{t-1}$ and $w_t$ are uncorrelated, so their variances add, and the variance $\gamma(0)$ is the same on both sides:

$$
\gamma(0)=\phi^2\gamma(0)+\sigma_w^2\qquad\Longrightarrow\qquad\gamma(0)=\frac{\sigma_w^2}{1-\phi^2}.
$$

If the daily influence has the variance 2.04, the temperatures have $2.04/0.51=4$, a standard deviation of 2 °C. The series varies more than the noise that drives it, because today's noise is still around tomorrow.

How long is it around? Replace $X_{t-1}$ by its own equation, then $X_{t-2}$, and so on:

$$
X_t-\mu=w_t+\phi w_{t-1}+\phi^2w_{t-2}+\phi^3w_{t-3}+\ldots
$$

The influence of a day fades by the factor $\phi$ per step. For $\phi=0.7$ half of it is gone after $\ln0.5/\ln0.7=1.9$ days, for $\phi=0.95$ only after 13.5.

The covariance of two days $h$ steps apart follows in the same way. After $h$ substitutions, $X_t-\mu$ is $\phi^h(X_{t-h}-\mu)$ plus noise that is younger than $X_{t-h}$ and uncorrelated with it. Hence $\gamma(h)=\phi^h\gamma(0)$, and the [autocorrelation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) is

$$
\rho(h)=\phi^h .
$$

![Four series driven by the same noise: for phi = -0.7 a rapid zigzag, for 0.7 short waves near zero, for 0.95 long waves, for 1 a random walk that drifts to -10](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autoregressive_models_paths.svg)

All four series use the same 150 random numbers. A negative $\phi$ makes a zigzag. The closer $\phi$ is to 1, the longer the excursions.

The derivation needed $|\phi|<1$. For $\phi=1$ the equation $\gamma(0)=\gamma(0)+\sigma_w^2$ has no solution. This is the [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md), which has no mean to return to. For $|\phi|>1$ deviations grow and the series explodes. (Mathematically there is a stationary solution in this case too, but it builds the present from future noise and is useless for forecasting.) Compare the two lower pictures: over 150 steps a series with $\phi=0.95$ is hard to distinguish from a random walk.

## Two lags: the triangle

With two lags, stationarity is again a question of whether a deviation fades. The note on [difference equations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/difference_equations.md) shows that this happens if both roots of

$$
g(r)=r^2-\phi_1r-\phi_2
$$

are smaller than 1 in absolute value. We can turn this into three conditions on the coefficients that need no roots.

Suppose first that the roots are complex. They are a mirrored pair, and their product is the square of their distance from zero. The product of the roots of $g$ is $-\phi_2$. So $-\phi_2<1$ is all that is needed.

If the roots are real and lie between $-1$ and 1, the parabola $g$ must be positive at both ends, $g(1)>0$ and $g(-1)>0$. Written out, this is $\phi_1+\phi_2<1$ and $\phi_2-\phi_1<1$. It could also be positive there if both roots are beyond 1, or both below $-1$. But then their product would be larger than 1, which $|\phi_2|<1$ excludes. So an AR(2) is stationary exactly if

$$
\phi_1+\phi_2<1,\qquad\phi_2-\phi_1<1,\qquad|\phi_2|<1 .
$$

These lines enclose a triangle.

![A triangle with corners (-2,-1), (2,-1) and (0,1), divided by the parabola into real roots above and complex roots below; four points with their autocorrelations: a smooth decay, an alternating decay, a wave of period 12, and a rapid wave of period just under 3](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autoregressive_models_triangle.svg)

Below the dashed parabola $\phi_1^2+4\phi_2=0$ the roots are complex and the autocorrelations form waves. Model C, $X_t=1.5X_{t-1}-0.75X_{t-2}+w_t$, is stationary although one coefficient is larger than 1. The triangle also shows that no coefficient has a meaning of its own. Whether 0.7 at the first lag is harmless depends on the second.

The mean is now $\mu=c/(1-\phi_1-\phi_2)$, by the same argument as before. For the variance, multiply the equation by $X_t$ and take expectations. With deviations from the mean this gives $\gamma(0)=\phi_1\gamma(1)+\phi_2\gamma(2)+\sigma_w^2$, or

$$
\gamma(0)=\frac{\sigma_w^2}{1-\phi_1\rho(1)-\phi_2\rho(2)}.
$$

For model C, $\rho(1)=0.857$ and $\rho(2)=0.536$, so the denominator is $1-1.286+0.402=0.116$. The series has 8.6 times the variance of its noise.

For more lags there is no such simple picture. One calculates the roots, `np.roots([1, -phi1, ..., -phip])`, and checks that all are smaller than 1 in size.

## Estimating the coefficients

Since the model is a regression, least squares can do the work. Each row of the table holds one day and the day before. From the eight temperatures 3, 5, 4, 6, 8, 7, 5, 2 we get seven such pairs, and the line through them has the intercept 3.10 and the slope 0.40. Nobody would trust seven points, and rightly so: the estimated standard error of the slope is 0.48.

There is a subtler problem. In an ordinary regression the slope is right on average. Here it is not.

![Histograms of 20,000 estimates of phi: for 30 days they are wide and lean to the left with a mean of 0.59, for 300 days they are narrow around 0.69](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autoregressive_models_estimates.svg)

From 30 days of our weather the slope averages 0.59 instead of 0.7. The mean is estimated from the same few days. In a short record the series appears to return to its average more quickly than it really does, because the average was calculated from it. The bias is roughly $-(1+3\phi)/n$, here $-0.10$ for $n=30$ and $-0.01$ for $n=300$. For $\phi$ near 1 the distribution becomes so skewed that the usual tests fail, and one uses the unit root tests described under [stationarity](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md).

Two other methods give nearly the same values in long series. The [Yule-Walker equations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/yule_walker_equations.md) use the autocorrelations, and maximum likelihood also makes use of the first $p$ observations. That note compares them.

Now a real series, the yearly sunspot numbers from 1700 to 2008. The [partial autocorrelations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) suggested two lags, with something left at lags 6 to 9.

```python
import statsmodels.api as sm
from statsmodels.tsa.ar_model import AutoReg
from statsmodels.tsa.arima.model import ARIMA

spots = sm.datasets.sunspots.load_pandas().data["SUNACTIVITY"]
print(AutoReg(spots, 2).fit().params.values.round(2))                # 14.91, 1.39, -0.69
print(ARIMA(spots, order=(2, 0, 0)).fit().params.values.round(2))    # 49.75, 1.39, -0.69, 274.73
```

Both programs agree on the coefficients, and both call their first number "const". But `AutoReg` reports the intercept, 14.9, and `ARIMA` the mean, 49.7. (The last number is the noise variance.) Confusing them gives absurd forecasts.

## How many lags?

Every additional lag makes the residuals smaller, even a useless one. An *information criterion* sets a price for it. AIC adds 2 per parameter to minus twice the log-likelihood, BIC adds $\ln n$. Smaller is better, and only differences count. All models must be fitted to the same years, here from 1712 on.

| Lags | Residual standard deviation | AIC | BIC |
| ---: | ---: | ---: | ---: |
| 1 | 23.2 | 2716 | 2727 |
| 2 | 16.6 | 2520 | 2534 |
| 3 | 16.4 | 2516 | 2535 |
| 8 | 15.4 | 2488 | 2525 |
| 9 | 14.9 | 2471 | 2511 |
| 10 | 14.9 | 2473 | 2517 |

The second lag improves the fit enormously, and nine lags are best by both criteria. The criteria rank the candidates that you offer. They do not say whether any of them is good, so the residuals have to be examined as well, see [time series modeling](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/time_series_modeling.md).

## Forecasts return to the mean

To forecast two days ahead we need tomorrow's temperature, which we do not have. The best substitute is its forecast. From 2 °C today, tomorrow is $5+0.7\cdot(-3)=2.9$, the day after $5+0.7\cdot(-2.1)=3.53$, then 3.97, and so on. In general, after $h$ steps

$$
\hat x_{t+h}=\mu+\phi^h(x_t-\mu).
$$

Every stationary autoregressive model forecasts a return to the mean. It can do so in waves, if the roots are complex, but far ahead the forecast is always $\mu$. The model says that the present is forgotten.

The error of this forecast consists of the noise that has not arrived yet. The noise of the last day enters fully, that of the day before with the factor $\phi$, and so on. As these are uncorrelated,

$$
\mathrm{Var}(\text{error after }h\text{ steps})=\sigma_w^2\bigl(1+\phi^2+\phi^4+\ldots+\phi^{2(h-1)}\bigr).
$$

For tomorrow the standard deviation is $\sqrt{2.04}=1.43$ °C, for the day after $\sqrt{2.04\cdot1.49}=1.74$ °C, and in the long run it reaches 2 °C, the standard deviation of the temperatures themselves. From then on the forecast is no better than knowing the season.

![Left: eight observed temperatures, then forecasts that rise from 2.9 to the mean 5 with 95% limits about 4 degrees to either side; right: the typical error levels off quickly for phi = 0.7, later for 0.95 and never for phi = 1](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autoregressive_models_forecast.svg)

The limits in the figure assume that $\phi$ and $\mu$ are known and that the noise is normal. With estimated coefficients the true uncertainty is larger, and $1.96$ is right only for normal noise.

## The sun, twenty years ahead

We fit both models to the years up to 1988, and compare the forecasts with what the sun did afterwards.

![Sunspots from 1940 to 2008; from 1989 on the forecast with nine lags follows both later cycles closely, while the forecast with two lags sinks to the mean after one cycle](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autoregressive_models_sunspots.svg)

With two lags the wave is gone after one cycle. With nine lags the model predicts the peak around 2000 more than ten years in advance. The typical error over twenty years is 15 with nine lags and 30 with two, against 53 for the constant mean.

This looks almost too good, and it is. 1988 was a lucky start. Repeat the exercise from every year between 1900 and 1988, and the typical errors are 34 with nine lags, 48 with two, and 52 for the mean. The longer model is still clearly better. Its error grows from 18 after one year to 39 after twenty. A single test period can flatter a model, which is why one uses [many starting points](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md).

The picture also shows what the model does not know. The lower limit falls to $-54$ sunspots. The equation is linear and its noise is symmetric, so nothing keeps the values above zero. And it treats rises and falls alike, while the sun does not: the number went up in 127 years and down in 180, because it climbs fast and falls slowly. A square root transformation helps with the first point, but not with the second.

A larger danger is a series whose mean is not constant. A trend, a season or a jump produces high autocorrelation, and an autoregressive model will fit it with a coefficient near 1 (question 3). Deal with these first, by modeling them or by taking [differences](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md).

## Questions

**1.** The model is $X_t=3+0.6X_{t-1}-0.2X_{t-2}+w_t$, and the last two values are 5 and then 10. Forecast the next three values. Where do the forecasts end?

<details>
<summary>Answer</summary>

$3+0.6\cdot10-0.2\cdot5=8$, then $3+0.6\cdot8-0.2\cdot10=5.8$, then $3+0.6\cdot5.8-0.2\cdot8=4.88$. The forecast replaces the missing observation one step at a time. The mean is $3/(1-0.6+0.2)=5$. The third forecast already lies slightly below it, because the roots are complex and the approach is a strongly damped wave.

</details>

**2.** Which of these pairs $(\phi_1,\phi_2)$ belong to stationary models: $(0.4,0.5)$, $(0.7,0.4)$, $(-1.2,-0.5)$?

<details>
<summary>Answer</summary>

The first is stationary, since $0.4+0.5=0.9<1$ and the other two conditions hold. The second is not: $0.7+0.4=1.1$, although both numbers are smaller than 1. The third is stationary: $-1.7<1$, $-0.5+1.2=0.7<1$ and $0.5<1$, although $\phi_1$ is beyond $-1$.

</details>

**3.** An AR(1) model fitted to the flow of the Nile from 1871 to 1970 gives $c=452.8$ and $\phi=0.504$. The last value is 740. To which level do the forecasts return, and what is wrong with that?

<details>
<summary>Answer</summary>

To $452.8/(1-0.504)=913$. But since 1899 the mean flow was only 850. The level had dropped around 1898, as the note on the [autocorrelation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) shows, and the model knows only one mean for all hundred years. It explains the jump as memory and forecasts a return to a level that no longer exists.

</details>

**4.** You read the thermometer only every second day. Which model do these values follow, if the daily values follow ours?

<details>
<summary>Answer</summary>

Insert the equation into itself once: $X_t-5=0.49(X_{t-2}-5)+w_t+0.7w_{t-1}$. This is again an AR(1), with $\phi=0.49$ and noise of the variance $2.04\cdot(1+0.49)=3.04$. The mean and the variance stay the same, $3.04/(1-0.49^2)=4$. So a coefficient has a meaning only together with the time step. A daily 0.7 and a two-day 0.49 describe the same weather.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/dependence_and_identification.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/autoregressive_models.ipynb).
