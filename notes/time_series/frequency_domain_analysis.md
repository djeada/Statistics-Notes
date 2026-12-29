# Frequency-Domain Analysis

The number of dark spots on the sun has been recorded for more than three hundred years. It rises and falls. How long is one cycle? One could count the peaks by eye, but the peaks are uneven, and in many series they are hidden in noise or in each other.

The idea of this note is to turn the question round. Instead of looking for peaks, try waves of every length on the data and ask how much each of them explains. A plot of the answers is called the *periodogram*. It is nothing more than a large regression, cut into independent pieces. We first calculate one by hand, then look at the sun, and then at three ways in which such a plot deceives: too much noise, a record that ends at the wrong moment, and measurements that are too far apart.

## A regression on waves

These are the sales of a garden centre in eight quarters, in thousands (made-up numbers):

```text
5  9  6  2  7  8  3  0
```

A wave that repeats after $P$ quarters has the *period* $P$ and the *frequency* $f=1/P$, the number of cycles per quarter. To let it start anywhere, use a cosine and a sine together:

$$
x_t=\bar x+a\cos(2\pi ft)+b\sin(2\pi ft)+e_t,\qquad t=0,1,\ldots,n-1 .
$$

The size of the wave is $\sqrt{a^2+b^2}$. For a given $f$ this is an ordinary regression with two predictors.

It becomes very simple for the frequencies $f=k/n$, which make exactly $k$ full cycles in the record. For these *Fourier frequencies* the columns are uncorrelated with each other, and the squares of each column add up to $n/2$. So every coefficient can be calculated by itself:

$$
a=\frac2n\sum_t(x_t-\bar x)\cos(2\pi ft),\qquad b=\frac2n\sum_t(x_t-\bar x)\sin(2\pi ft),
$$

and the wave explains the sum of squares $\frac n2(a^2+b^2)$, no matter which other waves are in the model.

Try the yearly cycle, $f=2/8=1/4$. The mean is 5, and the deviations are $0,4,1,-3,2,3,-2,-5$. The cosine takes the values $1,0,-1,0$ and again, the sine $0,1,0,-1$ and again:

$$
a=\frac28(0-1+2+2)=0.75,\qquad b=\frac28(4+3+3+5)=3.75 .
$$

The sum of squares is $4\cdot(0.75^2+3.75^2)=58.5$. The deviations have the total 68, so one wave explains 86% of all variation.

![Left: eight quarterly sales with a wave of period four. Right: the sum of squares 68 divided among one to four cycles: 8.4, 58.5, 0.6 and 0.5](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/frequency_domain_analysis_sales.svg)

The right panel repeats this for one, three and four cycles in the eight quarters. (For $k=n/2$ the sine is zero everywhere. Only $a=\frac1n\sum(x_t-\bar x)\cos(\pi t)$ remains, and it explains $na^2$.) The four parts add up to 68. Nothing is left over, because eight numbers have been rewritten as one mean and seven wave coefficients. This is an [analysis of variance](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/analysis_of_variance.md) by frequency.

## The periodogram

Instead of the sum of squares one plots half of it,

$$
I(f)=\frac1n\Bigl[\Bigl(\sum_t(x_t-\bar x)\cos(2\pi ft)\Bigr)^2+\Bigl(\sum_t(x_t-\bar x)\sin(2\pi ft)\Bigr)^2\Bigr] .
$$

For the yearly cycle that is $(3^2+15^2)/8=29.25$. A cosine and a sine fit together into one complex number, $e^{-i\theta}=\cos\theta-i\sin\theta$. So $I(f)$ is also $\frac1n$ times the squared absolute value of $\sum_t(x_t-\bar x)e^{-2\pi ift}$, the *discrete Fourier transform*. The *fast Fourier transform* calculates it for all $k$ at once:

```python
import numpy as np

sales = np.array([5, 9, 6, 2, 7, 8, 3, 0])
transform = np.fft.rfft(sales - sales.mean())
print(np.round(np.abs(transform) ** 2 / 8, 2))
```

