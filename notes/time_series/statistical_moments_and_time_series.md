# Statistical Moments and Time Series

How warm is the sea off the coast of Peru? Monthly temperatures are available from 1950 to 2010, 732 values with a mean of 23.09 °C. After removing the regular difference between summer and winter, their standard deviation is 1.08 °C. The formula for the [standard error of a mean](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) gives $1.08/\sqrt{732}=0.04$ °C. That would be a precise result.

Let us check it. If the formula is right, the means of single decades, with 120 months each, should scatter with a standard deviation of about $1.08/\sqrt{120}\approx0.10$ °C.

![Monthly sea temperatures with the season removed, moving between about 20.7 and 27.7 degrees with several high peaks. The means of the six decades lie between 22.77 and 23.60](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/statistical_moments_and_time_series_sea.svg)

They scatter much more. The standard deviation of the six means is 0.33 °C, three times what was promised. Something in the formula does not fit the sea.

The definitions of [mean, variance and higher moments](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md) are the same for a time series as for anything else. This note is about what changes when they are *estimated* along time: how certain they are, whether they mean what we think, and what one can do if they change.

## The error of a mean when neighbours resemble each other

The plot shows the reason. If one month is too warm, so is the next. An El Niño, the warm phase of this sea, often lasts for most of a year. Twelve warm months in a row are not twelve pieces of evidence for a warm sea, but one.

To turn this into a number, start with four values $x_1,\ldots,x_4$ of a [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) process with the variance $\sigma^2$. Let the correlation of neighbours be 0.8, and let it fall by the factor 0.8 with each further step. The variance of the sum $x_1+\cdots+x_4$ is the sum of the covariances of all pairs, including each value with itself. In units of $\sigma^2$ they are

| | $x_1$ | $x_2$ | $x_3$ | $x_4$ |
|---|--:|--:|--:|--:|
| $x_1$ | 1 | 0.8 | 0.64 | 0.512 |
| $x_2$ | 0.8 | 1 | 0.8 | 0.64 |
| $x_3$ | 0.64 | 0.8 | 1 | 0.8 |
| $x_4$ | 0.512 | 0.64 | 0.8 | 1 |

For independent values only the four ones on the diagonal would be there. Now the sum is

$$
4+2(3\cdot0.8+2\cdot0.64+1\cdot0.512)=12.384 .
$$

The mean is the sum divided by 4, so its variance is $12.384\thinspace\sigma^2/16=0.774\thinspace\sigma^2$, and the standard error is $0.88\thinspace\sigma$ instead of $0.5\thinspace\sigma$. The four values together are worth as much as 1.3 independent ones.

For $n$ values the distance $h$ occurs $n-h$ times on each side of the diagonal. Divide by $n^2$ and take $\sigma^2/n$ out:

$$
\mathrm{Var}(\bar x)=\frac{\sigma^2}{n}\left[1+2\sum_{h=1}^{n-1}\left(1-\frac hn\right)\rho(h)\right] .
$$

In front stands the familiar formula, and the bracket corrects it. Here $\rho(h)$ is the [autocorrelation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) at the distance $h$. If the bracket is $k$, then $n$ dependent values are worth $n/k$ independent ones. This is called the *effective sample size*.

## A rule of thumb

If the autocorrelations fall geometrically, $\rho(h)=\phi^h$, and the record is long, the bracket has a simple form. The factor $1-h/n$ is then near 1 wherever $\phi^h$ still matters, and the [geometric series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/series.md) gives

$$
1+2(\phi+\phi^2+\phi^3+\cdots)=1+\frac{2\phi}{1-\phi}=\frac{1+\phi}{1-\phi} .
$$

| Correlation of neighbours $\phi$ | −0.5 | 0 | 0.5 | 0.8 | 0.9 | 0.95 |
|---|--:|--:|--:|--:|--:|--:|
| Bracket | 1/3 | 1 | 3 | 9 | 19 | 39 |
| 100 values are worth | 300 | 100 | 33 | 11 | 5 | 3 |

A correlation of 0.5 looks harmless and already costs two thirds of the data. Close to 1 hardly anything remains. A *negative* correlation helps: a value that is too high is followed by one that is too low, and the errors cancel faster than by chance.

## Back to the sea

The neighbouring months of the sea have a correlation of 0.91. According to the rule of thumb the bracket would be about 22, and the 732 months would be worth only 33. But the rule assumes geometric decay, and that can be checked.

