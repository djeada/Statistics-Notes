# Financial Time Series Models

Yesterday a share lost 4%. What will it do today? About the direction the past says almost nothing. If it did, many people would trade on it until the pattern was gone. But about the *size* of the movement we know something: today will probably be another restless day. Calm days follow calm days, and wild ones follow wild ones.

The models in this note forecast this restlessness, the variance of the next return. They leave the direction open. All prices below are simulated, so that we know the truth and can compare. The note is about statistics and not a guide to investing.

## From prices to returns

A price is a bad object for statistics. It wanders like a [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md) and has no mean to return to. And a step from 100 to 102 is as large, for the owner, as one from 200 to 204. So one looks at relative changes.

The obvious one is the *simple return* $R_t=P_t/P_{t-1}-1$. It has an unpleasant property. Let a price go from 100 to 90 and then to 99. The simple returns are -10% and +10%. Their sum is zero, but one percent of the money is gone. Relative changes multiply: $0.9\cdot1.1=0.99$.

Logarithms turn products into sums. The *log return* is

$$
r_t=\log P_t-\log P_{t-1}=\log\frac{P_t}{P_{t-1}} .
$$

For the two days it is -10.54% and +9.53% with the sum -1.01%, and this is exactly $\log(99/100)$. Over several days all prices in the middle cancel, so that log returns add up to the log return of the whole period. For small changes the two kinds are almost the same. A step from 100 to 102 is a simple return of 2% and a log return of 1.98%.

Use log returns to add over time, and simple returns to average over the shares of a portfolio, because there it is the amounts of money that add up. From now on $r_t$ is a log return in percent.

Before any modelling, look at the raw numbers. A share that is split into two seems to lose half its value overnight. A return from Friday to Monday covers three days. And whoever mixes returns in percent with returns as decimals gets variances that differ by the factor 10,000.

## What the returns show

![Simulated price and daily returns over 2000 days: the returns stay around zero, but their size changes in long waves, followed by the band of two conditional standard deviations](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/financial_time_series_models_returns.svg)

The figure shows 2000 days of a simulated share. Its returns display three features that are also found in real markets.

The returns themselves are nearly uncorrelated. Their [autocorrelations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) are small and without a pattern. (Four of forty lie outside the band for white noise, and not two. That band assumes a constant variance, and is too narrow here.)

The squared returns are strongly correlated, over weeks. All forty autocorrelations are far outside the band. This is *volatility clustering*, and it proves that the returns are not independent, although they are uncorrelated.

Large returns are more frequent than a normal distribution allows. Six of the 2000 days are more than four standard deviations away from the mean. A normal distribution would give 0.13 such days. The *kurtosis*, the mean of the fourth powers of the standardized returns, is 4.9 instead of 3.

![Left: autocorrelations of the returns are near zero, those of the squared returns between 0.1 and 0.35 for forty days. Right: the histogram on a logarithmic scale has heavier tails than the normal curve](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/financial_time_series_models_memory.svg)

## A variance with a memory

Write the return as a mean plus a shock, and the shock as a standard shock times today's scale:

$$
r_t=\mu+\varepsilon_t,\qquad\varepsilon_t=\sqrt{h_t}\thinspace z_t .
$$

The $z_t$ are independent with mean 0 and variance 1. The *conditional variance* $h_t$ is fixed already in the evening before. It is the variance of today's return for somebody who knows the past.

The simplest idea is that yesterday's squared shock raises today's variance. This is the ARCH(1) model (*autoregressive conditional heteroskedasticity*), proposed by Robert Engle in 1982:

$$
h_t=\alpha_0+\alpha_1\varepsilon_{t-1}^2 .
$$

Three properties follow quickly.

*The sign is unpredictable.* The mean of $\varepsilon_t=\sqrt{h_t}z_t$, given the past, is $\sqrt{h_t}\cdot0=0$. So shocks are uncorrelated with everything before, whatever $h_t$ does. A large $h_t$ announces a large movement, not a loss.

