# Autocorrelation Function

At Aswan the flow of the Nile was measured every year from 1871 to 1970. Some years brought twice as much water as others. If this year was wet, may a farmer expect a wet year again?

A natural answer is to pair each year with the next and to calculate the correlation of the pairs. It is 0.50. One can do the same with years two apart, three apart, and so on. The result is a list of correlations of the series with its own past, the *autocorrelation function*, or ACF. It is the most used picture in the analysis of time series, and it is easily misread. For the Nile the 0.50 will turn out to mean something other than a memory of wet years.

## By hand, with eight days

We start with a series that is short enough for paper, the eight noon temperatures from the note on the [autocovariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocovariance_function.md):

$$
3,\ 5,\ 4,\ 6,\ 8,\ 7,\ 5,\ 2 .
$$

The mean is 5 and the deviations from it are $-2,0,-1,1,3,2,0,-3$. For the lag 1, multiply each deviation by the next and add. This gives 8. For the lag 3, multiply values that are three days apart:

$$
(-2)\cdot1+0\cdot3+(-1)\cdot2+1\cdot0+3\cdot(-3)=-13 .
$$

As a yardstick we use the sum of the squared deviations, which is 28. The *sample autocorrelation* at lag $h$ is the quotient

$$
r_h=\frac{\sum_{t=1}^{n-h}(x_t-\bar x)(x_{t+h}-\bar x)}{\sum_{t=1}^n(x_t-\bar x)^2},
\qquad r_1=\frac8{28}=0.29,\qquad r_3=\frac{-13}{28}=-0.46 .
$$

![The seven pairs of neighboring days and the five pairs of days three apart as points, with lines at the mean: at lag 1 most lie in the quadrants lower left and upper right, at lag 3 they fall from upper left to lower right](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autocorrelation_function_pairs.svg)

This is almost the ordinary [correlation](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/correlation.md) of the pairs, but not quite. The ordinary one of the seven neighboring pairs is 0.35. It would use the mean of the first seven days for one variable and that of the last seven for the other, and separate standard deviations. In a stationary series both are estimates of the same number, so we use all eight days for both. The denominator contains 8 squares and the numerator only 7 products, which pulls $r_h$ toward zero. The note on the autocovariance explains why this is accepted: it guarantees that the values at all lags fit together.

What $r_h$ estimates is the autocorrelation of the process,

$$
\rho(h)=\frac{\gamma(h)}{\gamma(0)},
$$

the [autocovariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocovariance_function.md) at lag $h$ divided by the variance. It has no unit, lies between $-1$ and 1, and is the same forward and backward in time. It is a property of a [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) process. For other series $r_h$ can be calculated as well, but there is no $\rho(h)$ behind it. And if a series is constant, its variance is zero and the ACF is not defined at all.

```python
import numpy as np
from statsmodels.tsa.stattools import acf

x = np.array([3, 5, 4, 6, 8, 7, 5, 2])
print(acf(x, nlags=3).round(2))   # 1, 0.29, -0.18, -0.46
```

## Where the band comes from

Is 0.29 large? Even a series without any memory has sample autocorrelations that are not exactly zero. We need to know how large they get by chance.

Suppose the $X_t$ are independent with mean 0 and variance $\sigma^2$. This is *white noise* in its strict form. The numerator of $r_h$ is a sum of $n-h$ products $X_tX_{t+h}$. Each product has the mean 0 and the variance $E[X_t^2]E[X_{t+h}^2]=\sigma^4$. Two different products have the covariance zero, because at least one factor appears only once in them and averages out. So the numerator has the variance $(n-h)\sigma^4$. The denominator is close to $n\sigma^2$. Therefore

$$
\mathrm{Var}(r_h)\approx\frac{(n-h)\sigma^4}{(n\sigma^2)^2}=\frac{n-h}{n^2}\approx\frac1n
$$

for lags that are small compared with $n$. The sum of many products is approximately normal, so without any dependence about 95% of the values of $r_h$ fall between

