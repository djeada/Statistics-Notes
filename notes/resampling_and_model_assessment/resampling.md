# Resampling

A bicycle shop wants to tell its customers how long a repair takes. Here are the last twelve, in days (made up):

$$
1,\quad 2,\quad 2,\quad 3,\quad 3,\quad 4,\quad 5,\quad 6,\quad 8,\quad 11,\quad 17,\quad 34
$$

The mean is 8 days and the median 4.5. How far could these be from what the shop would find over many years? For the mean there is a formula, the estimated [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) $s/\sqrt n=9.37/\sqrt{12}=2.71$ days. For the median there is none that one could write on a napkin, and there is none for most other things one might calculate.

If we could collect twelve new repairs again and again, we would not need a formula. We would calculate the median each time and look at how much it moves. We cannot do that. But we can do something surprisingly close, with nothing but the twelve numbers and a computer. This note explains the trick, called the *bootstrap*, where it breaks, and its two relatives, the permutation test and the jackknife.

## Let the sample play the population

If the population were known, we could simulate. Let the computer draw a thousand samples of 30 from a normal distribution with standard deviation 15, take the mean of each, and the thousand means will have a standard deviation close to $15/\sqrt{30}=2.74$. Drawing from a known distribution to see how a statistic behaves is called the *Monte Carlo method*.

Here the population is unknown. The best picture we have of it is the sample. So let the sample play its part: a population in which one twelfth of all repairs take 1 day, two twelfths take 2 days, and so on. From this stand-in we draw twelve repairs *with replacement*. Such a *resample* might contain the 34 twice and the 8 not at all. (Without replacement we would just get our twelve numbers back in another order.) We calculate the statistic, and repeat.

Whether this makes sense can be checked by hand with three numbers, 1, 2 and 6. Their mean is 3. There are $3^3=27$ equally likely resamples, and we can list the means of all of them:

| resample, in any order | how many | mean |
|---|--:|--:|
| 1, 1, 1 | 1 | 1 |
| 1, 1, 2 | 3 | 1.33 |
| 1, 2, 2 | 3 | 1.67 |
| 2, 2, 2 | 1 | 2 |
| 1, 1, 6 | 3 | 2.67 |
| 1, 2, 6 | 6 | 3 |
| 2, 2, 6 | 3 | 3.33 |
| 1, 6, 6 | 3 | 4.33 |
| 2, 6, 6 | 3 | 4.67 |
| 6, 6, 6 | 1 | 6 |

The 27 means have the mean 3, as they should, and the variance 1.56. A formula predicts this. The variance of the stand-in population is $\frac13\sum(x_i-\bar x)^2=\frac{4+1+9}3=4.67$, and the mean of $n$ independent draws has the variance of the population divided by $n$, here $4.67/3=1.56$. In general the bootstrap standard error of a mean is

$$
\sqrt{\frac1n\cdot\frac1n\sum(x_i-\bar x)^2}=\sqrt{\frac{n-1}{n}}\cdot\frac{s}{\sqrt n} .
$$

So for the mean the bootstrap finds nothing new. It repeats the familiar formula, a little too small, because the stand-in population divides by $n$. For the twelve repairs that is $0.957\cdot2.71=2.59$. This is reassuring, and it tells us what to expect of the method where no formula exists.

## The median

Twelve numbers have $12^{12}$ resamples, about nine million million, so we draw 100,000 of them at random.

![Histograms of the mean and the median of 100,000 resamples: the mean gives a smooth, right-skewed hill around 8, the median a comb of separate values between 2 and 11](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/resampling_distributions.svg)

The means scatter with a standard deviation of 2.6, as calculated. The medians scatter with 1.9 days, and this is the answer we were looking for: the median is 4.5 days with a standard error of about 1.9.

The right panel also shows a weakness. A resampled median can only be one of the twelve numbers or halfway between two of them, so the distribution is a comb. For the median the bootstrap works, but it needs more data than for the mean before the comb becomes a good likeness of the truth.