*The long-run variance.* On average $\varepsilon_t^2$ is as large as $h_t$. Call this average $V$, take averages on both sides, and $V=\alpha_0+\alpha_1V$, so $V=\alpha_0/(1-\alpha_1)$. This needs $\alpha_1<1$.

*The squares follow an autoregression.* Split $\varepsilon_t^2$ into its expected value $h_t$ and a surprise $\eta_t=\varepsilon_t^2-h_t$. Then

$$
\varepsilon_t^2=\alpha_0+\alpha_1\varepsilon_{t-1}^2+\eta_t .
$$

That is an [AR(1) model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md), and it explains why the squares are correlated while the returns are not.

But ARCH(1) forgets too fast. Take $\alpha_0=\alpha_1=0.5$, which gives $V=1$. After a day with -4% the variance jumps to $0.5+0.5\cdot16=8.5$. If the next day brings a harmless 1%, it falls back to $0.5+0.5\cdot1=1$. Real unrest lasts for weeks. One would need many lagged squares, each with its own coefficient.

## GARCH: one more term

Tim Bollerslev's solution of 1986 was to let the variance remember itself:

$$
h_t=\alpha_0+\alpha_1\varepsilon_{t-1}^2+\beta_1h_{t-1} .
$$

This is GARCH(1,1), where G stands for *generalized*. All three coefficients must not be negative, and $\alpha_0$ must be positive, otherwise a variance below zero could come out.

Let us follow it for four days, with the values used in the simulation, $\alpha_0=0.02$, $\alpha_1=0.10$ and $\beta_1=0.88$. For simplicity the mean is 0. The first variance is 1, so a normal day moves the price by about 1%. The first return is 0.5%:

$$
h_2=0.02+0.10\cdot0.5^2+0.88\cdot1=0.925 .
$$

A small return, and the variance falls a little. Then comes the day with -4%:

$$
h_3=0.02+0.10\cdot(-4)^2+0.88\cdot0.925=0.02+1.6+0.814=2.434 .
$$

The next return is expected to have a standard deviation of $\sqrt{2.434}=1.56$ percent instead of 1%. A program continues in the same way:

```python
import numpy as np

a0, a1, b1 = 0.02, 0.10, 0.88
h = 1.0
for r in (0.5, -4.0, 1.0, -0.3):
    h = a0 + a1 * r**2 + b1 * h
    print(f"return {r:4.1f}: next variance {h:.3f}, standard deviation {np.sqrt(h):.2f}")
```

```text
return  0.5: next variance 0.925, standard deviation 0.96
return -4.0: next variance 2.434, standard deviation 1.56
return  1.0: next variance 2.262, standard deviation 1.50
return -0.3: next variance 2.019, standard deviation 1.42
```

Two quiet days are not enough to calm the model down. That is the difference from ARCH(1).

Where does the long memory come from? Replace $h_{t-1}$ on the right by its own formula, then $h_{t-2}$, and so on:

$$
h_t=\frac{\alpha_0}{1-\beta_1}+\alpha_1\bigl(\varepsilon_{t-1}^2+\beta_1\varepsilon_{t-2}^2+\beta_1^2\varepsilon_{t-3}^2+\cdots\bigr) .
$$

All past squares are in it, with weights that shrink by the factor 0.88 per day. It is [exponential smoothing](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md) of the squared shocks, plus a constant. If the constant is dropped and the weights are chosen to add up to 1, $h_t=(1-\lambda)\varepsilon_{t-1}^2+\lambda h_{t-1}$, one has the *exponentially weighted moving average* that is popular in risk departments.

The same averaging as before gives the long-run variance

$$
V=\frac{\alpha_0}{1-\alpha_1-\beta_1}=\frac{0.02}{1-0.98}=1 .
$$