```text
[ 0.    4.19 29.25  0.31  0.5 ]
```

The first value belongs to $k=0$, where the mean has been removed. Programs scale the periodogram differently, by factors like 2 or $2\pi$, and some count the negative frequencies separately. Compare positions of peaks between programs, not heights.

There is a second way to the same numbers. Multiply out the squares, and pairs of observations at the distance $h$ appear, the same ones as in the [autocovariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocovariance_function.md) $\hat\gamma(h)$. The result is

$$
I(f)=\hat\gamma(0)+2\sum_{h=1}^{n-1}\hat\gamma(h)\cos(2\pi fh) .
$$

For the sales and $f=1/4$ the cosine vanishes at odd lags. The sums of products at the lags 0, 2, 4 and 6 are 68, $-38$, 25 and $-20$, and $\frac18[68+2(38+25+20)]=29.25$. So the periodogram contains the same information as the autocorrelation function, only sorted by cycles instead of by distances.

## The cycle of the sun

The yearly sunspot numbers from 1700 to 2008 are part of statsmodels. There are 309 values, hence 154 frequencies $k/309$.

![Left: raw periodogram of the sunspots with peaks at 11.0, 10.0 and 103 years. Right: the mean of seven neighbours shows one broad hump between 9 and 13 years, and the spectrum of an AR(2) model has a similar but lower hump](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/frequency_domain_analysis_sunspots.svg)

The highest peak is at $k=28$, a period of $309/28=11.0$ years. This one wave explains 27% of the variance. The periods between 9 and 12.5 years together explain 59%. The cycle of the sun takes about eleven years.

But the picture shows more, and here the difficulties begin. There is a second high peak at $309/31=10.0$ years and one at 103 years. Does the sun have three cycles?

## Noise that does not go away

What does the periodogram of pure white noise look like? Its true spectrum is flat, since no frequency is preferred. The coefficients $a$ and $b$ are weighted sums of independent values, so they are approximately normal and independent, each with the variance $2\sigma_w^2/n$. Then $I=\frac n4(a^2+b^2)$ is $\sigma_w^2/2$ times a [chi-square](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) variable with 2 degrees of freedom. Its mean is $\sigma_w^2$, as it should be. Its standard deviation is also $\sigma_w^2$, and $n$ has disappeared from the formula.

![Periodograms of white noise with 100 and with 1600 values are equally ragged around the true value 1; the average over 33 neighbours is much smoother](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/frequency_domain_analysis_noise.svg)

This is unlike almost everything else in statistics. More data do not make the plot more precise. They make it finer: 1600 values give 800 frequencies instead of 50, and each of them is as uncertain as before, because it still rests on just two coefficients.

A ragged plot always has a highest peak. Among 154 frequencies of pure noise the largest value is on average 5.6 times the mean (simulated, and the theory for exponential variables gives $1+\frac12+\cdots+\frac1{154}=5.6$). So a peak of five times the mean proves nothing. The 11-year peak has 41 times the mean and is beyond doubt. The one at 103 years has 13 times the mean, but the comparison with a *flat* spectrum is not fair to it. Series with slow, irregular changes have large values at low frequencies without any cycle. And 309 years contain only three such cycles. That is no basis for a law of nature.