Two different numbers are at work here. The number of resamples $B$ decides how well the computer reads off the bootstrap distribution. The sample size $n$ decides how good that distribution is. With $B=1000$ the standard error of the mean still wobbles by 0.06 days between runs, with $B=10{,}000$ by 0.02. A larger $B$ costs only computing time, so take 10,000 or more. But no $B$ makes the standard error of 2.6 days smaller. Only more bicycles do that.

## From scatter to interval

A [95% confidence interval](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) comes from a procedure that catches the true value in 95% of all samples. There are several ways to get one from the resamples. Write $\theta$ for the true value, $\hat\theta$ for the estimate and $\hat\theta^\ast$ for the estimate from a resample.

The *percentile interval* takes the middle 95% of the $\hat\theta^\ast$. For the mean repair time this gives 3.8 to 13.8 days, for the median 2.5 to 9.5. It is the simplest, and it respects the limits of the quantity: no resample has a negative repair time.

The *basic interval* follows the logic of the bootstrap more literally. The error $\hat\theta-\theta$ is unknown, and we imitate it by $\hat\theta^\ast-\hat\theta$. Let $q_1$ and $q_2$ be the 2.5% and 97.5% quantiles of $\hat\theta^\ast$. Then the imitated error lies between $q_1-\hat\theta$ and $q_2-\hat\theta$ in 95% of the cases. If the real one does too, then

$$
q_1-\hat\theta\leq\hat\theta-\theta\leq q_2-\hat\theta
\qquad\text{or}\qquad
2\hat\theta-q_2\leq\theta\leq2\hat\theta-q_1 .
$$

The interval is reflected. If the resamples often come out far too high, then our estimate may be far too high as well, and the truth lies lower. For the mean we get 2.2 to 12.2. For the median we get $9-9.5=-0.5$ to $9-2.5=6.5$. A repair of minus half a day shows that the imitation cannot be taken so literally: the size of the error depends on the true value, and the basic interval ignores that.

Which one is right? The percentile interval is right if there is *some* scale, for example a logarithmic one, on which $\hat\theta$ scatters symmetrically around $\theta$. We need not know the scale, since quantiles move along with any increasing transformation. Often there is no such scale, and the *BCa interval* (bias-corrected and accelerated) corrects for two departures from it. It is still a percentile interval but takes other percentages than 2.5 and 97.5:

$$
p_{1,2}=\Phi\left(z_0+\frac{z_0\mp1.96}{1-a(z_0\mp1.96)}\right) .
$$

Here $\Phi$ is the normal distribution function. The number $z_0$ corrects for bias. Of our resampled means 53.8% lie below 8 (ties count half) and not 50%, and $z_0=\Phi^{-1}(0.538)=0.096$. The number $a$ corrects for a standard error that changes with the true value. It is calculated from the skewness, for a mean as

$$
a=\frac{\sum(x_i-\bar x)^3}{6\left(\sum(x_i-\bar x)^2\right)^{3/2}}=\frac{17208}{6\cdot966^{3/2}}=0.0955 .
$$

This gives $p_1=0.069$ and $p_2=0.996$, and these quantiles of the resamples are 4.5 and 16.2. With $z_0=a=0$ we would be back at the percentile interval.

The fourth way is the *bootstrap-t*. It resamples the ratio $t=(\hat\theta^\ast-\hat\theta)/SE^\ast$, where every resample brings its own standard error, and uses the quantiles of this ratio in place of those from the [t table](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md).

![Five 95% intervals for the mean: t from 2.0 to 14.0, percentile 3.8 to 13.8, basic 2.2 to 12.2, BCa 4.5 to 16.2, bootstrap-t 3.8 to about 24](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/resampling_intervals.svg)

Five intervals from the same data, with upper ends from 12 to 24 days. To see which method deserves trust, we need populations whose mean we know. We drew 6,000 samples from each of three and counted how often the intervals contained the true mean. Each percentage is uncertain by about half a point.

