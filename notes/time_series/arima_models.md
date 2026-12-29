# ARIMA and Seasonal ARIMA Models

On Mauna Loa in Hawaii the carbon dioxide in the air has been measured since 1958. It rises from year to year, and within each year it goes up until May and down until autumn. Suppose it is the end of 1991 and you are to forecast every month of the next ten years, with an honest statement of how far off you may be.

An ARIMA model does this in three moves. It takes differences until the series no longer wanders off. It describes what is left with a few numbers: how much of the last values, and of the last surprises, carries over. Then it undoes the differences and adds everything up again. The letters stand for these parts: autoregressive (AR), integrated (I), moving average (MA).

The data are the monthly means of the weekly samples that come with statsmodels (`statsmodels.datasets.co2`), from January 1965 on, because no month is missing after that. The model sees the 324 months until December 1991. The other 120 wait.

## The I: work with changes

Four months are enough to see what differences do.

| | December | January |
| --- | ---: | ---: |
| 1990 / 1991 | 354.14 | 354.68 |
| 1991 / 1992 | 355.02 | 355.90 |

The *first difference* compares neighbors. From December 1991 to January 1992 the value rose by 0.88 ppm (parts per million). The *seasonal difference* compares a month with the same month of the year before. From January 1991 to January 1992 it was $355.90-354.68=1.22$.

Both can be combined. This January rose by 0.88, last January by $354.68-354.14=0.54$. The difference, 0.34 ppm, says how much more happened than a year ago. With the [backshift operator](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/backward_shift_operator.md) $B$, which turns $x_t$ into $x_{t-1}$, this is

$$
(1-B)(1-B^{12})x_t=x_t-x_{t-1}-x_{t-12}+x_{t-13}.
$$

![Four panels: the rising wave of CO2, the monthly changes that keep the season, the yearly changes that wander slowly between 0 and 3 ppm, and the change of the yearly change, which scatters around zero](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/arima_models_differences.svg)

The monthly changes have lost the rise and kept the season. The yearly changes have lost the season, but their level still wanders: in some periods CO₂ grows by 1 ppm per year, in others by 2 or 3. Only the fourth series scatters around a fixed level. That is what we need, a [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) series.

Why not one more difference, to be safe? Because differences of noise are noisier. If $z_t=w_t$ is already pure noise with variance $\sigma_w^2$, then $w_t-w_{t-1}$ has the variance $2\sigma_w^2$ and, since neighbors share one term with opposite signs, the autocorrelation $-0.5$ at lag 1. The CO₂ shows it. The standard deviations are

| Differences | none | monthly | yearly | both | both, and monthly again |
| --- | ---: | ---: | ---: | ---: | ---: |
| standard deviation (ppm) | 10.95 | 1.19 | 0.60 | **0.41** | 0.65 |
| autocorrelation at lag 1 | 0.99 | 0.70 | 0.77 | $-0.29$ | $-0.61$ |

Take the smallest number of differences that stops the wandering. A spread that rises again, and a lag 1 autocorrelation near $-0.5$ or below, are signs that you took one too many. The number of ordinary differences is called $d$, that of seasonal ones $D$. Here $d=1$ and $D=1$.

## The AR and the MA: two kinds of memory

What is left after differencing need not be noise. An [autoregressive](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) part remembers *values*: a share $\phi_1$ of the last value goes into the next one, and so the memory fades but never ends. A [moving average](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md) part remembers *surprises*: a share $\theta_1$ of the last noise value is added once more, and then it is forgotten. An ARMA(1,1) model has both:

$$
x_t=\phi x_{t-1}+w_t+\theta w_{t-1}.
$$

Such a mixture arises easily. Let the true state follow an AR(1) model $s_t=\phi s_{t-1}+u_t$, and let our instrument add its own noise, $x_t=s_t+v_t$. Then

$$
x_t-\phi x_{t-1}=u_t+v_t-\phi v_{t-1}.
$$

The right-hand side is correlated with its neighbor through $v$, and with nothing further away. That is a moving average of order 1, with a negative $\theta$ if $\phi$ is positive. Measured with error, an AR(1) series becomes ARMA(1,1). In the same way a random walk measured with error becomes ARIMA(0,1,1).

To see how a surprise travels, put one unit of noise into the equation and follow it. At once it adds 1. After one step it adds $\phi+\theta$, once through the last value and once directly. From then on it shrinks by the factor $\phi$ per step. These weights are called $\psi_j$:

$$
\psi_0=1,\qquad \psi_j=\phi^{j-1}(\phi+\theta)\quad\text{for }j\ge1.
$$

