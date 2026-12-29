# Invertibility

Two brooks (both invented) react differently to rain. In the *quick* one, a day of rain raises the level by 1 cm on the same day and by 0.5 cm on the next. In the *slow* one the ground holds the water back: 0.5 cm on the same day, 1 cm on the next.

$$
\text{quick: }X_t=10+w_t+0.5w_{t-1},\qquad\text{slow: }X_t=10+0.5w_t+w_{t-1},
$$

where $w_t$ is the rain of day $t$ as a deviation from its average, white noise with the variance 1. You get the record of one gauge, a hundred years of daily levels, but not the rain. Can you find out which brook it was? And can you calculate the rain from the levels?

The answers are no, and it depends. Both have to do with *invertibility*, a property of [moving average models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md) that is often presented as a technical condition. It decides whether the present shock can be calculated from the present and the past.

## Two models, one autocorrelation function

Calculate the autocovariances. The variance is $1^2+0.5^2=1.25$ for the quick brook and $0.5^2+1^2=1.25$ for the slow one. Neighboring days share one day of rain, with the weights 0.5 and 1 in one case and 1 and 0.5 in the other. The covariance is 0.5 both times. Beyond that both are zero.

![Left: the quick brook rises by 1 and then 0.5, the slow one by 0.5 and then 1; right: the autocorrelations of both levels are identical, 0.4 at lag 1 and zero afterwards](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/invertibility_brooks.svg)

To compare them in the usual form, the newest shock must have the weight 1. For the slow brook take $v_t=0.5w_t$ as the shock. Then $X_t=10+v_t+2v_{t-1}$, with $\theta=2$ and the shock variance $0.25$. The quick brook has $\theta=0.5$ and the variance 1.

In general the models with $(\theta,\sigma^2)$ and $(1/\theta,\theta^2\sigma^2)$ belong together. Insert the second pair into the formulas of the MA(1):

$$
\theta^2\sigma^2\Bigl(1+\frac1{\theta^2}\Bigr)=\sigma^2(1+\theta^2),\qquad\theta^2\sigma^2\cdot\frac1\theta=\sigma^2\theta .
$$

These are the variance and the covariance of the first pair. If the rain is normally distributed, the autocovariances determine everything about the levels, so the two records follow exactly the same law. No amount of data can separate them.

(With shocks that are not normal there is more to see than covariances. Real rain is skewed, with rare strong showers. The quick brook then jumps up and falls gently, the slow one shows small steps before large ones. But the usual methods do not use this.)

## Calculating the rain backward

Now suppose we know the brook. For the quick one, solve the equation for the rain of the day:

$$
w_t=(x_t-10)-0.5w_{t-1}.
$$

This gives the rain day by day, once we have a first value. We do not have one. Yesterday's rain before the record started is unknown, so we guess 0 and are wrong, let us say by 1. The error enters the next value with the factor $-0.5$, then again, and becomes

$$
1,\quad-0.5,\quad0.25,\quad-0.125,\quad\ldots
$$

After ten days it is 0.001. The calculation forgets our wrong guess.

For the slow brook the equation is $w_t=2(x_t-10)-2w_{t-1}$. The error is multiplied by $-2$ each day:

$$
1,\quad-2,\quad4,\quad-8,\quad\ldots
$$

After ten days it is 1024. The formula is correct, and still the result is useless.

![Twelve days of rain and its reconstruction from the levels, starting with a wrong guess: for the quick brook the calculated values meet the true ones from day 3 or 4 on, for the slow brook they swing off the scale](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/invertibility_reconstruction.svg)

The reason is physical. In the slow brook most of today's rain arrives tomorrow, so today's level contains little about it. The information lies in the future. Indeed one can calculate backward in time, $w_{t-1}=(x_t-10)-0.5w_t$, and then the errors shrink. For a record of the past this is perfectly possible. For a forecast it is not, since tomorrow's level is not known.

## The autoregressive form

Insert the equation for $w_{t-1}$ into that for $w_t$, then the one for $w_{t-2}$, and so on. For an MA(1) with the mean $\mu$ this gives

$$
w_t=(X_t-\mu)-\theta(X_{t-1}-\mu)+\theta^2(X_{t-2}-\mu)-\theta^3(X_{t-3}-\mu)+\ldots
$$

