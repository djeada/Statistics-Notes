# Random Walk

Anna and Ben toss a coin 100 times. For heads Ben pays one euro to Anna, for tails she pays one to him. In the whole second half of the game one of them is ahead without interruption. There is not a single tie after toss 50. Is the coin loaded?

Most people would suspect it. But with a fair coin this happens in 51% of all games. A sum of pure chance looks quite different from what we expect. It wanders far away, stays there for long, and shows rises and falls that seem to have a cause. This note explains why, and what follows for prices, temperatures and other series that may behave in the same way.

## Adding up coin tosses

Suppose the first ten tosses are H H T H T T H H H T. The score from Anna's point of view is then

```text
toss    +1  +1  -1  +1  -1  -1  +1  +1  +1  -1
score    1   2   1   2   1   0   1   2   3   2
```

Each score is the one before plus something new. A process of this kind is a *random walk*:

$$
x_t=x_{t-1}+w_t .
$$

The steps $w_t$ are independent with the mean 0 and the variance $\sigma_w^2$. Here $\sigma_w^2=1$, since the squared step is always 1. Put the rule for $x_{t-1}$ into the rule for $x_t$, and so on down to the start:

$$
x_t=x_0+w_1+w_2+\cdots+w_t .
$$

The present value is the sum of everything that ever happened. No step is weighted less because it is old. The euro of the first toss counts just as much after 100 tosses as the euro of the last one.

## Mean, variance and memory

The steps have the mean 0, so $E[x_t]=x_0$. Averaged over many games the score stays at zero. For the variance we use that the steps are independent, so that their variances add up:

$$
\mathrm{Var}(x_t)=\underbrace{\sigma_w^2+\sigma_w^2+\cdots+\sigma_w^2}_{t\text{ times}}=t\thinspace\sigma_w^2 .
$$

The standard deviation is $\sigma_w\sqrt t$. After 25 tosses it is 5 euro, after 100 tosses 10 euro. On average the score after 100 tosses is 8 euro away from zero, in one direction or the other. The mean is constant, but the variance grows without limit. The walk has no level to which it belongs, and is therefore not [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md).

How strongly are two times $s\lt t$ connected? Both sums contain the steps up to $s$. What comes later is independent of them. So the covariance is the variance of the common part, $s\sigma_w^2$, and the correlation is

$$
\frac{s\thinspace\sigma_w^2}{\sqrt{s\thinspace\sigma_w^2}\sqrt{t\thinspace\sigma_w^2}}=\sqrt{\frac st} .
$$

The scores after 81 and after 100 tosses have the correlation $\sqrt{0.81}=0.9$. In a record of a random walk neighbours are nearly identical, and the [autocorrelations](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) estimated from it fall very slowly. Note that the correlation depends on both times and not only on their distance.

Now the long lead is no longer a mystery. After 50 tosses the score is typically some 7 euro from zero. The next 50 tosses will move it by some 7 euro again. Whether that brings it back to zero is about an even bet.

![Left: five simulated games, some of which stay on one side of zero for more than 60 tosses. Right: the probability for the last tie is highest at the very beginning and the very end of the game](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/random_walk_games.svg)

The right panel is calculated exactly, by counting paths. The most likely moments for the last tie are the start and the end of the game, not the middle. In 31% of the games there is no tie after toss 20. In 8% the same player leads from the first toss to the last.

This does not contradict the law of large numbers. The *share* of heads comes closer and closer to one half, because the score divided by $t$ has the standard deviation $1/\sqrt t$. But the score itself is not pulled back to zero. The excess of heads is not worked off, it is only diluted.

## The best forecast is boring

Anna is 4 euro ahead. What will the score be ten tosses later? The future steps have the mean 0, so the best guess is 4. The same holds for any number $h$ of steps ahead:

$$
\hat x_{t+h}=x_t,\qquad\text{error variance}=h\thinspace\sigma_w^2 .
$$

The forecast is a horizontal line, and its uncertainty grows like $\sqrt h$. With ten tosses to come, the standard deviation is $\sqrt{10}\approx3.2$ euro. A lead of 4 euro is not a "trend" that will go on, and it is not a "deviation" that must be corrected either.

This forecast has a name, the *naive forecast*. For exchange rates and share prices it is notoriously hard to beat, and every more complicated method should be compared with it. The note on [forecasting](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md) does so.

If we look at the changes instead of the values, the walk disappears:

$$
x_t-x_{t-1}=w_t .
$$

Taking *differences* undoes the adding up. The differences are plain noise, and everything we know about independent observations can be used for them.

## A walk with a direction

Let every step have a mean $\delta$, called the *drift*:

