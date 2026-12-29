# Autocovariance Function

You have read the noon temperature on 30 days in a row and want to know the average for this time of the year. The values scatter around it with a standard deviation of 2 °C. The usual formula promises a [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) of $2/\sqrt{30}=0.37$ °C.

But a warm day is usually followed by another warm day. If the whole month happens to lie in a warm spell, all 30 readings are too high together, and the mean cannot repair that. For the weather in this note (it is invented) the true standard error is 0.83 °C, more than twice as much. To calculate it, one has to know how strongly the days are tied to each other. The *autocovariance function* contains just this information.

## A covariance for every pair of days

Let $X_t$ be the temperature on day $t$, with mean $\mu_t$. For two days $s$ and $t$ we can ask for the ordinary [covariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md),

$$
\gamma(s,t)=\mathrm{Cov}(X_s,X_t)=E\bigl[(X_s-\mu_s)(X_t-\mu_t)\bigr].
$$

It is positive if the two days tend to lie on the same side of their means. "Auto" says that both variables come from the same series. For $s=t$ it is the variance.

We observe each day only once, so a separate covariance for each pair could never be estimated. This changes if the process is [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md): the mean is the same at all times, and the covariance depends only on the distance $h$ between the days, called the *lag*. Then a single function remains,

$$
\gamma(h)=\mathrm{Cov}(X_t,X_{t+h}).
$$

Its value at lag 0 is the variance, and $\gamma(-h)=\gamma(h)$, since it does not matter which of the two days is named first. For our temperatures let

$$
\gamma(h)=4\cdot0.7^{|h|},
$$

that is, 4 at lag 0, then 2.8, 1.96, 1.37 and so on, in squared degrees. An [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) produces such a function. Each day keeps on average 70% of yesterday's deviation from the mean.

The covariances of $n$ days fill a matrix. For four days it is

```math
\Gamma_4=\begin{bmatrix}
\gamma(0)&\gamma(1)&\gamma(2)&\gamma(3)\\
\gamma(1)&\gamma(0)&\gamma(1)&\gamma(2)\\
\gamma(2)&\gamma(1)&\gamma(0)&\gamma(1)\\
\gamma(3)&\gamma(2)&\gamma(1)&\gamma(0)
\end{bmatrix}
=\begin{bmatrix}
4&2.8&1.96&1.37\\
2.8&4&2.8&1.96\\
1.96&2.8&4&2.8\\
1.37&1.96&2.8&4
\end{bmatrix}.
```

Stationarity can be seen in it: along each diagonal all entries are equal. The right picture shows a [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md) for comparison, whose steps have the variance 1. There $\gamma(s,t)$ is the smaller of $s$ and $t$. The covariance of neighbors grows from 1 to 6, so no function of the lag alone can describe it.

![Two covariance matrices for seven days as colored grids: for the temperatures every diagonal is constant, from 4.0 down to 0.5, for the random walk the numbers grow from 1 to 7 along the main diagonal](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autocovariance_function_matrix.svg)

The numbers carry the unit of the data squared. In tenths of a degree every covariance would be 100 times as large. To compare the dependence in different series, one divides by $\gamma(0)$ and gets the [autocorrelation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) $\rho(h)$, which is the subject of the next note. Here we need the scale, because we want a standard error in degrees.

## Which functions are possible

Can we write down any numbers we like? Suppose someone claims that neighboring days have the correlation 0.8, and days further apart have none:

$$
\gamma(0)=1,\qquad\gamma(1)=0.8,\qquad\gamma(2)=\gamma(3)=\ldots=0.
$$

Each value lies between $-1$ and 1, so nothing looks wrong. Now calculate the variance of $X_1-X_2+X_3$. By the rules for covariances every pair of days contributes the product of its weights times its covariance:

$$
\mathrm{Var}(X_1-X_2+X_3)=3\gamma(0)-4\gamma(1)+2\gamma(2)=3-3.2=-0.2 .
$$