For $\phi=0.7$ and $\theta=0.2$ they are 1, 0.9, 0.63, 0.441 and so on. They give the autocorrelations as well, because $x_t$ is the sum of all past noise values with these weights, and $x_t$ and $x_{t-1}$ are correlated only through the noise they share. With geometric series,

$$
\gamma(0)=\sigma_w^2\left(1+\frac{0.9^2}{1-0.7^2}\right)=2.588\thinspace\sigma_w^2,\qquad
\gamma(1)=\sigma_w^2\left(0.9+\frac{0.7\cdot0.9^2}{1-0.7^2}\right)=2.012\thinspace\sigma_w^2,
$$

so $\rho(1)=0.777$, and then $\rho(2)=0.7\cdot0.777=0.544$ and $\rho(3)=0.381$. The moving average sets the first value, the autoregression the decay.

One trap belongs here. If $\theta=-\phi$, all $\psi_j$ after the first are zero, and $x_t$ is plain noise. The model $x_t=0.5x_{t-1}+w_t-0.5w_{t-1}$ looks as if it had memory and has none. If a program reports an AR and an MA coefficient of about the same size with opposite signs, leave out both.

## One model written out

A seasonal model has the short name $(p,d,q)(P,D,Q)$ with the season $s$ as an index. The first bracket counts AR terms, differences and MA terms at the lags 1, 2, ..., the second one the same at the lags $s$, $2s$, .... For CO₂ we try $(0,1,1)(0,1,1)_{12}$. In operators,

$$
(1-B)(1-B^{12})x_t=(1+\theta B)(1+\Theta B^{12})w_t .
$$

Multiply both sides out and leave only $x_t$ on the left:

$$
x_t=x_{t-1}+x_{t-12}-x_{t-13}+w_t+\theta w_{t-1}+\Theta w_{t-12}+\theta\Theta w_{t-13}.
$$

The product of the two brackets also produces the term at lag 13. Its coefficient is not a free parameter. With seasonal AR terms it is the same: $(1-\phi B)(1-\Phi B^{12})x_t=w_t$ means $x_t=\phi x_{t-1}+\Phi x_{t-12}-\phi\Phi x_{t-13}+w_t$.

Why this model? Call the differenced series $z_t$. It is a sum of four noise values, and we get its autocovariances by counting which ones $z_t$ and $z_{t-h}$ share. At lag 1 these are $w_{t-1}$ and $w_{t-13}$, at lag 12 $w_{t-12}$ and $w_{t-13}$, at lag 11 only $w_{t-12}$, and at lag 13 only $w_{t-13}$. Divided by $\gamma(0)=\sigma_w^2(1+\theta^2)(1+\Theta^2)$ this gives

$$
\rho(1)=\frac{\theta}{1+\theta^2},\qquad \rho(12)=\frac{\Theta}{1+\Theta^2},\qquad \rho(11)=\rho(13)=\rho(1)\rho(12),
$$

and zero everywhere else. Now look at the data.

![Autocorrelations of the differenced series: minus 0.29 at lag 1, 0.21 at lag 11, minus 0.43 at lag 12, all others small; diamonds of the fitted model lie close to these bars](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/arima_models_acf.svg)

Two large negative bars at 1 and 12, a positive one at 11, and nothing else outside the band (0.06 at lag 13 is lower than expected). This is how a plot suggests a model: not by a table of rules, but because we know which equation leaves this trace.

The noise values are not observed, so the coefficients cannot be found by least squares. The program maximizes the likelihood. For given $\theta$ and $\Theta$ it can compute the noise step by step from the data, and it searches for the pair that makes these values most plausible.

```python
from statsmodels.datasets import co2
from statsmodels.tsa.statespace.sarimax import SARIMAX

x = co2.load_pandas().data["co2"].resample("MS").mean()["1965":"1991"]
model = SARIMAX(x, order=(0, 1, 1), seasonal_order=(0, 1, 1, 12)).fit(disp=0)
print(model.params.round(4).tolist())   # [-0.3847, -0.8332, 0.0925]
```

So $\theta=-0.385$, $\Theta=-0.833$ and $\sigma_w=\sqrt{0.0925}=0.304$ ppm. Negative signs mean that surprises are partly taken back. If a month comes out 1 ppm too high, the forecast for the next one rises by only $1+\theta=0.615$. The rest is regarded as an accident of that month. This is the same rule as in [exponential smoothing](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md) with $\alpha=0.615$.

## The next value by hand

For January 1992 we need the three values from the table above and the noise of the same three months, which the fitted model reports: 0.052 for December 1991, $-0.467$ for January 1991, 0.272 for December 1990. The new noise value $w_t$ is unknown, and its best guess is zero.