$$
-\frac{1.96}{\sqrt n}\quad\text{and}\quad\frac{1.96}{\sqrt n}.
$$

This is the band that programs draw into the picture. For $n=100$ it is $\pm0.196$. For the eight days it is $\pm0.69$, and the 0.29 says nothing at all.

## The Nile

![Above the flow of the Nile from 1871 to 1970 with two levels, 1098 until 1898 and 850 afterwards; below the autocorrelations, first positive at all 20 lags and slowly falling, then inside the band after the two means are subtracted](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autocorrelation_function_nile.svg)

The picture below on the left is called a *correlogram*. The first values are 0.50, 0.38, 0.33 and 0.24, and the gray strip is the band. Eleven of the first thirteen lags lie outside. This looks like a river with a long memory.

But look at the series. Until 1898 the mean is 1098, afterwards 850. Subtract from each year the mean of its own period, and calculate again. On the right $r_1$ is 0.16, and all twenty values lie inside the band. Within each period, a wet year says hardly anything about the next one. The large autocorrelations came from the fact that two years before 1898 are both high, and two years after 1898 both low, whatever their distance.

So the farmer should not ask about last year but about the level. (We chose the break after looking at the data, and subtracting two means always lowers the autocorrelations a little. The conclusion does not depend on this. The drop is far larger than the scatter of the means, and it was already the subject of an article by G. W. Cobb, "The Problem of the Nile", in Biometrika in 1978.)

## What the band does not test

The band answers one narrow question: could this single $r_h$ be the product of pure noise? More is often read into it.

A value outside the band is not yet a discovery. The 5% hold for one lag chosen in advance. With 20 lags one expects about one false alarm. In 20,000 simulated series of white noise with $n=100$, half had at least one of 20 lags outside. A single value at lag 8 or 17, just across the line, is no reason to do anything. If you want one answer for all lags together, use the [Ljung-Box test](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/randomness_tests.md).

Nor can later lags be judged by the same band once an earlier one is large. The derivation assumed no dependence at any lag. If $\rho(1)$ is not zero, $r_2$ scatters more. *Bartlett's formula* for a process whose autocorrelations vanish from lag $h$ on is

$$
\mathrm{Var}(r_h)\approx\frac1n\Bigl(1+2\sum_{j=1}^{h-1}\rho(j)^2\Bigr).
$$

For the Nile it widens the limits from 0.196 at lag 1 to 0.24 at lag 2 and 0.29 at lag 5, so that most of the apparent memory after lag 4 is no longer remarkable. The function `plot_acf` of statsmodels draws this growing band by default, other programs the constant one. The estimates at neighboring lags are also correlated with each other. A smooth wave in a correlogram may be a single accident.

The band is also silent about the cause. Memory, a jump, a slow trend and a season all give large values of $r_h$. The picture of the series itself has to come first.

And a series that stays inside the band everywhere need not be independent. The ACF sees only linear relations. The daily returns of a share price are nearly uncorrelated, and yet turbulent days come in clusters. That shows in the ACF of the squares, see [financial series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/financial_time_series_models.md).

For the residuals of a fitted model the band is too wide at the first lags, because the fit has already removed part of the autocorrelation there. At long lags few pairs remain, and pictures usually stop at a quarter of $n$ or earlier.

## Four shapes

With this caution in mind, the overall shape of a correlogram says more than its single values.

![Correlograms of four series: carbon dioxide falls slowly from 0.99, the Pacific temperature swings with period 12 without fading, the sunspots swing with period about 11 and fade, the yearly changes of the Nile have one value of -0.40 at lag 1](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autocorrelation_function_shapes.svg)

The *carbon dioxide* in the air over Hawaii, 1958 to 2001, rises all the time. The ACF starts at 0.99 and is still 0.87 after two years. Such a slow decline is the mark of a series whose level moves, by a trend, a jump or a [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md). It says that the mean has to be dealt with first, by subtraction of a trend or by [differences](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/backward_shift_operator.md).