A negative variance cannot exist, so no process has this autocovariance. The claim contradicts itself. If the middle day resembles both its neighbors that much, the neighbors must resemble each other as well.

The general condition says that no weighted sum may have a negative variance. For any weights $a=(a_1,\ldots,a_n)$

```math
\mathrm{Var}(a_1X_1+\ldots+a_nX_n)=\sum_{i=1}^n\sum_{j=1}^na_ia_j\gamma(i-j)=a^T\Gamma_na\geq0 .
```

A matrix with this property is called *positive semidefinite*. It is equivalent to say that no eigenvalue is negative. The condition is not only necessary but also sufficient: for every symmetric function that passes the test for all $n$, there is a stationary process with this autocovariance. One can take normally distributed variables with the covariance matrices $\Gamma_n$.

This matters in practice, because every formula for prediction or simulation works with $\Gamma_n$. With an impossible matrix it may report negative error variances.

## Estimating it from eight days

Here are eight of the readings, in °C:

$$
3,\ 5,\ 4,\ 6,\ 8,\ 7,\ 5,\ 2 .
$$

Their mean is 5, and the deviations $z_t=x_t-\bar x$ are $-2,0,-1,1,3,2,0,-3$. For the lag 1 we multiply each deviation by the next one and add:

$$
(-2)\cdot0+0\cdot(-1)+(-1)\cdot1+1\cdot3+3\cdot2+2\cdot0+0\cdot(-3)=8 .
$$

These are seven products, one fewer than there are days. For the lag 2 there are six, and so on. The *sample autocovariance* divides the sum by $n=8$ at every lag:

$$
\hat\gamma(h)=\frac1n\sum_{t=1}^{n-h}(x_t-\bar x)(x_{t+h}-\bar x).
$$

| Lag $h$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Pairs | 8 | 7 | 6 | 5 | 4 | 3 | 2 | 1 |
| Sum of products | 28 | 8 | −5 | −13 | −9 | −1 | 0 | 6 |
| Divided by $n$ | 3.5 | 1.0 | −0.625 | −1.625 | −1.125 | −0.125 | 0 | 0.75 |
| Divided by $n-h$ | 3.5 | 1.143 | −0.833 | −2.6 | −2.25 | −0.333 | 0 | 6.0 |

```python
import numpy as np
from statsmodels.tsa.stattools import acovf

x = np.array([3, 5, 4, 6, 8, 7, 5, 2])
print(acovf(x))                       # divided by n: 3.5, 1.0, -0.625, ...
print(acovf(x, adjusted=True))        # divided by n - h: 3.5, 1.143, -0.833, ...
```

The estimate assumes that the series is stationary. The formula itself does not check this. It returns numbers for a random walk too, but they estimate nothing.

## Why divide by n and not by the number of pairs?

An average of seven products should be divided by 7, one would think. Look at the last column to see what then happens. At lag 7 there is a single pair, the first day and the last, with the product $(-2)\cdot(-3)=6$. Divided by one pair, the covariance is 6.0. The variance is only 3.5. This would be a correlation of $6/3.5=1.71$.

Division by $n$ makes such nonsense impossible. To see why, write the deviations into a matrix, each row shifted by one place and filled with zeros. For three values,

```math
Z=\begin{bmatrix}
z_1&z_2&z_3&0&0\\
0&z_1&z_2&z_3&0\\
0&0&z_1&z_2&z_3
\end{bmatrix}.
```

Multiply row 1 by row 1 and you get $z_1^2+z_2^2+z_3^2$. Multiply row 1 by row 2 and you get $z_2z_1+z_3z_2$, the sum of products at lag 1. Rows 1 and 3 give the sum at lag 2. So $\frac1nZZ^T$ is exactly the matrix of the estimates $\hat\gamma(i-j)$. For any weights $a$

$$
a^T\Bigl(\frac1nZZ^T\Bigr)a=\frac1n\bigl(Z^Ta\bigr)^T\bigl(Z^Ta\bigr)\geq0,
$$