$$
\hat x=\underbrace{355.02+354.68-354.14}_{355.56}-0.385\cdot0.052-0.833\cdot(-0.467)+0.321\cdot0.272=356.02.
$$

The first part says: like last January, on this year's level. The rest corrects it. Last January was unusually low by 0.467, so its rise should not simply be repeated, and this adds 0.39 ppm. The true value was 355.90.

For February the same equation is used again. The unknown value of January is replaced by its forecast 356.02 and its noise by zero. One goes on like this for as many months as wanted.

## Why the interval widens

How large is the error $h$ steps ahead? The future values and their forecasts follow the same equation. They start from the same known past. The only thing the forecasts lack is the future noise. Subtract the two, and the past cancels. What remains is the noise since the origin $T$, and every piece of it has traveled some steps, so it counts with its weight $\psi_j$:

$$
x_{T+h}-\hat x_{T+h}=w_{T+h}+\psi_1w_{T+h-1}+\psi_2w_{T+h-2}+\dots+\psi_{h-1}w_{T+1}.
$$

The noise values are uncorrelated, so their variances add:

$$
\sigma_h^2=\sigma_w^2\left(1+\psi_1^2+\psi_2^2+\dots+\psi_{h-1}^2\right).
$$

Each step adds a square, and squares are not negative. So the interval $\hat x_{T+h}\pm1.96\sigma_h$ never becomes narrower. How fast it grows depends on the weights.

In an AR(1) model $\psi_j=\phi^j$. Say $\phi=0.8$, $\sigma_w=1$ and the last value is 5. The forecast for two steps ahead is $0.8^2\cdot5=3.2$, its variance $1+0.8^2=1.64$, and the interval $3.2\pm1.96\sqrt{1.64}$ reaches from 0.69 to 5.71. Far ahead the forecast goes to the mean 0 and the variance to $1/(1-0.8^2)=2.78$. That is the variance of the series itself. The model then knows no more than its mean and its spread, but it also does not get worse.

In a random walk every surprise stays for good, $\psi_j=1$, so $\sigma_h^2=h\sigma_w^2$ and the interval grows without limit, like $\sqrt h$. In ARIMA(0,1,1) only the share $1+\theta$ stays, and

$$
\sigma_h^2=\sigma_w^2\bigl(1+(h-1)(1+\theta)^2\bigr).
$$

With two differences a surprise changes the slope, its effect grows from step to step ($\psi_j=j+1$), and the interval opens like a trumpet. The choice of $d$ is thus a statement about the distant future.

![Left: standard errors against the horizon; flat for an AR(1), slowly growing for ARIMA(0,1,1), like a square root for the random walk, steep for two differences. Right: the formula for the CO2 model and the observed size of the errors for 1 to 36 months agree roughly](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/arima_models_widening.svg)

For CO₂ the weights are 0.615 for the first eleven months, as in ARIMA(0,1,1). So the standard error one year ahead is

$$
\sigma_{12}=0.304\sqrt{1+11\cdot0.615^2}=0.69\text{ ppm}.
$$

After that the season has its turn: $\psi_{12}=0.615+1-0.833=0.782$. The weights go on rising once a year, because a surprise may also mean that the yearly growth has changed. After ten years the standard error is 3.7 ppm.

## Which orders

The number of differences is chosen first, from the plots. For the rest, the ACF suggests one or two candidates, and one tries their neighbors. All fits below use $d=D=1$.

| Model | AIC | Ljung-Box, 24 lags | RMSE 1992 to 2001 |
| --- | ---: | ---: | ---: |
| $(0,1,1)(0,1,1)_{12}$ | 162.7 | 0.76 | 0.87 |
| $(1,1,1)(0,1,1)_{12}$ | 163.0 | 0.74 | 0.86 |
| $(0,1,1)(1,1,1)_{12}$ | 164.0 | 0.78 | 0.89 |
| $(1,1,0)(1,1,0)_{12}$ | 233.1 | 0.003 | 2.45 |

The first three are the same model for all practical purposes. The additional terms gain nothing, so we keep the smallest. The fourth has just as few parameters as the first, but its AIC is 70 higher, its residuals are still [correlated](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/randomness_tests.md), and after ten years it is off by 4.5 ppm. It remembers values where it should take back surprises, and so it prolongs the accidents of the last two years into the future.

The AIC must not be used to choose $d$ or $D$. A model for the differences describes other numbers than a model for the values, and the likelihoods of different data cannot be compared. How the whole path from plot to choice looks, with a case where the first candidate fails, is shown in [time series modeling](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/time_series_modeling.md).