$$
x_t=x_{t-1}+\delta+w_t,\qquad x_t=x_0+t\delta+w_1+\cdots+w_t .
$$

The mean is now a straight line with the slope $\delta$. The variance is still $t\sigma_w^2$. So the walk scatters around the line, but it does not return to it. If a big step takes it 5 units above the line, the best forecast runs parallel to the line, 5 units higher, forever.

The drift grows like $t$, the chance part only like $\sqrt t$. In the long run the drift wins. How long does it take until it stands out, say, until it is as large as two standard deviations? From $t\delta=2\sigma_w\sqrt t$ we get

$$
t=\left(\frac{2\sigma_w}{\delta}\right)^2 .
$$

The gross domestic product of the United States grew by 0.776% per quarter on average between 1959 and 2009, with a standard deviation of 0.880%. The formula gives $(2\cdot0.880/0.776)^2\approx5$ quarters. The direction is hard to miss. For a share that gains 0.03% per trading day with a daily standard deviation of 1%, realistic but made-up numbers, it gives 4,444 days, or 18 years. That is the reason why it is so difficult to tell a good fund manager from a lucky one.

The drift is estimated by the mean of the differences. But look at what this mean is:

$$
\bar d=\frac{(x_1-x_0)+(x_2-x_1)+\cdots+(x_n-x_{n-1})}{n}=\frac{x_n-x_0}{n} .
$$

Everything between the first and the last value cancels. For the national product, 202 steps lead from 2,710 to 12,990 billion dollars, and $100\ln(12{,}990/2{,}710)/202=0.776$. Measuring every day instead of every quarter would not improve this estimate at all. Only a longer period does. Its estimated standard error is $0.880/\sqrt{202}=0.062$.

![The logarithm of the American national product from 1959 to 2009. A forecast made in 1990 rises in a straight line with a band that widens. The true curve runs in the lower half of the band and drops just below it in 2009](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/random_walk_forecast.svg)

The figure shows a forecast from the first quarter of 1990, with the drift and the spread of the years before. The path that really followed ran below the line all the time. In the recession of 1991 and again in 2009 it even left the band for some quarters. The economy did not hurry back to the old line.

A random walk is only an approximation here. The growth rates of neighbouring quarters have a correlation of 0.30, while the steps of a pure walk have none. The [ARIMA models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) extend the walk by such short memories.

## Two walks that seem to belong together

Take two random walks that have nothing to do with each other, and calculate the correlation of their values.

![Two simulated walks that both fall over 100 steps. Their values are strongly correlated with 0.91, their steps are not correlated at all](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/random_walk_pair.svg)

For this pair the correlation is 0.91. A regression of one on the other has a slope with a t statistic of 22. According to any textbook table this is beyond all doubt, and it is wrong. The two series come from separate random numbers.

This pair was picked because it is striking, of course. How often does it happen? Here are 10,000 pairs of independent walks for each length, with normal steps.

| Observations | 25 | 100 | 400 |
|---|--:|--:|--:|
| Correlation beyond ±0.5 | 41% | 40% | 40% |
| Correlation beyond ±0.8 | 8% | 8% | 7% |
| Slope "significant" at the 5% level | 53% | 76% | 88% |
| The same test for the steps | 5% | 5% | 5% |

![Histograms of the correlation for 25 and 400 observations. For noise the histogram becomes narrow with more data. For random walks it is equally wide in both cases and covers nearly the whole range](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/random_walk_nonsense.svg)

The two upper rows are the disturbing ones. For ordinary data the estimated correlation comes closer to the truth with more observations. Here it does not. With 400 values it is spread as widely as with 25.

The reason is that a walk has no typical length of its waves. Look at 25 steps or at 400 steps: after rescaling the axes, both pictures show the same few large swings. Two such curves with three or four big swings each will often happen to run in parallel, or in opposite directions. More data bring longer swings, not more of them. The test, however, counts the observations. It believes that it has 400 independent points, and so it becomes *more* certain the longer the series is. That explains the third row.

This phenomenon has been known since Yule wrote about "nonsense correlations" in 1926. Granger and Newbold showed in 1974 how seriously it affects regressions with economic data, and since then it has been called *spurious regression*.

A warning sign is found in the residuals. If a regression describes the relation correctly, its residuals should not have a memory of their own. The residuals of two unrelated walks wander themselves. The *Durbin-Watson statistic*, the sum of the squared changes of the residuals divided by the sum of their squares, is near 2 for independent residuals. For our pairs with 100 observations its median is 0.15.