because the right side is a sum of squares. The estimated matrix is positive semidefinite for any data. The trick needs the same divisor in all entries. With $n-h$ it fails: for our eight days the smallest eigenvalue is $1.08$ after division by $n$, and $-2.90$ after division by the number of pairs.

The price is a bias. At long lags the estimate is pulled toward zero. However, dividing by $n-h$ does not remove the bias either, because the deviations are taken from $\bar x$ and not from the unknown mean. The figure shows this for 50 days of our weather. For normally distributed values the average and the mean squared error of both estimates can be calculated exactly.

![Left: the average estimates for 50 days run below the true autocovariance for both divisors and turn negative after lag 6; right: the typical error grows to 1.8 at lag 40 when divided by the number of pairs and falls to 0.4 when divided by n](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autocovariance_function_divisor.svg)

At lag 1 the truth is 2.80. Both estimates average about 2.3. At lag 30, where the truth is practically zero, the typical error is 0.55 with the divisor $n$ and 1.37 with $n-h$. So the simpler divisor also has the smaller error here. Software divides by $n$ unless you ask for something else.

Both curves carry another warning. The estimates are negative on average from lag 7 on, though the true function is always positive. A long negative stretch in the estimates may be nothing but the effect of subtracting $\bar x$.

## The variance of a mean

Now to the standard error. The mean is a weighted sum with all weights equal to $1/n$, so its variance is the sum of all entries of $\Gamma_n$, divided by $n^2$. Count along the diagonals. The main diagonal has $n$ entries $\gamma(0)$, and the lag $h$ occurs $n-h$ times above it and $n-h$ times below:

$$
\mathrm{Var}(\bar X)=\frac1{n^2}\Bigl(n\gamma(0)+2\sum_{h=1}^{n-1}(n-h)\gamma(h)\Bigr)
=\frac1n\Bigl(\gamma(0)+2\sum_{h=1}^{n-1}\bigl(1-\tfrac hn\bigr)\gamma(h)\Bigr).
$$

If all $\gamma(h)$ except the first are zero, the familiar $\gamma(0)/n$ remains. For our 30 days the big bracket is 20.6 instead of 4, so the variance is $20.6/30=0.686$ and the standard error 0.83 °C.

![Left: histogram of the means of 20,000 simulated months, much wider than the curve for the formula sigma over root n and matched by the curve with standard error 0.83; right: standard error against the number of days for phi 0.7, 0 and -0.5, three parallel lines in the long run](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/autocovariance_function_mean.svg)

The consequence is serious. In 20,000 simulated months, the usual 95% t interval for the mean contained the true mean in only 58% of the cases.

For long series the factor $1-h/n$ is close to 1 wherever $\gamma(h)$ is not negligible. Then the geometric series gives

$$
\mathrm{Var}(\bar X)\approx\frac{\gamma(0)}n\Bigl(1+2\sum_{h=1}^\infty\phi^h\Bigr)=\frac{\gamma(0)}n\cdot\frac{1+\phi}{1-\phi}
\qquad\text{for }\gamma(h)=\gamma(0)\phi^h .
$$

With $\phi=0.7$ the last factor is $1.7/0.3=5.67$. A long record of dependent days is worth as much as a record of independent days that is 5.67 times shorter. For 30 days the exact calculation gives $4/0.686=5.8$ independent days.

Dependence does not always hurt. For $\phi=-0.5$, where a high value tends to be followed by a low one, the factor is $0.5/1.5=1/3$. Neighboring errors cancel, and the mean is more precise than one of independent values. The sum over the lags decides, not the size of a single covariance.

## The same with real data

For data the $\gamma(h)$ have to be replaced by estimates. It would be natural to insert all of them, but the result is always the same: zero. The deviations add up to zero, and so does their square $(\sum z_t)^2$, which is the sum of the products of all pairs at all lags. One has to stop at some lag $m$. Weights that fall to zero linearly ensure that the result is never negative:

