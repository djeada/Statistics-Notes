# Stationarity

Here are four simulated series. Exactly one of them follows the same rules at the beginning and at the end. Which one?

![Four series of 200 values. A swings slowly between about minus 6 and 10. B wanders similarly. C fluctuates around zero, more and more strongly. D fluctuates around a level that rises slowly](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/stationarity_quiz.svg)

It is not C, whose fluctuations become larger, and not D, whose level rises. B is a random walk, and we know from [its own note](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md) that the spread of its possible values grows all the time. The answer is A, the series with the highest peaks and the longest swings. It looks restless, but the law behind it never changes.

A process with this property is called *stationary*. The question matters because every calculation with a series carries something from one part of it to another. We take the mean of the last 30 years and expect it to hold for the next year. We estimate the relation between neighbours from 200 pairs, as if all pairs told the same story. All of this is justified only if the rules stay the same. A series does not have to be calm. It has to be the same game all the time.

## The definition

Imagine a window through which we see a few points in time, say the days 3, 4 and 7. Move it 100 days ahead, to 103, 104 and 107. If the joint probability distribution of the values in the window is the same as before, for every window and every shift, the process is *strictly stationary*.

This is a strong demand, and it can hardly be checked. For most purposes something weaker is enough. A process is *weakly stationary* if

$$
E[x_t]=\mu,\qquad\mathrm{Var}(x_t)=\gamma(0),\qquad\mathrm{Cov}(x_t,x_{t-h})=\gamma(h)
$$

do not depend on the time $t$. There is one mean, one finite variance, and the covariance of two values depends only on their distance $h$. If a note speaks of stationarity without an adjective, the weak version is meant.

Stationarity is a property of the process, not of the curve. Averages here are taken over all possible histories, as in the columns of the table in the note on [stochastic processes](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stochastic_processes_and_white_noise.md). One curve can only give hints.

Neither version contains the other completely. Take independent values which are drawn from a standard normal distribution on even days and by tossing a coin for $+1$ or $-1$ on odd days. Mean 0, variance 1 and no correlation: weakly stationary. But on odd days a value of 0.5 is impossible, so the process is not strictly stationary. In the other direction, independent draws from the [Cauchy distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) follow the same law on all days and are strictly stationary. They have no mean and no variance, so the weak definition cannot even be applied. If the variance is finite, strict implies weak. If all joint distributions are normal, the two are the same, because a normal distribution is fixed by its means and covariances.

A regular season violates the definition. If December is always the best month, the mean depends on the month. A process whose noise has quiet and stormy phases may, however, well be stationary, if one cannot say in advance when the storms will come.

## When does a process with memory settle down?

The simplest process with memory is the [autoregressive process](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) of order one. Take

$$
x_t=1+0.8\thinspace x_{t-1}+w_t,
$$

with independent noise $w_t$ of variance 1, and let it start with $x_0=0$. Is it stationary?

At the start it is not. We follow the mean. Since the noise has the mean zero, the mean $m_t$ obeys $m_t=1+0.8\thinspace m_{t-1}$:

$$
0,\quad1,\quad1.8,\quad2.44,\quad2.952,\ldots
$$

For the variance $v_t$ note that $w_t$ is new and independent of $x_{t-1}$. Variances add, and a factor in front is squared, so $v_t=0.8^2v_{t-1}+1$:

$$
0,\quad1,\quad1.64,\quad2.05,\quad2.31,\ldots
$$

Both sequences change, but more and more slowly. If they come to rest at values $\mu$ and $v$, these values must reproduce themselves. In general, with $x_t=c+\phi x_{t-1}+w_t$,

$$
\mu=c+\phi\mu\ \Rightarrow\ \mu=\frac{c}{1-\phi}=\frac{1}{0.2}=5,\qquad
v=\phi^2v+\sigma_w^2\ \Rightarrow\ v=\frac{\sigma_w^2}{1-\phi^2}=\frac{1}{0.36}\approx2.78 .
$$

Do they come to rest there? Subtract the equation for the limit from the equation for $t$:

$$
m_t-\mu=\phi\thinspace(m_{t-1}-\mu),\qquad v_t-v=\phi^2(v_{t-1}-v) .
$$

