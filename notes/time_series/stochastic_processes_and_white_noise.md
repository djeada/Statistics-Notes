# Stochastic Processes and White Noise

Every evening a café counts the money in its till. The amount never agrees exactly with the receipts. Somebody got too much change, somebody else left a coin. To keep it simple, let the error be one euro too much or one euro too little, with equal probability, and independent from day to day. The owner writes down the running balance of the errors.

After three days the balance reads 1, 2, 1. What would it have read if the coins had fallen differently? The question sounds idle, but all statistics of time series depends on it. We have one history and want to say something about chance. For that we need the histories that did not happen.

## All possible histories

Three days with two possible errors each make $2^3=8$ histories, all equally likely.

| Errors of days 1, 2, 3 | Balance after day 1 | day 2 | day 3 |
|---|--:|--:|--:|
| +1, +1, +1 | 1 | 2 | 3 |
| **+1, +1, −1** | **1** | **2** | **1** |
| +1, −1, +1 | 1 | 0 | 1 |
| +1, −1, −1 | 1 | 0 | −1 |
| −1, +1, +1 | −1 | 0 | 1 |
| −1, +1, −1 | −1 | 0 | −1 |
| −1, −1, +1 | −1 | −2 | −1 |
| −1, −1, −1 | −1 | −2 | −3 |

The table can be read in two directions. A *column* belongs to one day and contains everything that could happen on that day. It is a random variable. A *row* is one complete history, called a *realisation* or a sample path. The whole table is a *stochastic process*: a family of random variables, one for each time, together with the probabilities of all rows. The set of all possible histories is also called the *ensemble*.

![Left: the eight possible histories of three days as a branching pattern, with the observed one in blue. Right: forty histories of 100 days spread out like a fan, and one of them is highlighted](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/stochastic_processes_and_white_noise_histories.svg)

What we call "the data" is a single row. Of all other rows we know nothing, except what our model says about them.

In these notes $x_t$ stands both for the random variable of time $t$ and for the value that was observed. This is usual for time series, and the context tells which one is meant. The errors of the till will be called $w_t$ and the balance $x_t=w_1+\cdots+w_t$.

## Averages down and averages across

Averages of a column are called *ensemble averages*. In each column the positive and negative values balance, so the mean is 0 on every day. For the variance of day 3 we square the last column and average:

$$
\frac{9+1+1+1+1+1+1+9}{8}=3 .
$$

For the first two days the same calculation gives 1 and 2. The variance of the balance grows from day to day, while the variance of the single error stays 1.

Two columns can be compared as well. The products of day 2 and day 3 are 6, 2, 0, 0, 0, 0, 2 and 6. Their mean is 2, and since both means are 0, this is the covariance of the balances of two days. The columns are related: whoever has a high balance on day 2 still has a high one on day 3.

The columns alone do not describe the process. Shuffle each column separately. Every day would have the same distribution as before, but a history could jump from 2 to −3 overnight. What makes the process is which values occur *together*, in other words the joint distribution of all days.

With real data we can only average along the row. The mean of the observed balance is $(1+2+1)/3\approx1.33$. It has little to do with the ensemble mean 0, and waiting longer would not help, as the fan on the right of the figure suggests. When averages along one history may take the place of averages over the ensemble is a question of its own, treated in the note on [moments and time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/statistical_moments_and_time_series.md). It needs, to begin with, columns that are all alike. That property is called [stationarity](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md). The errors of the till have it, their balance does not.

Time need not run in days. The temperature exists at every moment, and customers can enter at any second. Such processes in continuous time are usually observed at regular intervals, and then they are treated like the others.

## What is new today

Suppose we have seen the balances 1 and 2. Only the first two rows of the table are still possible. They end with 3 and 1, so the expected balance of day 3 is 2, the balance of day 2. What remains uncertain is one euro up or down.

Every process can be split like this into what the past tells us and what it does not:

$$
x_t=\underbrace{E[x_t\mid\text{past}]}_{\text{predictable}}+\underbrace{w_t}_{\text{new}} .
$$

The new part is called the *innovation*. By construction its mean is zero *whatever the past was*. If it were not, the past would contain a hint about it, and the hint would belong to the first term. The aim of modelling is to put into the first term everything that can be predicted. What is left over should then look like the errors of the till: without memory. This is why the processes without memory, however dull, come first.