The cure for the noise is averaging. Take the mean of $m$ neighbouring values, and the standard deviation falls to $1/\sqrt m$ of the mean. For $m=7$ the average rests on 14 squared coefficients, and the 95% limits for the true value are 0.54 and 2.49 times the estimate. Alternatively, cut the series into pieces and average their periodograms (*Welch's method*). Either way we pay with resolution. Peaks closer together than the smoothing window become one.

In the right panel of the sunspot figure the peaks at 11.0 and 10.0 years have merged into one broad hump. Is this a loss? A cycle like a clock would give one sharp line. Between the 28 maxima that we can pick out from 1705 to 2001 there are on average 11.0 years, but the single distances vary from 8 to 15. A cycle that sometimes hurries and sometimes takes its time spreads over several frequencies, and the two peaks are parts of the same irregular cycle.

## What is being estimated

For a [stationary](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) series whose autocovariances fade fast enough, put the true values into the formula above. The result is the *spectral density*

$$
S(f)=\gamma(0)+2\sum_{h=1}^{\infty}\gamma(h)\cos(2\pi fh) .
$$

Its area over all frequencies from $-\frac12$ to $\frac12$ is $\gamma(0)$, the variance. So it tells how the variance is distributed over fast and slow movements. The smoothed periodogram is an estimate of it.

Filters are easy to understand in this language. If a wave of frequency $f$ is sent through $y_t=x_t-cx_{t-1}$, the result is a wave of the same frequency, multiplied by $1-ce^{-2\pi if}$. The spectrum is multiplied by the squared absolute value of this factor. For differences, $c=1$, that is $4\sin^2(\pi f)$. It is 0.004 for a period of 100 years, 0.32 for 11 years and 4 for 2 years. Differencing removes a trend and at the same time amplifies the fastest noise a thousandfold compared with slow movements.

The same rule read backwards gives the spectrum of an [autoregressive model](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md). An AR(2) model is a filter that turns the series into white noise, so

$$
S(f)=\frac{\sigma_w^2}{|1-\phi_1e^{-2\pi if}-\phi_2e^{-4\pi if}|^2} .
$$

For the sunspots $\hat\phi_1=1.39$ and $\hat\phi_2=-0.69$, and this curve has its maximum at a period of 11.4 years. It is drawn in the figure. No clock is built into this model. It is a system that likes to swing with a certain period and is pushed by random shocks, like a swing in gusty wind.

The difference matters for forecasts. The next figure fits the best wave to the first 100 years. It has a period of 10.4 years and explains 41% of the variance there.

![A wave with period 10.4 years fits the sunspots from 1700 to 1799 well; continued after 1800 it soon has peaks where the sunspots have valleys](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/frequency_domain_analysis_drift.svg)

Continued into the next fifty years, it has a correlation of $-0.56$ with the truth. It predicts peaks for the valleys. A peak in the periodogram says that there is a typical cycle length. It does not promise that the cycle keeps time. For yearly seasons, which follow the calendar, waves can be continued. For cycles of the sun or of business they cannot.

## Leakage: when the record ends in mid-cycle

The columns of the regression are uncorrelated only for whole numbers of cycles. The true wave does not care how long we measured. Take a perfect wave without noise in 100 values. If it makes exactly 10 cycles, all of its power is in one bar. If it makes 10.5, the power is spread over the whole axis. This is called *leakage*.

![A wave with 10 cycles gives one bar, one with 10.5 cycles gives two bars of less than half the height and small ones everywhere. On a logarithmic scale tapering reduces the distant values by several powers of ten](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/frequency_domain_analysis_leakage.svg)

The two nearest bars reach 10.6 and 9.7 instead of 25. Six percent of the power lies more than three bars away. That may sound harmless. But next to a strong cycle a weak one can drown in it. And a trend is, for this method, the visible part of an extremely slow wave that is cut off in the middle, so its power leaks over all low frequencies. Remove a trend before you calculate a periodogram.

The reason for leakage is the jump. The method treats the record as if it repeated itself, and after 10.5 cycles the end does not fit the beginning. A *taper* (or window) multiplies the series by a bell-shaped curve that goes smoothly to zero at both ends. In the example the power more than three bars away falls from 6% to 0.06%. In exchange, each peak becomes wider, and two close frequencies are harder to separate. Adding zeros at the end of the record, which many programs offer, only draws the same curve with more points. It adds no information.

## Aliasing: when measurements are too rare

The fastest wave that can be seen has a period of two measurements, one up and one down. This is the *Nyquist frequency* $f=\frac12$ per measurement. What happens to a faster wave? It does not disappear. It pretends to be a slower one. For whole $t$

$$
\cos\bigl(2\pi(1-f)t\bigr)=\cos(2\pi t-2\pi ft)=\cos(2\pi ft),
$$

so the frequencies $f$ and $1-f$ give identical data, and so do $1+f$, $2-f$ and so on.

The main tide of the sea has a period of 12.42 hours. Somebody measures the water level every day at noon. The tide makes $24/12.42=1.932$ cycles per day, and in the data it appears as $2-1.932=0.068$ cycles per day, a slow wave with a period of 14.8 days.

![A fast tide measured once a day: the 17 points lie exactly on a slow wave with a period of 14.8 days](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/frequency_domain_analysis_aliasing.svg)

Nothing in the seventeen points reveals the mistake, and no later analysis of equally spaced values can repair it. One has to know that faster cycles exist, and measure more often. Measuring once a day at a *random* hour also works, as the notebook shows, because then no slow wave fits all the points. If only one value per day may be stored, store a daily mean instead of a snapshot, since averaging removes most of the fast wave before it can be folded down. [Lesson 6](https://github.com/djeada/Statistics-Notes/blob/main/course/06-time-aggregation-and-sampling-frequency/theory.md) of the course works with such data.

## Two series

If two series are given, one can ask at which frequencies they move together. The *coherence* is the squared correlation of their waves at one frequency, between 0 and 1. It has a trap. In a raw periodogram each frequency has one wave per series, and a correlation calculated from a single pair is always 1. Only after averaging over neighbours or pieces does the coherence say anything. And high coherence at the yearly frequency is what any two things have that depend on the seasons. As with every correlation, it does not show which one moves the other.

## Questions

**1.** A series of 480 monthly values has a strong yearly season. At which $k$ do you expect the peak? The periodogram also shows clear peaks at $k=80$ and $k=120$. Are there additional cycles of 6 and 4 months?

<details>
<summary>Answer</summary>

The yearly frequency is $1/12$ per month, so $k=480/12=40$. The other peaks have the periods $480/80=6$ and $480/120=4$ months. They are multiples of the yearly frequency, so-called *harmonics*. A yearly pattern that is not a pure wave, for example a sharp peak in December, needs them to describe its shape. They repeat every year together with the main wave. There is one cycle with a more complicated form.

</details>

**2.** The heating of a room switches on every 50 minutes. The temperature is recorded once per hour. Which period will the periodogram show?

<details>
<summary>Answer</summary>

The heating makes $60/50=1.2$ cycles per hour. That is above the limit of 0.5, and it appears at $1.2-1=0.2$ cycles per hour, a period of 5 hours. An engineer who looks for something that happens every five hours will not find it.

</details>

**3.** The garden centre continues for 32 quarters with the same yearly wave ($a=0.75$, $b=3.75$) and the same kind of noise. What happens to the peak of the periodogram and to the other values?

<details>
<summary>Answer</summary>

For a wave with fixed size, $I=\frac n4(a^2+b^2)$ grows with $n$, from 29.25 to 117. The values that come from the noise stay at $\sigma_w^2$ on average, with the same scatter. So the peak rises out of an unchanged background. This is why the raw periodogram is good at finding exact cycles, although it is a poor estimate of a smooth spectrum.

</details>

**4.** An analyst takes first differences of a noisy yearly series "to be safe", and then reports that most of the variation is in cycles of two to three years. What would you ask?

<details>
<summary>Answer</summary>

Whether the original series shows it, too. Differencing multiplies the spectrum by $4\sin^2(\pi f)$, which is 4 at a period of two years and 3 at three years, but only 0.38 at ten years. Even pure white noise, which has no preferred frequency, comes out with a spectrum that rises towards the shortest periods. The result may be the filter and not the data.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/frequency_and_volatility.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/frequency_domain_analysis.ipynb).