$$
\widehat{\mathrm{Var}}(\bar X)=\frac1n\Bigl(\hat\gamma(0)+2\sum_{h=1}^m\bigl(1-\tfrac h{m+1}\bigr)\hat\gamma(h)\Bigr).
$$

This is known as the *Newey-West* estimate. As an example take the yearly flow of the Nile at Aswan from 1871 to 1970, a data set that comes with statsmodels. The mean is 919 (in units of 100 million cubic meters), and $s/\sqrt n$ gives a standard error of 16.9.

```python
import statsmodels.api as sm

flow = sm.datasets.nile.load_pandas().data["volume"]
fit = sm.OLS(flow, [1] * 100).fit(cov_type="HAC", cov_kwds={"maxlags": 4})
print(fit.bse)   # 27.24
```

With $m=4$ we get 27.2, with $m=10$ even 34.4, and at $m=20$ the value is 42.0. That it keeps growing is a bad sign. The formula needs autocovariances that die out within the first $m$ lags. For the Nile they stay positive for a long time, and the [next note](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) shows the reason: the level of the river dropped around 1898. Then there is no single mean whose error one could state. A random walk is the extreme case, in which the variance of $\bar X$ grows with every further observation.

Two different series can be treated in the same way. The *cross-covariance* $\gamma_{XY}(h)=\mathrm{Cov}(X_{t+h},Y_t)$ measures how $X$ follows $Y$ after $h$ steps. It is in general not symmetric in $h$, and some books define it with $X$ and $Y$ exchanged. State which series comes later. More about it is in [lesson 11](https://github.com/djeada/Statistics-Notes/blob/main/course/11-correlation-and-lagged-relationships/theory.md) of the course and in the note on [several series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/multivariate_time_series.md).

## Questions

**1.** Dependence makes the mean of the 30 temperatures less precise. What does it do to the change from one day to the next, $X_{t+1}-X_t$?

<details>
<summary>Answer</summary>

$\mathrm{Var}(X_{t+1}-X_t)=2\gamma(0)-2\gamma(1)=8-5.6=2.4$, a standard deviation of 1.55 °C. For independent days it would be $\sqrt8=2.83$ °C. The common part of both days cancels in a difference and accumulates in a sum. So the same dependence hurts when you estimate a level and helps when you estimate a change.

</details>

**2.** You may take 30 readings, but not necessarily on consecutive days. What is the standard error of the mean if you read the thermometer every fifth day?

<details>
<summary>Answer</summary>

The autocovariance of the new series is $\gamma(5h)=4\cdot(0.7^5)^h=4\cdot0.168^h$. The same formula with $\phi=0.168$ and $n=30$ gives 0.43 °C, close to the 0.37 °C of independent values and half as large as with consecutive days. The measurements cost the same but take five months, and then the season will no longer be constant.

</details>

**3.** Is $\gamma(0)=1$, $\gamma(1)=0.6$, $\gamma(h)=0$ for $h\geq2$ a possible autocovariance function?

<details>
<summary>Answer</summary>

Three days do not reveal a problem: $\mathrm{Var}(X_1-X_2+X_3)=3-4\cdot0.6=0.6$. But take $n$ days with alternating signs. There are $n$ variances and $n-1$ neighboring pairs, so the variance is $n-1.2(n-1)=1.2-0.2n$. For $n=7$ it is $-0.2$. The function is impossible. With this argument any value of $\gamma(1)$ above $0.5$ can be refuted, if $n$ is large enough. The note on [moving average models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md) finds the same limit from the other side.

</details>

**4.** The temperatures are converted to Fahrenheit, $F=1.8\thinspace C+32$. What happens to $\gamma(1)$, to the standard error of the mean, and to the 5.8 independent days?

<details>
<summary>Answer</summary>

The constant 32 disappears in the deviations. Covariances are multiplied by $1.8^2=3.24$, so $\gamma(1)=9.07$. The standard error is multiplied by 1.8 and becomes 1.49 °F. The number of independent days is a ratio of two variances and stays 5.8.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/dependence_and_identification.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/autocovariance_function.ipynb).