| population and sample size | t | percentile | basic | BCa | bootstrap-t |
|---|--:|--:|--:|--:|--:|
| exponential, $n=12$ | 91% | 88% | 85% | 89% | 94% |
| exponential, $n=50$ | 94% | 93% | 92% | 93% | 95% |
| normal, $n=12$ | 95% | 91% | 91% | 91% | 95% |

With twelve observations the popular bootstrap intervals are too short, even for normal data, where the old t interval is exact. We know the reasons. The spread is too small by the factor $\sqrt{11/12}$, and the percentiles correspond to 1.96 standard errors where the t distribution demands 2.20. Together the percentile interval is about 15% too short. The bootstrap is no cure for small samples. With 50 observations the differences are small.

For a mean, the bootstrap-t is the best of the five here, and it pays with very long intervals when the data have a long tail. That is honest. Twelve repairs with a 34 among them do not say much about the upper limit of the mean. For most other statistics use BCa, and the percentile interval if BCa cannot be calculated.

## Where the bootstrap fails

*The sample is not a good stand-in.* If the shop writes down only the repairs that customers complained about, the bootstrap reproduces this [bias](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/introduction_to_statistics.md) faithfully. It measures how much the estimate would vary and never whether it is centred on the right thing.

*Extremes.* A bus runs every $\theta$ minutes. Fifty passengers arrive at random moments, so their waiting times are spread evenly between 0 and $\theta$, and the longest wait of the fifty is an estimate of $\theta$. In a simulation with $\theta=10$ it was 9.81 minutes. The true $\theta$ is always longer than the longest wait. No resample can contain a longer wait than the sample does, so every percentile interval ends at 9.81 or before and misses the truth in 100% of the cases.

![Left: the distance between the longest wait and the end of the interval falls off smoothly in repeated samples. Right: in 64% of the resamples the imitated distance is exactly zero](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/resampling_maximum.svg)

The resample misses the longest wait with probability $(1-\frac1{50})^{50}=0.364$. In the other 64% the imitated error is exactly zero. For larger $n$ this share tends to $1-e^{-1}=0.632$ and does not go away. Here the exact calculation is easy. All fifty waits are shorter than $c\theta$ with probability $c^{50}$, which is 5% for $c=0.05^{1/50}=0.942$. So with 95% confidence $\theta$ lies between 9.81 and $9.81/0.942=10.41$.

Similar trouble arises for extreme quantiles, for quantities at the edge of their range, and for the mean of distributions with so heavy a tail that the variance is infinite.

*Dependent data.* Drawing single values tears apart what belongs together. We simulated series of 100 values in which each value carries over 70% of the one before, an [AR(1) process](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) with $\phi_1=0.7$. The true standard error of their mean is 0.33. The ordinary bootstrap reports 0.14 on average, and an interval of 1.96 such standard errors contains the true mean in only 57% of the series. If one resamples blocks of ten neighbouring values instead of single ones, the standard error becomes 0.26 and the coverage 85%. That is better but not good, because the dependence is still cut at the edges of the blocks. Longer blocks cut less but leave fewer blocks to draw from.

The rule behind this is to *resample what was sampled independently*. If ten patients were measured twenty times each, draw patients and take all twenty measurements of each patient you draw. Drawing from the 200 measurements would pretend that there were 200 patients.

## Regression: which part was random?

For a slope there are three ways to resample, and they imitate different experiments. The model is $y_i=\beta_0+\beta_1x_i+$ noise, as in [simple linear regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md).

*Resampling residuals* keeps the $x_i$, draws from the residuals $e_i$ and adds them to the fitted line. This assumes that every point has the same kind of noise. *Resampling cases* draws whole pairs $(x_i,y_i)$, as if the $x_i$ too were found by chance. A point keeps its own noise, so nothing is assumed about it. The *wild bootstrap* leaves each residual at its place and only flips its sign at random. It also allows unequal noise and keeps the $x_i$.

We compared them on 2,000 simulated data sets of 50 points with slope 2, once with equal noise and once with noise proportional to $x$. The table gives the true standard error of the slope, and the average of what each method reports.