## White noise

A process $w_t$ is called *white noise* if it has the mean 0, the same finite variance $\sigma_w^2$ at all times, and no correlation between different times:

$$
E[w_t]=0,\qquad\mathrm{Var}(w_t)=\sigma_w^2,\qquad\mathrm{Cov}(w_t,w_{t-h})=0\quad\text{for }h\neq0 .
$$

The name comes from light. White light contains all colours in equal strength, and white noise contains all frequencies in equal strength, as the note on [frequency domain analysis](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/frequency_domain_analysis.md) shows. Following the same picture, noise in which the slow movements dominate is called red.

The definition speaks about correlation only. Correlation measures how well one value can be predicted from another *by a straight line*. No correlation is therefore less than one might think. Here are three processes which all satisfy the definition.

The first is ordinary: independent draws from a normal distribution. This is the "noise" that most people have in mind.

For the second take independent normal numbers $z_t$ with variance 1 and multiply neighbours,

$$
w_t=z_t\thinspace z_{t-1} .
$$

The mean of a product of independent variables is the product of the means, so $E[w_t]=0$, and the variance is $E[z_t^2]E[z_{t-1}^2]=1$. For neighbours we get

$$
E[w_tw_{t-1}]=E[z_t\thinspace z_{t-1}^2\thinspace z_{t-2}]=0\cdot1\cdot0=0 .
$$

So this is white noise. And yet two neighbours are not independent, since both contain $z_{t-1}$. If that number was large, both are large in size. Their signs give nothing away, their sizes do.

The third contains no chance at all. Start with 0.3 and apply the rule

$$
y_t=2y_{t-1}^2-1
$$

again and again: 0.3, −0.82, 0.345, −0.762, 0.162, −0.948, and so on. The numbers jump around between −1 and 1 without ever repeating themselves visibly. Each one is completely determined by the one before it. But the rule gives the same successor for $y$ and for $-y$. In the long run both are equally frequent, so in the average of $y_{t-1}y_t$ they cancel. The correlation is zero, for this distance and for all others.

![Three processes, each as a series of 100 values and as a plot of each value against the one before. Independent noise gives a round cloud, the product noise a cloud with a dense centre and long arms, the rule a perfect parabola](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/stochastic_processes_and_white_noise_noises.svg)

The upper row shows how little one can tell from looking at the series. The lower row plots each value against its predecessor, and the third panel solves the riddle at once. For all three the best straight line through the points is flat.

## A ladder of assumptions

The three examples stand for three levels of "unpredictable".

| | Uncorrelated | Mean cannot be predicted | Independent |
|---|---|---|---|
| Normal draws | yes | yes | yes |
| Product $z_tz_{t-1}$ | yes | yes | no |
| Rule $2y^2-1$ | yes | no | no |

The last column is the strongest property: the past says nothing about the next value, in whatever way one asks. Such noise, if all values also have the same distribution, is called *iid*, for independent and identically distributed.

The middle column says that $E[w_t\mid\text{past}]=0$. The next value may be anything, but no knowledge of the past shifts its mean. A process with this property is called a *martingale difference*. The innovations of the last section are of this kind. Returns of shares come close to it: whether tomorrow brings a gain or a loss is hard to predict, but after a stormy day another stormy one is likely. Models for this are found in the note on [financial time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/financial_time_series_models.md).

The first column is all that the definition of white noise asks for. It is enough for calculating variances and covariances of sums, and for the best *linear* forecast. It is not enough for the claim that nothing can be forecast.

With a constant variance, each property implies the one to its left. Without it the ladder breaks at one place. Errors that are independent but twice as large on Saturdays have an unpredictable mean and are not white noise in the strict sense. For a process whose joint distributions are all normal, the distinctions vanish: there, uncorrelated means independent. This is why one speaks of *Gaussian white noise*. But it takes joint normality. It does not suffice that each single value is normal.

## How to recognise it

Given a series, or the residuals of a model, how can one see whether it is white noise? The estimated autocorrelations of independent noise are not exactly zero. For $n$ values they scatter around zero with a standard deviation of about $1/\sqrt n$, and 95% of them lie within $\pm1.96/\sqrt n$. The [autocorrelation function](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) is drawn with this band.

As an example with real data, take the flow of the Nile in the 72 years from 1899 on. The first ten autocorrelations are