And the changing variance also produces heavy tails, although every $z_t$ is normal. A mixture of calm and wild days has more very small *and* more very large values than one normal distribution with the average variance. For normal shocks the kurtosis is $3(1-p^2)/(1-p^2-2\alpha_1^2)$ with $p=\alpha_1+\beta_1$. Here this is 6.1. (Our sample shows only 4.9. The kurtosis hangs on a few extreme days, and most samples give less than the true value.)

## The forecast of the variance

For tomorrow the variance is known exactly from the recursion. What about later days? The square $\varepsilon_{t+1}^2$ is not known yet, but its expected value is $h_{t+1}$. So the expected variance follows

$$
E[h_{t+2}]=\alpha_0+(\alpha_1+\beta_1)h_{t+1},
$$

and, measured from the long-run value,

$$
E[h_{t+k}]=V+(\alpha_1+\beta_1)^{k-1}(h_{t+1}-V) .
$$

The unrest fades by the factor $\alpha_1+\beta_1$, called the *persistence*, every day. For 0.98 half of it is left after $\log0.5/\log0.98=34$ days.

![Expected variance over 120 days: from 2.43 after the day with a loss of 4%, and from 0.4 after a calm spell, both curves approach the long-run variance 1](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/financial_time_series_models_forecast.svg)

After the day with -4% the variance of tomorrow is 2.43. Ten days later it is still expected to be $1+0.98^{10}\cdot1.434=2.17$.

How uncertain is the total return of the next ten days? The returns are uncorrelated, so their variances add up, to 23.1, and the standard deviation is $\sqrt{23.1}=4.8$ percent. On an average day it would be $\sqrt{10}=3.2$ percent. The common rule "daily standard deviation times $\sqrt{10}$" gives $1.56\cdot\sqrt{10}=4.9$ percent. For ten days it is good enough. For a year it would treat a bad week as if it lasted forever.

## Fitting and checking

The parameters are estimated by [maximum likelihood](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md). For any candidate values the recursion produces all variances $h_t$. With normal shocks one minimizes $\sum_t(\log h_t+\varepsilon_t^2/h_t)$. The second term punishes surprises, the first an exaggerated variance.

For our 2000 days this gives $\hat\alpha_0=0.027$, $\hat\alpha_1=0.113$ and $\hat\beta_1=0.861$, not far from the truth. Length matters a lot. In 150 simulated series of 2000 days the estimated persistence lies between 0.96 and 0.99 in the middle 90% of the cases. With 250 days, one year, it lies between 0.46 and 1.00. One year of data cannot tell a short memory from a long one.

To check the fit, divide each shock by its $\sqrt{h_t}$. The result should be independent values with variance 1. Here the squares of these standardized shocks have no autocorrelation left (all below 0.03 in absolute value for the first five lags), and the kurtosis is 3.0. In real data the kurtosis usually stays above 3. Then even the $z_t$ have heavy tails, and one replaces the normal distribution by a t distribution, scaled to variance 1.

What is the model good for? One use is a limit that a loss exceeds with a probability of only 1%. (With the sign reversed, banks call it the *value at risk*.) For normal shocks it is $\mu-2.33\sqrt{h_t}$. We compare it with the same limit from a constant variance, on the simulated days:

| Limit calculated with | all days | calmer 80% of the days | wildest 20% |
| --- | ---: | ---: | ---: |
| constant variance | 1.3% | 0.1% | 5.8% |
| GARCH | 1.0% | 0.9% | 1.0% |

Over all days both seem acceptable. But the constant limit is broken again and again in the wild times, when it is needed. (The comparison is friendly to GARCH, because the data were made by a GARCH process and the same days were used for fitting.)

Many variants exist. Falling prices often raise the variance more than rising ones. The GJR model adds a term $\gamma\varepsilon_{t-1}^2$ that acts only after negative shocks. The general GARCH($p,q$) uses $q$ squared shocks and $p$ earlier variances. Books and programs differ in the order of the two letters, so read the equation.