![Bars of the autocorrelation of the sea temperature. They fall from 0.91 after one month to zero after a year and are slightly negative afterwards. A curve with the powers of 0.91 falls much more slowly](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/statistical_moments_and_time_series_correlations.svg)

The sea forgets faster. After 12 months the correlation is about zero, while $0.91^{12}$ is still 0.32. So it is better to put the estimated autocorrelations themselves into the bracket. One must not take all of them, because those at large distances are mostly noise. I use the first 24 with weights that fade out linearly. This gives a bracket of 7.9, and

$$
\mathrm{SE}=1.08\cdot\sqrt{\frac{7.9}{732}}\approx0.11\ \text{°C} .
$$

The 732 months are worth 93 independent ones. The number 24 is a choice. With 12 lags the bracket is 7.5, with 48 it is 6.2, and the standard error hardly changes. Estimates of this kind are known as *Newey-West* or HAC standard errors.

A second way needs no autocorrelations at all. Take the means of whole years. They have an autocorrelation of only 0.04, so they can be treated as independent. Their standard deviation is 0.89 °C, and there are 61 of them:

$$
\mathrm{SE}=\frac{0.89}{\sqrt{61}}\approx0.11\ \text{°C} .
$$

The two ways agree. This second one, called *batch means*, is worth remembering. Make the blocks so long that neighbouring blocks no longer know of each other, and then use the ordinary formula.

```python
import numpy as np
from statsmodels.datasets import elnino

table = elnino.load_pandas().data.iloc[:, 1:].to_numpy()  # 61 years, 12 months
months = (table - table.mean(axis=0)).ravel()
years = table.mean(axis=1)
print(f"from months {months.std(ddof=1) / np.sqrt(732):.2f}")
print(f"from years  {years.std(ddof=1) / np.sqrt(61):.2f}")
```

```text
from months 0.04
from years  0.11
```

What about the decades? With the corrected formula their means should have a standard deviation of $1.08\sqrt{7.9/120}\approx0.28$ °C. We observed 0.33. That fits. It still does not prove that the true mean stayed the same. The three later decades are all warmer than the three earlier ones, and if the level itself has moved, no standard error describes "the" mean.

## The variance suffers too

The usual $s^2$, divided by $n-1$, is on average equal to $\sigma^2$ if the values are independent. For dependent values it is too small, because they stay close to each other and therefore also to their own mean. In general

$$
E[s^2]=\frac{n}{n-1}\left(\sigma^2-\mathrm{Var}(\bar x)\right) .
$$

In our example with four values this is $\frac43(1-0.774)\thinspace\sigma^2=0.30\thinspace\sigma^2$. Whoever calculates $s/\sqrt n$ from four such values makes two mistakes in the same direction. The $s$ is too small, and the $\sqrt n$ is too large. For long records the first effect disappears. The second remains.

## One history instead of many

In the note on [stochastic processes](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stochastic_processes_and_white_noise.md) the mean $\mu$ was an average over all possible histories. We see only one history and average along time. When does the second average lead to the first? A process for which it does is called *ergodic* (for the mean).

The formula for $\mathrm{Var}(\bar x)$ answers the question. The average over time finds $\mu$ if this variance goes to zero for long records, and it does so if the autocorrelations die away. A process that forgets its past passes, sooner or later, through all its typical states. One long history then contains what many short ones would show.

Here is a process that does not forget. A factory makes thermometers. Each one has a constant error of its own, with a standard deviation of 0.5 °C, and in addition a new random error of 1 °C each day. The true temperature is 20 °C.

![Left: the running means of six series approach 20 degrees. Right: six thermometers, whose running means settle at six different values between 19 and 21 degrees](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/statistical_moments_and_time_series_ergodic.svg)

This process is stationary: every day has the same mean, variance and covariances. But two days of the same thermometer share its own error, however far apart they are. The covariance stays at $0.5^2=0.25$ and never dies away. The daily errors average out, the constant one does not:

$$
\mathrm{Var}(\bar x)=0.5^2+\frac{1^2}{n} .
$$

After 1,000 days a thermometer shows a perfectly steady mean which is wrong by half a degree or so. Nothing in its record gives a hint of that. Only a second thermometer can do it.

The same confusion occurs with people. The average blood pressure of one person over many days and the average of many persons on one day are different quantities. If people differ permanently, the first says little about the second, and a relation that holds *between* persons need not hold *within* one person over time.