```text
0.18  0.02  -0.08  -0.30  -0.14  0.05  -0.01  0.21  -0.04  -0.06
```

and the band is $\pm1.96/\sqrt{72}=\pm0.23$. One of the ten lies outside. For ten values that is no surprise, since each of them has a chance of 5% to do so. Apart from its mean of 850 the river of these years behaves much like white noise. Tests that judge all lags together are described under [randomness tests](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/randomness_tests.md).

The autocorrelations of the values cannot separate our three processes, of course. The usual second step is to look at the squares.

![Autocorrelations of 2,000 values and of their squares. All values are uncorrelated. For the squares the product noise shows a correlation of about 0.25 at lag 1, the other two show nothing](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/stochastic_processes_and_white_noise_squares.svg)

For the product noise the squares at distance 1 are correlated with 0.25. This can be calculated. Both squares contain $z_{t-1}^2$, and for a standard normal variable $E[z^4]=3$, so $E[w_t^2w_{t-1}^2]=1\cdot3\cdot1=3$. The product of the means is 1, and the covariance is 2. The variance of $w_t^2$ is $E[w_t^4]-1=3\cdot3-1=8$, and $2/8=0.25$.

The rule passes even this second test. Only the plot against the previous value exposes it. No finite list of checks can prove that a series is noise. One can only fail to find a pattern of the kind one has looked for.

There is a trap in the band as well. The $1/\sqrt n$ was derived for *independent* noise. In a simulation with 4,000 series of 500 values each, the first autocorrelation left the band in about 5% of the cases for the independent noise, and in 26% for the product noise. White noise of the weaker kind triggers false alarms far too often.

## What white noise is used for

From white noise all the usual models are built by adding, weighting and feeding back. Summed up it gives the balance of the café, a [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md). A weighted sum of the last few values is a [moving average model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md). With an infinite sum of weights that die away one obtains the [autoregressive models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md), and the condition for this sum to exist is in the note on [series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/series.md).

In the other direction white noise is the target. If the residuals of a model still show autocorrelation, a part of the mean was predictable and has been missed. If their squares do, the mean may be right, but the forecast intervals are too wide in quiet times and too narrow in stormy ones. If neither shows anything, the model has used what can be used with straight lines. That is a reason to be content, and not a proof.

## Questions

**1.** In the table of the café, look only at the histories with a balance of 1 after day 1. What are the mean and the variance of the balance on day 3?

<details>
<summary>Answer</summary>

These are the first four rows with the final balances 3, 1, 1 and −1. Their mean is 1 and their variance $(4+0+0+4)/4=2$. The past fixes the mean, and two new errors with variance 1 each have been added since.

</details>

**2.** A friend tosses a coin once. For heads he writes the series 1, 1, 1, 1, …, for tails −1, −1, −1, −1, … Is this a stochastic process? Is it white noise? What does one learn about it from a very long record?

<details>
<summary>Answer</summary>

It is a process with only two realisations. Each column is $+1$ or $-1$ with probability one half, just like an error of the till, with mean 0 and variance 1. But it is not white noise, because all columns are equal and have the correlation 1. A record of a million values contains one single random event. It shows the row we are in, and nothing about the other one.

</details>

**3.** Let $w_t$ be independent errors of $+1$ or $-1$ euro as in the café, and let $v_t=w_tw_{t-1}$. This looks like the product noise. Are $v_t$ and $v_{t-1}$ independent this time?

<details>
<summary>Answer</summary>

Yes. The size of $v_t$ is always 1, so there is no size to be predicted. Only the sign is random, and whatever $w_{t-1}$ was, multiplying it with a fresh $w_t$ gives $+1$ and $-1$ with equal probability. In the text the dependence came from the varying size of $z_{t-1}$. The same formula can be independent or not, depending on the distribution that is put in.

</details>

**4.** You fit a model to daily sales. The residuals show no autocorrelation at any lag. A colleague concludes that the forecast cannot be improved. Name two ways in which he may be wrong.

<details>
<summary>Answer</summary>

There may be a nonlinear pattern, such as "after an extreme day in either direction sales are low". A straight line cannot see it, like the parabola in the text. And there may be information outside the series. Tomorrow's weather or a holiday can predict sales although past sales do not. White residuals say only that the linear use of this one series is exhausted.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/foundations.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/stochastic_processes_and_white_noise.ipynb).