## What the model cannot do

It does not predict the direction. In the simulated data the correlation between the variance and the return of the same day is 0.00.

It does not see a storm coming. The variance rises *after* the first large movement. The worst day of our series, -5.0%, was less of a surprise, because it fell into a wild period with an expected standard deviation of 2.4%. But the first day of such a period always finds the model asleep.

It takes every change of the variance for a passing one. This is the most dangerous point. The next figure uses independent returns with no memory at all. Only their standard deviation changes once, on day 1000, from 0.7% to 1.6%, as after a change in the rules of a market.

![Returns with a constant standard deviation of 0.7 and later 1.6: the fitted GARCH standard deviation needs more than a hundred days to reach the new level](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/financial_time_series_models_break.svg)

The fitted GARCH model has $\hat\alpha_1+\hat\beta_1=1.00$, a memory without end. If each half is fitted alone, $\hat\alpha_1$ is 0.00 in both. The "persistence" was one jump that the model does not know. This is the same trap as with the [river Nile](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/state_space_models.md), whose level seemed to drift until one noticed the step. A persistence very close to 1 in a long series should make you look for breaks. And with $\alpha_1+\beta_1=1$ the formula for the long-run variance divides by zero.

Finally, the model knows only what is in the data. If there was no crash in the sample, a crash has no place in the forecast, however many decimals the 1% limit has. A forecast of the variance should therefore be tested on later days, one day at a time, like [any other forecast](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md), and a careful user asks in addition what would happen in a case that has not occurred yet.

## Questions

**1.** A price falls by 50% and then rises by 50%. What are the simple returns, the log returns and the change over both days? Which rise would bring it back?

<details>
<summary>Answer</summary>

From 100 the price goes to 50 and to 75. The simple returns add up to zero, but a quarter is lost. The log returns are $100\log0.5=-69.3$ percent and $100\log1.5=+40.5$ percent with the sum $100\log0.75=-28.8$ percent. To come back, the price must double. That is a simple return of +100% and a log return of +69.3%, just the opposite of the fall.

</details>

**2.** Use $\alpha_0=0.05$, $\alpha_1=0.15$ and $\beta_1=0.80$. What is the long-run variance? Today's variance is 1, and the shock is +3%. What is the variance of tomorrow, and what would it be after -3%?

<details>
<summary>Answer</summary>

$V=0.05/(1-0.95)=1$. Tomorrow's variance is $0.05+0.15\cdot9+0.80\cdot1=2.20$, a standard deviation of 1.48%. After -3% it is the same, since only the square enters. If losses should count more than gains, an asymmetric model such as GJR is needed.

</details>

**3.** A colleague finds no autocorrelation in the daily returns and concludes that they are independent, so that a wild week says nothing about the next one. What is wrong?

<details>
<summary>Answer</summary>

Autocorrelation measures only linear relations between the returns themselves. A wild day may be followed by a large gain or by a large loss. The two cancel in the correlation, and the size remains predictable. The test for this is the autocorrelation of the squares (or of the absolute values). Uncorrelated means independent only in special cases, for example if all returns together are normally distributed.

</details>

**4.** With the parameters of the text, today's variance forecast is 0.25, a very calm time. What does the model expect for 34 days later, and what happens to the calculated risk of somebody who multiplies today's standard deviation by the square root of the number of days?

<details>
<summary>Answer</summary>

After 34 days half of the distance to the long-run variance is left: $1-0.98^{34}\cdot0.75=0.62$. The root rule assumes that the variance stays at 0.25 all the time and gives a standard deviation of $\sqrt{34\cdot0.25}=2.9$ percent for the next 34 days. Adding the expected variances gives 15.4, or 3.9%. In calm times the rule underestimates the risk, and after wild days it exaggerates it.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/frequency_and_volatility.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/financial_time_series_models.ipynb).
