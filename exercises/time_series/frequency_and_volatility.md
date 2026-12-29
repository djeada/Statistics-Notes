# Frequency and Volatility: Exercises

These problems belong to two notes:

- [Frequency-Domain Analysis](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/frequency_domain_analysis.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/frequency_domain_analysis.ipynb))
- [Financial Time Series Models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/financial_time_series_models.md) ([notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/financial_time_series_models.ipynb))

## 1. How long should the record be?

The number of visitors of a website is recorded every hour. You expect a daily and a weekly cycle. With 30 days of data, at which places $k$ of the periodogram do they appear? What goes wrong, and which record length would you choose?

<details>
<summary>Solution</summary>

There are $n=720$ values, and a cycle with the period $P$ hours appears at $k=n/P$. The daily cycle is at $720/24=30$. The weekly one would be at $720/168=4.29$, which is not a whole number. Its power is spread over $k=4$, 5 and their neighbours, so it looks lower and wider than it is, and it leaks into other frequencies.

Take whole weeks. With 28 days $n=672$, the weekly cycle is at $k=4$ and the daily one at 28, and both fit exactly. The shorter record gives the clearer picture.

The bars between them stay useful. If weekdays and weekends have different daily patterns, there are peaks at $28\pm4$ and at the multiples of 28 and 4. They belong to the shape of the same two cycles.

</details>

## 2. The wheel that turns backwards

A film shows 24 pictures per second. A carriage wheel with 12 equal spokes turns 1.9 times per second. How does it seem to turn in the film? What does one see at 2.0 and at 2.1 turns? Now one spoke is painted red. What changes?

<details>
<summary>Solution</summary>

The wheel looks the same whenever a spoke has taken the place of the next one. That happens $12\cdot1.9=22.8$ times per second. Only frequencies up to 12 per second can be seen, and 22.8 cannot be told from $22.8-24=-1.2$. The pattern seems to move backwards by 1.2 spokes per second, a tenth of a turn.

At 2.0 turns the frequency is exactly 24, and the wheel stands still. At 2.1 it turns forwards, again with only a tenth of a turn per second.

With a red spoke the picture repeats itself only after a full turn, 1.9 times per second. This is far below the limit of 12, and the eye can follow the red spoke correctly. So aliasing depends on the fastest cycle *in the signal*, not on the thing that moves. It cannot be undone afterwards, but knowledge about the object, here a mark, can prevent it.

</details>

## 3. A cycle of eight years

A quantity grows in a perfectly straight line, 0, 1, 2, …, 7 in eight years. An analyst reports: "65% of the variation belongs to a cycle of eight years." Calculate the sums of squares for four and for two cycles in the record ($k=4$ and $k=2$). For $k=3$ it is 4.7. Check the claim.

<details>
<summary>Solution</summary>

The deviations from 3.5 are $-3.5,-2.5,\ldots,3.5$ with the sum of squares 42. For $k=4$ the cosine alternates between 1 and $-1$:

```math
a=\tfrac18(-3.5+2.5-1.5+0.5+0.5-1.5+2.5-3.5)=-0.5,\qquad na^2=2 .
```

For $k=2$ the cosine is $1,0,-1,0$ and the sine $0,1,0,-1$, twice each:

```math
a=\tfrac28(-3.5+1.5+0.5-2.5)=-1,\qquad b=\tfrac28(-2.5+0.5+1.5-3.5)=-1,\qquad\tfrac n2(a^2+b^2)=8 .
```

What remains for $k=1$ is $42-2-8-4.7=27.3$, and that is 65%. The calculation is right, and the sentence is nonsense.

The method can describe a line only by waves, and the slowest wave does most of the work. The largest bar at $k=1$, with the others falling behind it, is the typical trace of a trend. A cycle that is seen only once, exactly as long as the record, is never evidence of a cycle. Subtract the line first.

</details>

## 4. How high is high?

For white noise each value of the periodogram, divided by the mean, is larger than $x$ with probability $e^{-x}$. A series of 100 months has about 50 frequencies. The highest bar, at a period of 5.3 months, is five times the mean. Is it a discovery? From which height on would it be one at the 5% level? What if somebody had predicted exactly this period?

<details>
<summary>Solution</summary>

One given bar reaches five times the mean with probability $e^{-5}=0.0067$. But this is the highest of 50, and in pure noise at least one of them gets there with probability

```math
1-(1-e^{-5})^{50}=0.29 .
```

It is not a discovery. For 5% we need $(1-e^{-x})^{50}=0.95$, which gives $x=6.9$.

If the period was named before the data were seen, the 0.0067 counts, and the same bar is good evidence. The number is the same, the question is different. A period of 12 months would have been predicted by everybody. One of 5.3 months needs an explanation from outside, or a second record in which it appears again.

All of this holds against *white* noise. If the series has a memory, compare the bar with the neighbouring frequencies.

</details>

## 5. The smoother that turns things round

Somebody smooths the series 5, 3, 5, 3, 5, 3, … with the mean of each value and its two neighbours. What comes out? Explain it with the factor by which this filter multiplies a wave of frequency $f$. Is the filter with the weights $\frac14,\frac12,\frac14$ better?

<details>
<summary>Solution</summary>