| | true | formula for equal noise | residuals | cases | wild |
|---|--:|--:|--:|--:|--:|
| equal noise | 0.049 | 0.049 | 0.048 | 0.048 | 0.047 |
| noise grows with $x$ | 0.096 | 0.069 | 0.068 | 0.090 | 0.089 |

When the noise is equal, all agree. When it is not, the residual bootstrap makes exactly the mistake of the formula, because it makes the same assumption. Resampling does not remove assumptions. It moves them into the choice of what to draw.

## Permutation tests

Now a different question. The twelve bicycles were repaired by two mechanics, and lots were drawn to decide who got which. Ann's six took 1, 2, 2, 3, 4 and 6 days, Ben's 3, 5, 8, 11, 17 and 34. The means are 3 and 13. Is Ben slower, or did he get the hard cases by bad luck?

Suppose it makes no difference who does the work. This is the null hypothesis. Then each bicycle would have taken the same number of days with the other mechanic, and only the names on the slips are random. We can go through all $\binom{12}{6}=924$ ways to give six bicycles to Ann, and calculate Ben's mean minus Ann's for each.

![Histogram of the 924 differences with two humps near minus 5 and plus 5; 18 divisions reach 10 days or more in either direction](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/resampling_and_model_assessment/resampling_permutation.svg)

In 18 of the 924 divisions the difference is 10 days or more in one direction or the other. So the [p-value](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md) is $18/924=0.019$. If the mechanics were equally fast, the lots would produce such a difference in 2% of the cases.

The histogram has two humps because of the 34: whoever gets that bicycle nearly always has the larger mean. No normal curve looks like this. Welch's t test, which relies on one, gives 0.085 for the same data. Here the permutation test is the one whose assumption we can check, because the assumption is the drawing of lots. That does not mean that one may run both and quote the smaller number.

When there are too many divisions, draw some at random. If $b$ of $B$ random divisions are at least as extreme as the data, report $(b+1)/(B+1)$. The actual division is one of the possible ones, so it is counted too, and the p-value can never be zero.

Bootstrap and permutation answer different questions. The bootstrap draws with replacement and asks how uncertain an estimate is. The permutation test shuffles without replacement and asks what would happen if there were no effect. The shuffling must match the design. If each bicycle had been repaired once by each mechanic, only the two names within a pair may be swapped. If the customers had chosen the mechanic, a small p-value would show that names and times are connected, but not that Ben is the cause. And the hypothesis says that nothing at all depends on the name. If Ben were as fast on average but less regular, the test could reject for that reason, above all when the groups differ in size.

## The jackknife

Before there were fast computers one could still leave out one value at a time. This is the *jackknife*, and it needs only $n$ calculations. Let $\hat\theta_{(i)}$ be the estimate without the $i$-th value. For the mean,

$$
\bar x_{(i)}-\bar x=\frac{n\bar x-x_i}{n-1}-\bar x=\frac{\bar x-x_i}{n-1} .
$$

These differences are tiny, since two such samples share almost all their data. Their squares add up to $\sum(x_i-\bar x)^2/(n-1)^2$. We know that the answer should be $s^2/n=\sum(x_i-\bar x)^2/(n(n-1))$, so we multiply by $(n-1)/n$, and use the same factor for every other statistic:

$$
SE_{jack}=\sqrt{\frac{n-1}{n}\sum\left(\hat\theta_{(i)}-\bar\theta\right)^2} ,
$$

where $\bar\theta$ is the average of the $\hat\theta_{(i)}$.

The jackknife can also estimate a bias, by $(n-1)(\bar\theta-\hat\theta)$. Take the variance divided by $n$, which is 80.5 for the repairs. The average of the twelve variances with one bicycle left out is 79.83. The estimated bias is $11\cdot(79.83-80.5)=-7.3$, and the corrected variance $80.5+7.3=87.8$ is exactly $s^2$. The jackknife has discovered the $n-1$ on its own.

