# Backward Shift Operator

In December 2001 the air over Hawaii contained 371.02 parts of carbon dioxide per million (ppm). A month before it was 369.375, a year before 369.440, and thirteen months before 368.125. Is the content rising fast?

Compared with November, it has gone up by 1.645. But it goes up every winter, when plants do not grow. A year earlier the step from November to December was $369.440-368.125=1.315$. So this December brought 0.330 more than the last one:

$$
(371.020-369.375)-(369.440-368.125)=0.330 .
$$

Such differences of differences are the daily bread of time series analysis, and written with indices they soon become unreadable. There is a notation that turns them into school algebra, the multiplication of polynomials. It needs only one new symbol.

## The symbol B

The *backward shift operator* $B$ takes a series and returns the series of previous values:

$$
Bx_t=x_{t-1}.
$$

Applied twice, it goes back two steps, $B^2x_t=B(x_{t-1})=x_{t-2}$, and in general $B^kx_t=x_{t-k}$. The number 1 stands for "leave as it is". So $(1-B)x_t$ is an instruction: take the series and subtract the shifted one,

$$
(1-B)x_t=x_t-x_{t-1}.
$$

This is the *first difference*. $B$ is not a number and not a random variable. It is something you do to a whole series.

Here it is at work on five made-up values.

| $t$ | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: |
| $x_t$ | 8 | 10 | 13 | 12 | 15 |
| $Bx_t$ | | 8 | 10 | 13 | 12 |
| $(1-B)x_t$ | | 2 | 3 | −1 | 3 |
| $(1-B)^2x_t$ | | | 1 | −4 | 4 |
| $(1-B^2)x_t$ | | | 5 | 2 | 2 |

Every shift costs a value at the beginning, because the past of the first observation is unknown.

A constant looks the same yesterday as today, so $B\mu=\mu$. Therefore $(1-B)$ removes any constant. We will use this below for the mean of a model.

## Why one may multiply

Take the first difference of the first differences, the fourth row of the table. Written out,

$$
(x_t-x_{t-1})-(x_{t-1}-x_{t-2})=x_t-2x_{t-1}+x_{t-2}.
$$

The same coefficients come out if one treats $B$ like a variable and multiplies out: $(1-B)^2=1-2B+B^2$. This is no accident. Two facts are behind it. Shifting a sum shifts each term, so brackets may be resolved. And a shift by $j$ followed by a shift by $k$ is a shift by $j+k$, which is the rule $B^jB^k=B^{j+k}$ for powers. Multiplying polynomials uses nothing else.

It follows at once that the order does not matter, since $ab=ba$ for polynomials. And products can be factored, for instance

$$
1-B^2=(1-B)(1+B).
$$

Note that $1-B^2$ is not $(1-B)^2$. The first compares with the value two steps ago, the second measures the change of the change. At $t=5$ the first is $15-13=2$ and the second $15-2\cdot12+13=4$. In pandas the two look confusingly similar:

```python
import numpy as np
import pandas as pd

x = pd.Series([8, 10, 13, 12, 15])
print(x.diff().diff().iloc[-1])   # (1-B)^2: 4.0
print(x.diff(2).iloc[-1])         # 1-B^2:   2.0

season = np.zeros(13)
season[0], season[12] = 1, -1     # 1 - B^12
print(np.convolve([1, -1], season))   # 1, -1, 0, ..., 0, -1, 1
```

The last line multiplies two polynomials, because `np.convolve` combines the coefficients in exactly this way.

## Differences for trend and season

The *seasonal difference* $1-B^s$ compares with the same season one period ago, $s=12$ for months and $s=7$ for days with a weekly pattern. Combined with the first difference it gives

$$
(1-B)(1-B^{12})=1-B-B^{12}+B^{13}.
$$

These are the four numbers from the beginning: this month, minus last month, minus the same month last year, plus the month before that.

![The weights of four operators against the months back: 1-B uses months 0 and 1, its square has the weights 1, -2, 1, the seasonal difference uses months 0 and 12, and the product has four weights at 0, 1, 12 and 13](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/backward_shift_operator_weights.svg)