At a high value the mean is $(3+5+3)/3=3.67$, at a low one $(5+3+5)/3=4.33$. The smoothed series is low where the original is high.

A cosine wave at the times $t-1$, $t$ and $t+1$ gives, after the parts with the sine have cancelled,

```math
\tfrac13\bigl(1+2\cos(2\pi f)\bigr)\cos(2\pi ft) .
```

The factor is 1 for very slow waves and 0 for the period 3. For faster waves it is *negative*, and at the period 2 it is $-\frac13$. The waves come out upside down.

With the weights $\frac14,\frac12,\frac14$ the factor is $\frac12(1+\cos(2\pi f))$. It falls from 1 to 0 at the period 2 and is never negative. Here all smoothed values are 4. Weights that fall towards the ends are gentler than a window with sharp edges, for the same reason for which a taper reduces leakage.

</details>

## 6. Two funds with the same average

Fund A gains 1% every year. Fund B gains 21% and loses 19% in turn. Both advertise "1% per year on average". What has become of 100 euro after ten years? Explain the difference with log returns, and show that the loss is about half the variance.

<details>
<summary>Solution</summary>

A has $100\cdot1.01^{10}=110.5$ euro. B multiplies by $1.21\cdot0.81=0.9801$ every two years, so it has $100\cdot0.9801^5=90.4$ euro. That is a loss of 1% per year.

The log returns of B are $\ln1.21=0.191$ and $\ln0.81=-0.211$ with the mean $-0.010$. They add up over time, and therefore their mean describes what happens to the money. The simple returns do not add up.

From $\ln(1+R)\approx R-\frac12R^2$ the mean log return is about the mean return minus half the mean square, here $0.01-\frac12\cdot0.04=-0.01$, since the returns lie 20 points to either side of 1%. Fluctuation costs growth, even if the average is the same. A report should give the growth over the whole period, and not the mean of the yearly returns.

</details>

## 7. Two kinds of weather

On 90% of all days the returns of a share are normal with standard deviation 1%, on the other 10% normal with standard deviation 3%, always with the mean 0. Find the total variance and the kurtosis. How many days in ten years (2,500 days) lie beyond four total standard deviations? How many would a normal distribution with the same variance promise?

<details>
<summary>Solution</summary>

The variance is $0.9\cdot1+0.1\cdot9=1.8$, a standard deviation of 1.34%. The fourth power of a normal variable has the mean $3\sigma^4$, so

```math
\text{kurtosis}=\frac{3\thinspace(0.9\cdot1+0.1\cdot81)}{1.8^2}=\frac{27}{3.24}=8.3 .
```

Four standard deviations are 5.37%. On calm days this never happens in practice. On wild days it is $5.37/3=1.79$ standard deviations and has the probability 0.074. Over all days that is 0.0074, or 18 days in ten years. The normal distribution promises 0.000063, or 0.16 days.

Every single day was normal, and the mixture is not. If the wild days come in a row and one can recognize them, a model for the variance removes most of the surprise. If they are scattered at random, no GARCH model can help, and the heavy tail has to be put into the distribution itself.

</details>

## 8. Five bad days

A bank announces every day a loss that should be exceeded with a probability of only 1%. In 250 days it was exceeded five times, on the days 101, 102, 103, 104 and 200. Is five too many? Is there another problem?

<details>
<summary>Solution</summary>

Expected are 2.5. If the limits are right and the days independent, the number is binomial, and five or more happen with probability 0.11. The number alone is no reason to object.

But four of the five days follow each other. If five days are chosen at random among 250, at least one pair of neighbours occurs in only 8% of the cases, and here there are three pairs. On the evening of day 101 the bank knew that things had become restless, and its limit for day 102 should have been wider.

The limits are about right on average over the year and wrong when they are needed. This is what happens with a constant variance. A limit has to pass both tests, the right number of exceptions and exceptions that do not announce each other. The second one often says more, because the number of exceptions is so small.

</details>

## 9. Bad news counts double

In the model $h_t=0.05+0.05\varepsilon_{t-1}^2+0.10\varepsilon_{t-1}^2D_{t-1}+0.85h_{t-1}$ the indicator $D$ is 1 after a negative shock and 0 otherwise. Today's variance is 1. Compare tomorrow's variance after a shock of $+3$ and of $-3$ percent. Find the persistence and the long-run variance if the shocks are symmetric. Would the autocorrelations of the squared returns reveal the asymmetry?

<details>
<summary>Solution</summary>

After $+3$ it is $0.05+0.45+0.85=1.35$, after $-3$ it is $1.35+0.90=2.25$, a standard deviation of 1.5% against 1.16%.

Half of the shocks are negative, and on average half of the squares come with $D=1$. So the mean variance follows the factor $0.05+\frac12\cdot0.10+0.85=0.95$, and the long-run variance is $0.05/(1-0.95)=1$. An ordinary GARCH model with $\alpha_1=0.10$ and $\beta_1=0.85$ has the same persistence and the same long-run variance.

The squares do not know the sign of a return, so their autocorrelations cannot show the difference. Look at the correlation between today's *return* and tomorrow's *square*. It is zero in the ordinary model and negative here. Whoever wants to find an asymmetry must use a statistic that contains the sign.

</details>