After $k$ substitutions a rest $(-\theta)^{k}w_{t-k}$ remains. It disappears if $|\theta|<1$. In the language of the [backward shift operator](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/backward_shift_operator.md) we have divided by the polynomial $1+\theta B$ with the geometric series.

A model is called *invertible* if its shock can be written as such a sum, with weights whose sizes have a finite sum. Bring the older terms to the other side, and the moving average has become an [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) with infinitely many lags and fading coefficients. For the quick brook,

$$
X_t-10=0.5(X_{t-1}-10)-0.25(X_{t-2}-10)+0.125(X_{t-3}-10)-\ldots+w_t .
$$

This makes forecasts directly from the observed levels. After the five levels 12, 10, 9.5, 11, 9.5, the deviations are $2,0,-0.5,1,-0.5$, and the forecast for the next day is

$$
10+0.5\cdot(-0.5)-0.25\cdot1+0.125\cdot(-0.5)-0.0625\cdot0+0.03125\cdot2=9.5 .
$$

The note on moving averages got the same 9.5 from the reconstructed rain.

![The size of the weights on a logarithmic scale over 20 days: for theta 2 they grow to thousands, for 1 they stay at 1, for 0.9 they fall slowly to 0.12, for 0.5 they fall below 0.0001](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/invertibility_weights.svg)

The condition is sharp, but its effect is gradual. With $\theta=0.5$ a wrong start counts less than 1% after 7 days, with $\theta=0.9$ after 44. Near 1 a model is invertible on paper, and the estimates still depend on how the program treats the beginning of the series.

## Longer moving averages

For an MA($q$) an error in the reconstruction follows the [difference equation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/difference_equations.md) $e_t=-\theta_1e_{t-1}-\ldots-\theta_qe_{t-q}$. It fades if all roots of $r^q+\theta_1r^{q-1}+\ldots+\theta_q=0$ are smaller than 1 in size. Books usually say that the zeros of $\theta(z)=1+\theta_1z+\ldots+\theta_qz^q$ lie outside the unit circle. This is the same, since the zeros are $z=1/r$.

Take $\theta_1=0.5$ and $\theta_2=0.3$. The roots of $r^2+0.5r+0.3=0$ are complex, their product is 0.3, so each has the size $\sqrt{0.3}=0.548$. The model is invertible. In terms of $z$ the size is $1/0.548=1.826$, outside the circle. The weights follow from comparing coefficients in $\theta(B)\pi(B)=1$:

$$
\pi_0=1,\qquad\pi_k=-\theta_1\pi_{k-1}-\theta_2\pi_{k-2}.
$$

They are $1,-0.5,-0.05,0.175,-0.0725$ and so on.

```python
from statsmodels.tsa.arima_process import ArmaProcess

model = ArmaProcess(ar=[1], ma=[1, 0.5, 0.3])
print(model.isinvertible)   # True
print(model.arma2ar(5))     # 1, -0.5, -0.05, 0.175, -0.0725
```

The size of single coefficients says little. $\theta=(1.2,0.5)$ is invertible although 1.2 is larger than 1, and $\theta=(0.2,-0.9)$ is not, although both are smaller.

The ambiguity of the two brooks grows with $q$. Any real root $r$ may be replaced by $1/r$, if the variance is multiplied by $r^2$, without a change in the autocovariances. For $\theta=(0.9,0.2)$ the roots are $-0.4$ and $-0.5$, and there are four models:

| $\theta_1$ | $\theta_2$ | Variance of the shocks | Roots | Invertible |
| ---: | ---: | ---: | --- | --- |
| 0.9 | 0.2 | 1 | −0.4 and −0.5 | yes |
| 2.4 | 0.8 | 0.25 | −0.4 and −2 | no |
| 3 | 1.25 | 0.16 | −2.5 and −0.5 | no |
| 4.5 | 5 | 0.04 | −2.5 and −2 | no |

Unless a root lies on the circle itself, exactly one of the versions is invertible. A complex pair can only be replaced as a whole.

In a mixed model $\phi(B)X_t=\theta(B)w_t$ the two polynomials have separate tasks. The roots of $\phi$ decide whether the series can be written by past shocks, which is [stationarity](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) in the usual sense. The roots of $\theta$ decide whether the shocks can be written by past values, which is invertibility. A pure moving average is always stationary, and a pure autoregressive model always invertible.

## Why the invertible one is chosen