The *sea temperature* off the coast of Peru and Ecuador, monthly from 1950 to 2010, has a peak of 0.74 at lag 12 and troughs in between. The waves hardly get smaller. This is a season, tied to the calendar. A peak at lag 12 does not yet tell how the season should be modeled. Subtract from each month its own long-term mean, and here $r_{12}$ becomes $-0.04$: the whole peak was the fixed calendar. In other series something remains, because an unusual December is followed by an unusual December a year later. Then a [seasonal model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) is needed.

The *sunspots* swing too, with a period of 10 to 11 years, but the waves fade. This cycle has no calendar. Its length varies, and after a few rounds it is out of step with itself. The note on [difference equations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/difference_equations.md) explains how such waves arise.

The *changes of the Nile* from one year to the next have a single large value, $r_1=-0.40$, and then nothing. A year with a high random value produces a rise followed by a fall. (The value at lag 8 is slightly outside the band. One of 24 may be.) A function that stops after a few lags belongs to a [moving average model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md).

## The partial autocorrelation

Correlation is handed on. If today depends on yesterday, and yesterday on the day before, then today is also correlated with the day before yesterday, although there is no direct tie. In an autoregressive model $X_t=0.7X_{t-1}+w_t$, with noise $w_t$, the correlation is 0.7 at lag 1 and $0.7^2=0.49$ at lag 2. How do we recognize that the 0.49 is nothing new?

Take away from both $X_t$ and $X_{t-2}$ what can be predicted linearly from the day between them. The best predictions of these two are $\rho(1)X_{t-1}$, for deviations from the mean. What remains is

$$
U=X_t-\rho(1)X_{t-1},\qquad V=X_{t-2}-\rho(1)X_{t-1}.
$$

Multiply out the covariance of $U$ and $V$ and divide by $\gamma(0)$. The four terms are $\rho(2)-\rho(1)^2-\rho(1)^2+\rho(1)^2$. Both $U$ and $V$ have the variance $\gamma(0)\bigl(1-\rho(1)^2\bigr)$. So their correlation, the *partial autocorrelation* at lag 2, is

$$
\frac{\rho(2)-\rho(1)^2}{1-\rho(1)^2}.
$$

For the autoregressive model it is $(0.49-0.49)/0.51=0$. The day before yesterday contributes nothing once yesterday is known.

For the sunspots from 1700 to 2008, $r_1=0.820$ and $r_2=0.451$. If only neighboring years were tied to each other, $r_2$ would be about $0.820^2=0.673$. It is much smaller, and the partial autocorrelation is

$$
\frac{0.451-0.673}{1-0.673}=-0.68 .
$$

Given last year's number, a high number two years ago is a *bad* sign. It means that the count is already falling. The ordinary $r_2=0.45$ hides this.

![Above the yearly sunspot numbers from 1700 to 2008 with cycles of about eleven years; below the autocorrelations as fading waves and the partial autocorrelations with 0.82 at lag 1, -0.68 at lag 2 and small values between 0.17 and 0.25 at lags 6 to 9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autocorrelation_function_sunspots.svg)

For a longer lag $h$ all the days in between are removed in the same way. This is the same as predicting $X_t$ from its last $h$ values, by the best linear formula, and taking the coefficient of the oldest one. So the *partial autocorrelation function*, or PACF, answers the question: does one more lag help, if I already use all the shorter ones? The [Yule-Walker equations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/yule_walker_equations.md) calculate it quickly for all lags.

```python
import statsmodels.api as sm
from statsmodels.tsa.stattools import pacf

spots = sm.datasets.sunspots.load_pandas().data["SUNACTIVITY"]
print(pacf(spots, nlags=3, method="ywm").round(2))   # 1, 0.82, -0.68, -0.15
```

If the process is autoregressive of order $p$, the partial autocorrelations after lag $p$ are zero, and their estimates again have the variance $1/n$. So the same band can be used, here $1.96/\sqrt{309}=0.11$. The first two values stand out, lag 3 is just outside with $-0.15$, and there is a group of four at lags 6 to 9. Two lags capture most of the behavior, but not all.