It works for smooth statistics and fails for the median. Leaving out one of the six smaller values gives a median of 5, leaving out one of the six larger ones gives 4. From these two numbers it calculates a standard error of 1.66 against 1.9 from the bootstrap, and more data do not repair this. Today the jackknife is used mostly inside other methods. The $a$ of the BCa interval is calculated from the $\hat\theta_{(i)}$, and leaving out one point at a time returns in [cross-validation](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md).

## In Python

```python
import numpy as np
from scipy import stats

ann = np.array([1, 2, 2, 3, 4, 6])
ben = np.array([3, 5, 8, 11, 17, 34])
days = np.concatenate([ann, ben])

for statistic, method in ((np.median, "percentile"), (np.mean, "percentile"), (np.mean, "BCa")):
    result = stats.bootstrap((days,), statistic, n_resamples=50_000, method=method, rng=np.random.default_rng(1))
    low, high = result.confidence_interval
    print(f"{statistic.__name__:6s} {method:10s} SE {result.standard_error:.1f}, interval {low:.1f} to {high:.1f}")


def difference(x, y, axis):
    return np.mean(y, axis=axis) - np.mean(x, axis=axis)


test = stats.permutation_test((ann, ben), difference, n_resamples=np.inf)
print("permutation test: difference", test.statistic, " p-value", test.pvalue.round(4))
```

```text
median percentile SE 1.9, interval 2.5 to 9.5
mean   percentile SE 2.6, interval 3.8 to 13.8
mean   BCa        SE 2.6, interval 4.5 to 16.2
permutation test: difference 10.0  p-value 0.0195
```

The course has two lessons that carry this out in a spreadsheet, on [bootstrapping](https://github.com/djeada/Statistics-Notes/blob/main/course/17-bootstrapping-and-confidence-intervals/theory.md) and on [permutation tests](https://github.com/djeada/Statistics-Notes/blob/main/course/18-permutation-tests/theory.md).

## Questions

**1.** How many of the twelve bicycles does a resample contain on average, counting each only once?

<details>
<summary>Answer</summary>

A given bicycle is missed by one draw with probability $11/12$ and by all twelve with probability $(11/12)^{12}=0.352$. So on average $12\cdot0.648=7.8$ different bicycles appear. For large $n$ the share tends to $1-e^{-1}=0.632$. The cases that were not drawn can serve as test data, an idea that random forests use under the name "out of bag".

</details>

**2.** What would the bootstrap give if a resample had 48 draws instead of 12?

<details>
<summary>Answer</summary>

A standard error half as large, because it would imitate samples of 48. The size of the resample has to equal the size of the sample whose uncertainty we want to know. (One can turn this round and use resamples of 48 to plan a larger study.)

</details>

**3.** Two groups of three are compared with a permutation test, two-sided. Can the result be significant at the 5% level?

<details>
<summary>Answer</summary>

No. There are $\binom63=20$ divisions, and for each one the mirrored division is as extreme. So the smallest possible p-value is $2/20=0.10$. With two groups of four it is $2/70=0.029$. The number of divisions has to be considered before the experiment.

</details>

**4.** The shop charges by the logarithm of the days. Is the percentile interval for the median of the logarithms simply the logarithm of the interval 2.5 to 9.5? Is the same true of the basic interval?

<details>
<summary>Answer</summary>

For the percentile interval yes, apart from the small detail that a median of an even number of values is an average of two. The logarithm keeps the order, so it moves the quantiles along. For the basic interval no. It subtracts, and $2\log\hat\theta-\log q$ is not $\log(2\hat\theta-q)$. On the logarithmic scale the basic interval for the median would run from $4.5^2/9.5=2.1$ to $4.5^2/2.5=8.1$ days, without any negative time.

</details>

**5.** In 10,000 random divisions none was as extreme as the data. What do you report?

<details>
<summary>Answer</summary>

$p=1/10001$, or "p below 0.0001 or so". Zero would claim that the result is impossible under the null hypothesis, although the actual division is possible. If the exact size of such a small p-value matters, more divisions are needed.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/resampling_and_model_assessment/resampling.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/resampling_and_model_assessment/resampling.ipynb).