If several models describe the data equally well, one needs a rule. The invertible model has two advantages.

Its shocks can be computed from the record, as we have seen. And they have a meaning: they are the errors of the best linear forecast from the past. In the quick brook the variance of $w_t$ is 1, and this is the variance of the error for tomorrow. For the slow brook written with $\theta=2$, the shocks have the variance 0.25. This does not mean that its level can be forecast more precisely. The two records have the same autocovariances, so the best linear forecast is the same, and its error has the variance 1. Whoever reads 0.25 as a forecast error deceives himself.

Programs therefore restrict the search to invertible models. Here are 5,000 simulated days of the *slow* brook:

```python
import numpy as np
from statsmodels.tsa.arima.model import ARIMA

w = np.random.default_rng(7).normal(size=5001)
fit = ARIMA(0.5 * w[1:] + w[:-1], order=(0, 0, 1)).fit()
print(fit.params.round(2))   # mean -0.03, theta 0.51, variance 0.99
print(np.corrcoef(fit.resid[1:], w[2:])[0, 1])    # 0.51, rain of the same day
print(np.corrcoef(fit.resid[1:], w[1:-1])[0, 1])  # 0.75, rain of the day before
```

The program reports the quick brook. For forecasts of the level this is exactly right. But the calculated shocks are not the rain. They have the correlation 0.51 with the rain of the same day and 0.75 with that of the day before. The shocks of a fitted model are forecast errors. Whether they are also the causes in nature, the series alone cannot say. One rain gauge would settle it.

## On the boundary

For $\theta=-1$ the weights are all 1. Neither do they fade nor do they explode. This case has a typical cause. Take a series that is already white noise around a constant, $X_t=\mu+w_t$, and form the differences. They are $w_t-w_{t-1}$, an MA(1) with $\theta=-1$. To recover $w_t$ from the changes one would have to add up all of them from the beginning, and a wrong start stays for ever.

An estimate of $\theta$ close to $-1$ in a differenced series is thus a sign that the difference was not needed. The remedy is to take one difference less, not to repair the estimate. More on this is in the note on [ARIMA models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md).

## Questions

**1.** Write $X_t=w_t-3w_{t-1}$ with $\sigma_w^2=1$ in its invertible form. What is the error variance of the best linear forecast for the next value?

<details>
<summary>Answer</summary>

Replace $\theta=-3$ by $-1/3$ and the variance by $(-3)^2\cdot1=9$. Check: $9(1+1/9)=10=1+9$, and $9\cdot(-1/3)=-3$. So $X_t=v_t-\frac13v_{t-1}$ with $\mathrm{Var}(v_t)=9$, and the forecast error has the variance 9. Without any model the variance of $X_t$ is 10, so the past helps very little.

</details>

**2.** Check the two examples from the text: is $\theta=(1.2,0.5)$ invertible, and why is $\theta=(0.2,-0.9)$ not?

<details>
<summary>Answer</summary>

$r^2+1.2r+0.5=0$ has complex roots, because $1.44-2<0$. Their product is 0.5, so the size is $\sqrt{0.5}=0.71<1$. Invertible. $r^2+0.2r-0.9=0$ has the roots $(-0.2\pm\sqrt{3.64})/2$, that is 0.85 and $-1.05$. The second lies outside the unit circle, so it is not invertible.

</details>

**3.** A model has $\theta=0.95$, and you use 60 days of data. You start the reconstruction with $w_0=0$. Is that harmless?

<details>
<summary>Answer</summary>

Not quite. After 60 days $0.95^{60}=0.046$ of the initial error is left, and in the first weeks much more, for example 0.70 after a week. It takes 90 days until 1% remains. The sum of squares that is minimized for the estimate contains all these days. In such cases use exact maximum likelihood, which treats the first shock as unknown, and not the conditional sum of squares.

</details>

**4.** Somebody argues: "The slow brook is not invertible, so the model is wrong and such a brook cannot exist." What do you answer?

<details>
<summary>Answer</summary>

The brook exists, and its equation describes it correctly. "Not invertible" says only that today's rain cannot be calculated from the levels up to today, because it has mostly not arrived. That is a property of the brook, not a mistake. The invertible model is a second description with the same autocovariances. It is the convenient one for forecasting, and the wrong one if you want to know how the water flows.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/dependence_and_identification.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/invertibility.ipynb).