The remedy is in the last row of the table. Compare the *steps*. If one series really drives the other, the changes of one will usually show up in the changes of the other. The course lesson on [spurious correlation](https://github.com/djeada/Statistics-Notes/blob/main/course/14-spurious-correlation-and-autocorrelation/theory.md) practises this.

```python
import numpy as np

rng = np.random.default_rng(7)
walks = rng.normal(size=(10_000, 2, 100)).cumsum(axis=2)
r = np.array([np.corrcoef(pair)[0, 1] for pair in walks])
r_steps = np.array([np.corrcoef(np.diff(pair))[0, 1] for pair in walks])
print(f"beyond 0.5: walks {np.mean(abs(r) > 0.5):.0%}, steps {np.mean(abs(r_steps) > 0.5):.0%}")
```

```text
beyond 0.5: walks 39%, steps 0%
```

There is one exception. Two walks can be tied to each other, like a person and a dog on a leash. Each of them wanders, but their distance stays limited. Then the relation of the *levels* is real, and by taking differences one would throw it away. Such series are called *cointegrated*, and they are treated under [multivariate time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/multivariate_time_series.md).

## Is my series a random walk?

A random walk is a claim about the steps: they have no memory, and nothing pulls the level back. The first half is easy to check. Take differences and look at their autocorrelations. The unemployment rate wanders like a walk, but its quarterly changes have a correlation of 0.65 with the changes of the quarter before. A rate that rises tends to go on rising for some time, so this is not a pure walk.

The second half is difficult. If the level is pulled back only a little, for example with $x_t=0.97x_{t-1}+w_t$, a hundred observations look just like a walk. The question whether the coefficient is exactly 1 is called the question of a *unit root*. The tests for it, and how little they can do with short series, are described in the note on [stationarity](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md).

Often reason helps more than a test. A temperature, an unemployment rate or a blood pressure has limits which it cannot leave, so in the very long run it is no random walk. The model may still be an excellent description for the next few steps. And if a wandering quantity is measured with errors, the differences contain the errors twice, with opposite signs. For that case there are [state space models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/state_space_models.md), which separate the walk from the noise.

Prices are usually described with a random walk of their logarithms, so that a step means a percentage and the price cannot become negative. See the note on [financial time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/financial_time_series_models.md).

## Questions

**1.** After 50 tosses Anna has won 30 times. How far is she ahead, and what is the best forecast for her share of heads after 100 tosses? Will the coin "make up" for the surplus?

<details>
<summary>Answer</summary>

She is $30-20=10$ euro ahead, and the expected score after 100 tosses is still 10. This corresponds to 55 heads out of 100, a share of 55%. The share is expected to fall from 60% to 55%, although the coin compensates for nothing. The surplus of ten stays and is divided by a larger number.

</details>

**2.** How likely is it that the score is exactly zero after 100 tosses? Compare this with the 8% of the games in which there is never a tie.

<details>
<summary>Answer</summary>

There must be exactly 50 heads: $\binom{100}{50}/2^{100}\approx0.080$. The two probabilities are not just similar, they are equal. For every even number of tosses there are as many paths that never return to zero as there are paths that end at zero. This is a well known result about random walks, and the symmetric shape of the bar chart in the text comes from it.

</details>

**3.** Between 1959 and 2001 the yearly means of the American national product and of the carbon dioxide in the air over Hawaii have a correlation of 0.994. The yearly growth of the product in percent and the yearly increase of the carbon dioxide have a correlation of 0.11. What does each number say?

<details>
<summary>Answer</summary>

The first says that both series rose during the same 43 years. The price of stamps or the number of published novels rose too and would do as well. The second asks a sharper question: was the increase of the gas larger in years of strong growth? With 42 changes a correlation of 0.11 is well within the range of chance. This does not acquit the economy. The gas comes from the sum of the emissions of the whole world over decades, and yearly changes in one country are the wrong place to look for it. Differencing protects against false relations, but it can also hide slow and true ones.

</details>

**4.** Two teams estimate the drift of the same share over ten years. One uses 2,500 daily prices, the other 120 monthly prices. Who has the better estimate of the drift per year?

<details>
<summary>Answer</summary>

Both have the same. The mean of the differences depends only on the first and the last price, and these agree. For the *standard deviation* of the steps it is different. There the daily data are far better, because every single step contributes information.

</details>

**5.** The forecast interval of the national product was calculated with $\sigma_w\sqrt h$. The growth rates have a positive autocorrelation of 0.30. Is the interval too wide or too narrow?

<details>
<summary>Answer</summary>

Too narrow. If a weak quarter tends to be followed by another weak one, the errors do not cancel as well as independent errors would. The variance of a sum contains the covariances of all pairs of steps, and these are positive here. For two quarters the variance is $2\sigma_w^2(1+0.30)$ instead of $2\sigma_w^2$.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/foundations.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/random_walk.ipynb).