## Reading both together

| Process | ACF | PACF |
| --- | --- | --- |
| [Autoregressive](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md), order $p$ | fades, perhaps in waves | zero after lag $p$ |
| [Moving average](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md), order $q$ | zero after lag $q$ | fades |
| [Both combined](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) | fades | fades |

The table holds for the process, and we only see a sample. The figure shows both for three models: the true values as bars, and the estimates from one simulated series of 100 values as dots.

![Six panels with true correlations as bars and estimates as dots: the partial autocorrelation of the AR(1) model and the autocorrelation of the MA(1) model stop after lag 1, all others fade, and the dots scatter around the bars by up to 0.2](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autocorrelation_function_models.svg)

A clear stop, as in the first two rows, is easy to recognize. In the last row neither function stops, and nobody can read the orders from the dots. Even the truth is hard to tell from an autoregressive model with three or four lags. Use the pictures to choose two or three candidates. Then estimate them, compare them with an information criterion, look at the ACF of the residuals, and test the forecasts on later data, as described under [time series modeling](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/time_series_modeling.md).

All this presupposes that the mean is constant. In a series with a trend or a jump the partial autocorrelation at lag 1 is large and the rest is small, which looks exactly like an autoregressive model of order 1. The Nile is an example of that.

How two *different* series can deceive you when both have strong autocorrelation is the subject of [lesson 14](https://github.com/djeada/Statistics-Notes/blob/main/course/14-spurious-correlation-and-autocorrelation/theory.md) of the course.

## Questions

**1.** Add up $r_1$ to $r_7$ for the eight temperatures. The result is a round number. Is this a coincidence?

<details>
<summary>Answer</summary>

$(8-5-13-9-1+0+6)/28=-14/28=-0.5$. It is the same for every series. The deviations add up to zero, so $0=(\sum z_t)^2=\sum z_t^2+2\sum_{s<t}z_sz_t$. Divided by $\sum z_t^2$ this says $0=1+2(r_1+\ldots+r_{n-1})$. So a correlogram of all lags must contain negative values, even if the true autocorrelations are all positive.

</details>

**2.** A series is the straight line $1,2,\ldots,10$, without any randomness. Find $r_1$. What does it say about memory?

<details>
<summary>Answer</summary>

The deviations are $-4.5,-3.5,\ldots,4.5$. The sum of their squares is 82.5 and that of the neighboring products is 57.75, so $r_1=0.7$. This is the same as in the autoregressive model with $\phi=0.7$. There is no memory in the line, and no process to estimate, only a mean that moves. The slope does not matter either, since it cancels in the quotient.

</details>

**3.** You see the correlogram of 400 values with 40 lags. Three values lie outside the band, at lags 7, 19 and 32, all between 0.10 and 0.12. A colleague suggests a model with these three lags. What do you say?

<details>
<summary>Answer</summary>

The band is $\pm1.96/\sqrt{400}=\pm0.098$. White noise would put about 5% of 40 values outside, that is two. Three is not unusual, all of them are barely outside, and the lags have no meaning such as 7 for a week or 12 for a year. A joint test of all lags will probably find nothing. If the data are daily, lag 7 deserves a look at lags 14 and 21, because a weekly pattern would appear there too.

</details>

**4.** For a series one finds $r_1=0.60$ and $r_2=0.10$. Calculate the partial autocorrelation at lag 2. Do the data look like an autoregressive model of order 1?

<details>
<summary>Answer</summary>

$(0.10-0.36)/(1-0.36)=-0.41$. For an autoregressive model of order 1 it should be near zero, because $r_2$ should be near $0.6^2=0.36$. With 100 or more values, $-0.41$ is far outside the band. An autoregressive model of order 2 is possible. So is a moving average, in which the autocorrelation stops after lag 1, but there $\rho(1)$ cannot exceed 0.5.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/dependence_and_identification.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/autocorrelation_function.ipynb).