What does each operator do to the whole series from 1958 to 2001?

![Monthly carbon dioxide in four versions: the level rises with yearly waves, the first difference keeps the waves, the seasonal difference wanders between -0.4 and 3.8 ppm around the yearly rise, and with both differences the values scatter around zero](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/backward_shift_operator_co2.svg)

The first difference removes the rising level but keeps the season. The seasonal difference removes the season, and what remains is the rise within twelve months. It averages 0.86 ppm in the 1960s and 1.53 ppm from 1992 to 2001, so the growth is itself growing. With both differences no level and no season is left. The standard deviation falls from 17.1 to 1.19 with the first difference, to 0.67 with the seasonal one, and to 0.41 with both.

The seasonal difference also removes a straight trend, and the factors show why:

$$
1-B^{12}=(1-B)(1+B+B^2+\ldots+B^{11}).
$$

It contains a first difference already. The second factor adds up twelve consecutive months. On a line $a+bt$ the operator $1-B$ leaves the constant $b$, and the sum over a year makes it $12b$. Each further factor $1-B$ lowers the degree of a polynomial trend by one. So $(1-B)(1-B^{12})$ would even remove a parabola.

That is a reason to be careful, because differences also have a cost. Let $w_t$ be [white noise](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stochastic_processes_and_white_noise.md) with variance $\sigma_w^2$. The first difference $w_t-w_{t-1}$ has the variance $2\sigma_w^2$, the second $w_t-2w_{t-1}+w_{t-2}$ has $(1+4+1)\sigma_w^2=6\sigma_w^2$. Once the trend is gone, each further difference only makes the noise larger and creates an artificial dependence between neighbors. For the carbon dioxide, a second seasonal difference raises the standard deviation from 0.67 to 0.93. An increase like this is a sign that one has gone too far. How to choose the differences is discussed under [ARIMA models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) and in [lesson 9](https://github.com/djeada/Statistics-Notes/blob/main/course/09-differencing-and-growth-rates/theory.md) of the course.

## Models as polynomials

An [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) such as

$$
X_t=0.5X_{t-1}+0.24X_{t-2}+w_t
$$

can be sorted, with all $X$ on the left. Then it is $(1-0.5B-0.24B^2)X_t=w_t$. A [moving average model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md) such as $X_t=w_t+0.2w_{t-1}+0.04w_{t-2}$ is $X_t=(1+0.2B+0.04B^2)w_t$. With both parts the general form is

$$
\phi(B)X_t=\theta(B)w_t,
$$

where the two polynomials are

$$
\phi(B)=1-\phi_1B-\ldots-\phi_pB^p,\qquad\theta(B)=1+\theta_1B+\ldots+\theta_qB^q .
$$

The minus signs in $\phi(B)$ come only from moving the terms to the other side. Some books write minus signs in $\theta(B)$ too, so compare the full equation before you compare coefficients. Programs often want the polynomials and not the coefficients of the model:

```python
from statsmodels.tsa.arima_process import ArmaProcess

model = ArmaProcess(ar=[1, -0.5, -0.24], ma=[1])   # X_t = 0.5 X_(t-1) + 0.24 X_(t-2) + w_t
print(model.isstationary, model.arma2ma(5))        # True, [1, 0.5, 0.49, 0.365, 0.3001]
```

If the series has a mean $\mu$, the model holds for the deviations, $\phi(B)(X_t-\mu)=w_t$. Since $B\mu=\mu$, the constant becomes $\phi(B)\mu=(1-\phi_1-\ldots-\phi_p)\mu$. This is the intercept of the model, and it differs from the mean. In the example, a mean of 100 belongs to an intercept of $0.26\cdot100=26$.

Differences fit into the same form. If the first differences of a series follow such a model, the levels satisfy $\phi(B)(1-B)X_t=\theta(B)w_t$. This is all that the letter I in ARIMA means.

## Dividing by a polynomial

If $(1-\phi B)X_t=w_t$, may we write $X_t=\frac1{1-\phi B}w_t$? The fraction has to be an operator again. The geometric series suggests

$$
\frac1{1-\phi B}=1+\phi B+\phi^2B^2+\phi^3B^3+\ldots
$$

To check it, multiply the right side by $1-\phi B$. Up to the power $k$, all terms cancel in pairs except the first and the last, $1-\phi^{k+1}B^{k+1}$. Applied to a stationary series, the last term disappears for large $k$ if $|\phi|<1$. So the model says that the present is a sum of all past noise with fading weights:

$$
X_t=w_t+\phi w_{t-1}+\phi^2w_{t-2}+\ldots
$$

Longer polynomials are divided by factoring them first. Here $1-0.5B-0.24B^2=(1-0.8B)(1+0.3B)$. Both 0.8 and $-0.3$ are smaller than 1 in size, so both factors can be inverted, one after the other. In books the same condition reads "the zeros of $\phi(z)$ lie outside the unit circle". The zero of $1-0.8z$ is $1/0.8=1.25$, the reciprocal of 0.8. The other zero is $-1/0.3=-3.33$. How the factors shape the behavior of the series is the subject of the next note, on [difference equations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/difference_equations.md). The same division applied to $\theta(B)$ leads to [invertibility](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/invertibility.md).

At $\phi=1$ the division breaks down. The [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md) is $(1-B)X_t=w_t$, and its polynomial has the zero 1, called a *unit root*. The weights in the series would all be 1 and never fade. One can still go back from the differences to the levels, but only by adding up from a known starting value: $x_t=x_1+\sum_{s=2}^t(1-B)x_s$. For the five values above, $8+2+3-1+3=15$. The differences alone no longer know the 8.

## Questions

**1.** A bakery has daily sales with a weekly pattern. Write out $(1-B)(1-B^7)x_t$. How many days are lost at the start, and what is the result if the sales are exactly the same every week?

<details>
<summary>Answer</summary>

$(1-B)(1-B^7)=1-B-B^7+B^8$, so the value is $x_t-x_{t-1}-x_{t-7}+x_{t-8}$. It needs eight earlier days, and the first eight are lost. If the sales repeat every week, $(1-B^7)x_t=0$, and the first difference of zeros is zero. This also holds if the sales of every weekday rise by the same amount each week, since then $(1-B^7)x_t$ is constant.

</details>

**2.** A report shows the average of the last four quarters, $m_t=(x_t+x_{t-1}+x_{t-2}+x_{t-3})/4$. This quarter it went up. Does this mean that the quarter was better than the previous one?

<details>
<summary>Answer</summary>

No. $m_t=\frac14(1+B+B^2+B^3)x_t$, so $(1-B)m_t=\frac14(1-B)(1+B+B^2+B^3)x_t=\frac14(1-B^4)x_t$. The average rises if this quarter was better than the *same quarter a year ago*. What the previous quarter did plays no part, because it is contained in both averages.

</details>

**3.** Somebody fits the model $X_t=0.5X_{t-1}+w_t-0.5w_{t-1}$ and is pleased with two significant coefficients. Simplify it.

<details>
<summary>Answer</summary>

$(1-0.5B)X_t=(1-0.5B)w_t$. The factor appears on both sides, and dividing by it leaves $X_t=w_t$, white noise. With 0.9 or any other number in place of 0.5 the result is the same, so the data cannot determine the coefficient at all. Before interpreting a mixed model, factor both polynomials and look for factors that nearly cancel.

</details>

**4.** Apply $(1-B)^2$ to $x_t=t^2$. What does the answer mean for a series with a curved trend?

<details>
<summary>Answer</summary>

$t^2-2(t-1)^2+(t-2)^2=t^2-2t^2+4t-2+t^2-4t+4=2$, a constant. Two differences remove a parabola. But they multiply the variance of white noise by 6. If the trend is a smooth function of time and you mainly want to see what is left, fitting and subtracting the curve disturbs the noise much less.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/arima_and_seasonality.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/backward_shift_operator.ipynb).