With each step the distance from the limit is multiplied by $\phi$ or $\phi^2$. It shrinks to zero exactly if

$$
|\phi|\lt1 .
$$

This is the condition for an autoregressive process of order one to become stationary, whatever its starting value was. If the start itself is drawn at random with the mean $\mu$ and the variance $v$, it is stationary from the first day.

It remains to look at the covariance. Take the deviations $d_t=x_t-\mu$, multiply $d_t=\phi d_{t-1}+w_t$ by $d_{t-1}$ and take the mean. The noise drops out, and $\gamma(1)=\phi\gamma(0)=0.8\cdot2.78\approx2.22$. In the same way each further step brings another factor $\phi$:

$$
\gamma(h)=\phi^h\gamma(0) .
$$

Only the distance $h$ appears, as required. The correlation of neighbours is 0.8, and after 10 steps it has fallen to $0.8^{10}\approx0.11$. A shock is forgotten at the same rate. After $\ln0.5/\ln0.8\approx3.1$ steps half of it is gone.

![Forty simulated paths for each of three processes. With the coefficient 0.8 they stay in a band of constant width, with 1 the band widens like a square root, with 1.05 the paths run away](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/stationarity_fans.svg)

The figure shows what the condition separates. For $\phi=1$ a shock is never forgotten, the variance is $t\sigma_w^2$, and we have a random walk. For $\phi=1.05$ each deviation feeds itself, and after 60 steps the variance is about 3,400. Growth of this kind is rarely seen for long. (For $|\phi|>1$ a stationary solution of the equation does exist, but in it today's value depends on future shocks, so it is of no use as a model.) A negative $\phi$ such as $-0.8$ is as good as 0.8. The process then jumps from side to side, with the same variance.

With more than one past value the condition is stated with the roots of a polynomial. Write the first-order equation without $c$ as $x_t-\phi x_{t-1}=w_t$ and look at $1-\phi z$. It is zero at $z=1/\phi$, and $|\phi|\lt1$ means that this root is larger than 1 in absolute value. For higher orders *all* roots of $1-\phi_1z-\cdots-\phi_pz^p$ must be. A root at exactly 1 is called a *unit root*. It is the case of the random walk. A [moving average model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md) needs no condition at all. A sum of finitely many noise terms is always stationary.

## Two series that rise, two different cures

Models such as ARMA are made for stationary series, and most real series are not stationary. The usual way out is to transform them first. Which transformation is right depends on *why* the series is not stationary.

Consider a line with noise, $x_t=a+bt+w_t$, and a random walk with drift, $x_t=b+x_{t-1}+w_t$. Both rise by $b$ per step on average. In the first, a deviation from the line is gone the next day. In the second it stays forever. The first is called *trend-stationary*, the second *difference-stationary*.

![Two rising series, each with a line subtracted and with differences taken. For the noisy line the subtraction leaves clean noise and differencing leaves an autocorrelation of minus 0.53. For the walk the subtraction leaves long waves with an autocorrelation of 0.95 and differencing leaves clean noise](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/stationarity_remedies.svg)

Each cure works for its own disease and does harm to the other one. Take differences of the noisy line:

$$
x_t-x_{t-1}=b+w_t-w_{t-1} .
$$

The trend is gone, but each shock now appears twice, once with a plus and once with a minus sign. The variance is $2\sigma_w^2$, neighbours share one shock with opposite signs, and their covariance is $-\sigma_w^2$. So the autocorrelation is $-1/2$, in a series that had none before.

If a line is subtracted from the walk, the picture looks tamer, but the shocks are still added up. What remains shows long waves that seem to be cycles, although they are nothing but the walk. Whoever interprets them as business cycles explains noise.

Other causes need other means. If the fluctuations grow with the level, take logarithms. If a season repeats itself, estimate it or compare each value with that of the year before. Both belong to the note on [seasonality and trends](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/seasonality_and_trends.md). If the level jumped at a known date, like that of the Nile in 1899, treat the two parts separately. If the behaviour changes slowly, a model that is refitted on recent data may do.

## Testing for a unit root

Is the coefficient 1 or a little less than 1? The question decides whether shocks last or fade, and so what a forecast looks like. The *Dickey-Fuller test* turns it into a regression. Subtract $x_{t-1}$ on both sides of $x_t=c+\phi x_{t-1}+w_t$:

$$
x_t-x_{t-1}=c+(\phi-1)\thinspace x_{t-1}+w_t .
$$

Now the slope is $\phi-1$. The null hypothesis is

$$
H_0:\ \phi-1=0\quad\text{(unit root)},\qquad H_1:\ \phi-1\lt0\quad\text{(stationary)} .
$$

The idea is easy to picture. If the process has a level to return to, high values are followed by falls and low ones by rises, and the slope is negative.

So far this is an ordinary regression with an ordinary t ratio, the slope divided by its estimated standard error. The surprise is its distribution. If $H_0$ holds, $x_{t-1}$ is a random walk, and the reasoning that leads to Student's t breaks down.

![Histogram of the ratio for 20,000 simulated random walks. It lies far to the left of Student's t distribution, with the centre near minus 1.5 and the 5 percent limit at minus 2.89](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/stationarity_dickey_fuller.svg)

Even without any pull towards a level the ratio is negative in 95% of the cases. In hindsight one can see why. Every single stretch of a walk has a highest and a lowest region, and within the stretch it must have come back from there. The 5% limit for 100 observations is −2.89. Someone who used −1.66 from the t table would declare 45% of all random walks to be stationary.

In practice the steps often have a short memory of their own. One adds a few past differences $x_{t-1}-x_{t-2}$, and so on, to the regression until its residuals look like noise. This is the *augmented Dickey-Fuller test*, or ADF. One also has to decide whether the alternative has a constant level or a level that rises along a line. For a series that obviously rises, the line must be included. Otherwise the test compares two wrong descriptions.

## Turning the question round

If the ADF test does not reject, a unit root has not been shown. The *KPSS test* makes stationarity the null hypothesis. It subtracts the mean, or a line, and adds up the remainders $e_1,e_2,\ldots$ step by step:

$$
S_t=e_1+e_2+\cdots+e_t,\qquad
\text{KPSS}=\frac{1}{n^2\hat\lambda^2}\sum_{t=1}^{n}S_t^2 .
$$

Here $\hat\lambda^2$ is an estimate of the variance that takes the autocorrelation at short distances into account. If the series is stationary around its level, positive and negative remainders alternate and the sums stay moderate. If it wanders, there are long stretches with one sign, and the sums pile up. Large values speak against stationarity. The 5% limit is 0.463 for a constant level and 0.146 for a line.

The two tests have opposite null hypotheses, so a small p-value means the opposite in each of them. Together they can give four answers, and all four occur in real data.

| Series | ADF, $H_0$: unit root | KPSS, $H_0$: stationary | Reading |
|---|---|---|---|
| Nile from 1899, level | −6.91, rejected | 0.12, not rejected | stationary |
| Logarithm of US GDP, line | −2.38, not rejected | 0.21, rejected | unit root |
| Nile from 1871, level | −4.05, rejected | 0.87, rejected | neither fits |
| US unemployment, level | −2.54, not rejected | 0.23, not rejected | undecided |

The third line is the most instructive. The whole Nile series is not a random walk, for it returns quickly to its level. It is not stationary either, because that level changed in 1899. Two rejections are a hint that the truth is not among the two hypotheses, and that one should look at the plot. The fourth line means that 203 quarters are not enough to decide. It does *not* mean that both hypotheses are right.

The product of the United States becomes stationary by taking differences. For its growth rates the tests give −6.97 and 0.32, the pattern of the first line.

```python
import numpy as np
from statsmodels.datasets import macrodata
from statsmodels.tsa.stattools import adfuller, kpss

x = 100 * np.log(macrodata.load_pandas().data["realgdp"].to_numpy())
print(f"ADF  {adfuller(x, regression='ct')[0]:.2f}")
print(f"KPSS {kpss(x, regression='ct', nlags='auto')[0]:.2f}")
```

```text
ADF  -2.38
KPSS 0.21
```

The argument `ct` stands for "constant and trend". For KPSS the p-value of this function never leaves the range from 0.01 to 0.1, because its table ends there. A printed 0.1 means "0.1 or more".

## How much can the tests see?

A simulation shows how far one may trust them. For each coefficient, 5,000 series were produced, all with the constant level 0, and tested at the 5% level.

| $\phi$ | ADF rejects, $n=100$ | KPSS rejects, $n=100$ | ADF rejects, $n=400$ | KPSS rejects, $n=400$ |
|---|--:|--:|--:|--:|
| 0.5 | 100% | 9% | 100% | 9% |
| 0.8 | 87% | 25% | 100% | 28% |
| 0.9 | 34% | 44% | 100% | 54% |
| 0.95 | 13% | 61% | 87% | 79% |
| 1 | 5% | 82% | 5% | 99% |

(KPSS was used with a fixed window of 4 lags for $\hat\lambda^2$. Longer windows reduce the false rejections and also the true ones.)

Read the column of the ADF test for 100 observations from the bottom to the top. A coefficient of 0.95 is stationary, but the test finds it out in only 13% of the cases. "The unit root was not rejected" is therefore almost empty for a short series with strong memory. The KPSS test errs on the other side. For $\phi=0.9$ stationarity is *true* and is rejected in 44% of the samples instead of 5%, because the test confuses long memory with wandering.

Both tests are helpful when the coefficient is far from 1 or the series is long. Near 1 with a short series, no test can separate two processes whose curves look alike. Then one should ask what the choice changes. For a forecast of the next few steps, $\phi=0.95$ and $\phi=1$ give nearly the same answer. For the next 50 steps they give very different ones, and one should say so instead of hiding the choice behind a p-value.

How the transformed series is then modelled is the subject of the [ARIMA models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md). What stationarity permits, and what it does not, when averages are taken over time, follows in [moments and time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/statistical_moments_and_time_series.md). The course lesson on [differencing and growth rates](https://github.com/djeada/Statistics-Notes/blob/main/course/09-differencing-and-growth-rates/theory.md) has a practical example.

## Questions

**1.** A process follows $x_t=3-0.5\thinspace x_{t-1}+w_t$ with $\sigma_w^2=3$. Is it stationary? Calculate its mean, its variance and the correlation of neighbours.

<details>
<summary>Answer</summary>

Yes, since $|-0.5|\lt1$. The mean is $3/(1+0.5)=2$, the variance $3/(1-0.25)=4$, and the correlation of neighbours $-0.5$. A value above the mean tends to be followed by one below it.

</details>

**2.** A pure wave is $x_t=\cos(2\pi t/12)$. Change it in one respect: before the start somebody draws at random, with equal probabilities, at which of the twelve positions the wave begins. Is the new process stationary?

<details>
<summary>Answer</summary>

Yes. On each day all twelve positions are equally likely, so the mean is 0 and the variance $1/2$ on every day, and the covariance depends only on the distance. Shifting the window merely rotates the positions. Still, each single realisation is a perfect wave. This shows that stationarity is a statement about the whole ensemble. A real season is different. Its starting point is not random, for we know when December is.

</details>

**3.** White noise is stationary. Somebody takes differences anyway, and then once more. What are the variance and the correlation of neighbours after the second time?

<details>
<summary>Answer</summary>

The second difference is $w_t-2w_{t-1}+w_{t-2}$. Its variance is $(1+4+1)\sigma_w^2=6\sigma_w^2$. Neighbours share two shocks with the products $-2$ and $-2$, so their covariance is $-4\sigma_w^2$ and the correlation $-2/3$. Each unnecessary difference makes the series noisier and adds a dependence that was not there. A strongly negative first autocorrelation is a sign of one difference too many.

</details>

**4.** A colleague tests 80 monthly values, gets an ADF p-value of 0.30 and writes: "The series is a random walk." What is wrong, and what should be done?

<details>
<summary>Answer</summary>

A null hypothesis that is not rejected is not proven. For 100 values even a coefficient of 0.9 escapes the test in two thirds of the cases. The text should say that a unit root cannot be excluded. A look at the KPSS result, the plot and the nature of the quantity helps further. If it is a temperature or a percentage, which has natural limits, a level to which it returns is more plausible. Finally, one can compare the forecasts of both models on later data.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/dependence_and_identification.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/stationarity.ipynb).