Then there is the constant. In a model with $d=1$ it is a steady slope: a constant $c$ adds $c/(1-\phi_1-\dots-\phi_p)$ per step in the long run. The class `ARIMA` of statsmodels leaves it out as soon as $d\ge1$, and without it the forecasts of a growing series level off. Write `trend="t"` if you want a slope. For $d=0$ it does estimate a `const`, but this is the *mean* of the series, not the $c$ of the equation. With $d+D=2$, as here, no constant is needed: the model takes the growth from the last years. A constant would make the growth itself grow.

## Ten years later

![Left: the forecast from December 1991 follows the observed CO2 to 2001 within a widening band. Right: the difference stays between minus 1.6 and plus 1.8 ppm while the band opens to plus or minus 7](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/arima_models_forecast.svg)

The forecast from December 1991 misses the next 120 months by 0.87 ppm (RMSE). A rule for the back of an envelope, "the same month of 1991 plus 1.56 ppm per year, the average rise of the last ten years", misses them by 1.07. The model is better by a fifth. Most of its success comes from the regularity of the series.

All 120 months lie inside the 95% interval. This does not show that the interval is good, or that it is too wide. The errors have the same early noise in common, so they stay on one side for years. It is one experiment, not 120. To check the widths we have to start from many months. With the coefficients of 1991 we forecast from every month up to 2001, up to three years ahead. The dots in the right panel further up show the result. One month ahead the observed RMSE is 0.28 ppm and the formula says 0.30. At twelve months it is 0.81 against 0.69, and 94% of the values are inside the interval.

The formula leaves something out, and it always errs in the same direction. It treats $\theta$, $\Theta$ and $\sigma_w$ as if they were known, and it assumes that the world after the origin works as before. With 324 months the first point costs little, with 40 it would matter. The second cannot be calculated. An ARIMA model knows nothing but the past of its own series. If a new policy, a new product or a new instrument changes the series, the model will notice afterwards, one surprise at a time.

[Lesson 9](https://github.com/djeada/Statistics-Notes/blob/main/course/09-differencing-and-growth-rates/theory.md) of the course practises differences and growth rates in a spreadsheet, and [lesson 25](https://github.com/djeada/Statistics-Notes/blob/main/course/25-prediction-intervals-and-forecast-uncertainty/theory.md) builds intervals from observed errors instead of a formula.

## Questions

**1.** Write out an ARIMA(1,1,0) model with $c=1$ and $\phi=0.5$ and forecast two steps after the values 120, 123. What is the slope far ahead?

<details>
<summary>Answer</summary>

The changes follow an AR(1) model: $x_t-x_{t-1}=1+0.5(x_{t-1}-x_{t-2})+w_t$, or $x_t=1+1.5x_{t-1}-0.5x_{t-2}+w_t$. The last change was 3, so the next ones are $1+0.5\cdot3=2.5$ and $1+0.5\cdot2.5=2.25$. The forecasts are 125.5 and 127.75. Far ahead each step adds $1/(1-0.5)=2$.

</details>

**2.** The model gives a standard error of 0.304 ppm for January 1992 and 0.357 ppm for February. What is the standard error for the mean of the two months?

<details>
<summary>Answer</summary>

Not $\frac12\sqrt{0.304^2+0.357^2}=0.234$, because the errors are correlated. January's error is $w_1$, February's is $w_2+0.615w_1$. The sum is $1.615w_1+w_2$, with the variance $\sigma_w^2(1.615^2+1)=3.609\sigma_w^2$. So the standard error of the mean is $0.304\sqrt{3.609}/2=0.289$. Intervals for sums and means cannot be put together from the intervals of the single months.

</details>

**3.** A colleague differences a random walk twice, fits an MA(1) model and gets $\hat\theta=-0.98$. What does this number tell?

<details>
<summary>Answer</summary>

One difference already gives the noise $w_t$. The second gives $w_t-w_{t-1}$, a moving average with $\theta=-1$. So a coefficient close to $-1$ undoes a difference that should not have been taken: $(1-B)^2x_t=(1-B)w_t$ has the factor $1-B$ on both sides. Go back to $d=1$. Note that $\Theta=-0.833$ for CO₂ is not far from this either. The season is almost fixed, and a model with twelve fixed monthly values would be a reasonable rival.

</details>

**4.** For daily sales someone fits $(0,1,1)(0,1,1)_{365}$ to two years of data. What is wrong with that?

<details>
<summary>Answer</summary>

The seasonal difference uses up the first year, so only one is left, and $\Theta$ has to be estimated from pairs of days that are a year apart, with hardly any pairs. Moreover the 14th of March is a Tuesday in one year and a Wednesday in the next. For daily data the week is the season to begin with, $s=7$. The slow yearly wave is better described by a few sine and cosine terms as [regressors](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/dynamic_regression.md).

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/arima_and_seasonality.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/arima_models.ipynb).