## Moments that move

If the mean or the variance changes, a single number for the whole record is an average over different worlds. The obvious remedy is to calculate it for a short stretch and to move this stretch along the series. This is called a *rolling window*:

$$
\bar x_t=\frac1w\sum_{j=0}^{w-1}x_{t-j},\qquad
s_t^2=\frac{1}{w-1}\sum_{j=0}^{w-1}(x_{t-j}-\bar x_t)^2 .
$$

![Left: the quarterly growth of the US economy with its rolling standard deviation over 8 and 20 quarters. It falls to about half in the middle of the 1980s. Right: the rolling mean of pure noise forms smooth waves](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/statistical_moments_and_time_series_rolling.svg)

On the left is the quarterly growth of the American economy. The mean hardly changed, 0.86% per quarter before 1984 and 0.78% from 1984 to 2007. The spread did. Its standard deviation fell from 1.09 to 0.51. Economists call this period the *Great Moderation*. With one standard deviation for all years one would be too bold before 1984 and too cautious after it.

The width $w$ is a compromise. For normal and independent values the relative error of a standard deviation from $w$ values is about $1/\sqrt{2(w-1)}$, which is 27% for 8 quarters and 16% for 20. The short window reacts fast and trembles, the long one is calm and late. A window that looks only backwards describes on average the situation $(w-1)/2$ steps ago. One that is centred on $t$ has no such delay, but it needs values from the future, so it cannot be used for a forecast.

The right panel is a warning. It shows independent noise, whose true mean is 0 all the time, and its rolling mean over 12 values. The curve forms rises and falls that seem to have a meaning. They come from the calculation. Two windows that are $h$ steps apart share $w-h$ of their values, and therefore have the correlation $1-h/w$. For neighbours that is $11/12\approx0.92$, although the noise has no memory at all. Every rolling curve is smooth, whatever it was made from.

So before one interprets a wave in a rolling mean, one should ask how large such waves are by chance. For independent values their standard deviation is $\sigma/\sqrt w$, here $1/\sqrt{12}\approx0.29$. For dependent values it is larger, by the root of the bracket from above.

The course lesson on [rolling statistics](https://github.com/djeada/Statistics-Notes/blob/main/course/10-rolling-statistics/theory.md) uses such windows to find unusual days.

## Questions

**1.** Three values have the variance $\sigma^2$. Neighbours have the correlation 0.5, and values two steps apart have none. What is the variance of their mean, and how many independent values are they worth?

<details>
<summary>Answer</summary>

The table has three ones on the diagonal and four entries of 0.5, with the sum 5. The variance of the mean is $5\sigma^2/9\approx0.56\sigma^2$ instead of $0.33\sigma^2$. The bracket is $5/3$, and the three values are worth $3/(5/3)=1.8$ independent ones.

</details>

**2.** Instead of once a month the temperature of the sea is measured every day. There are now 30 times as many values. Does the standard error of the mean fall by the factor $\sqrt{30}$?

<details>
<summary>Answer</summary>

No, it hardly changes. The measurements within a month are almost copies of each other. The bracket grows about as fast as $n$. How much we know about the mean depends on how many warm and cold phases we have seen, that is, on the length of the record in years. More frequent measuring only reduces the error of the single monthly value.

</details>

**3.** What happens to the mean over time of a [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md) that starts at 0 and has steps with the variance 1? Is it a good estimate of the expected value 0?

<details>
<summary>Answer</summary>

No. The first step is contained in all $n$ values, the second in $n-1$ of them, the last in one. So the variance of the mean is $(1^2+2^2+\cdots+n^2)/n^2$, which is about $n/3$. For 100 steps the standard deviation is 5.8, and for longer walks it is larger still. The longer the record, the *worse* the estimate. The walk is not stationary, and it is certainly not ergodic.

</details>

**4.** A physiotherapist measures 200 patients once and finds that those who walk more have a lower pulse at rest. She tells a patient that his pulse will fall if he walks more. What does her statement assume?

<details>
<summary>Answer</summary>

She transfers a relation between persons to the course of one person over time. Her data contain a single moment for each patient. The difference between two people may come from age or health, which influence both walking and the pulse and do not change when somebody starts to walk. Her advice may well be right. But it would take data in which the same people are followed over time, and better still an experiment, to show it.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/foundations.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/statistical_moments_and_time_series.ipynb).
