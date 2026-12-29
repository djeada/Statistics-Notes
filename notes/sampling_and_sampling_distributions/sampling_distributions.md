# Sampling Distributions

Five people work in a small office. You want to know how long they travel to work on average, but you only have time to ask two of them. You ask, you calculate the mean of the two answers, and you get a number. How far from the truth might it be?

The answer cannot be found in the number itself. It lies in all the other numbers you could have got, had you happened to ask two other people. The list of these possible results, with their probabilities, is the *sampling distribution* of the mean. Nearly everything in statistical inference, from standard errors to p-values, is a statement about such a distribution. Usually it has to be imagined. For five people we can write it down.

## Every possible sample

The five travel times are made up: 10, 15, 20, 25 and 80 minutes. Four people live nearby and one comes from far away. The mean of all five is $\mu=30$. This is the *parameter*, a fixed number that you would like to know.

Two people can be chosen from five in ten ways, and a fair draw gives each of the ten pairs the same probability, 1/10. Here they are, each with its mean.

![The ten possible pairs of travel times with their means, and below them the ten means piled up in two groups, one between 12.5 and 22.5 and one between 45 and 52.5](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/sampling_distributions_all_samples.svg)

The bottom row is the sampling distribution of the mean for samples of two. The value 17.5 appears twice, because 10 and 25 have the same mean as 15 and 20, so it has probability 2/10. The other eight values have probability 1/10 each.

Two things can be read off. The first is the center. The ten means add up to 300, so their average is exactly 30, the mean of the whole office. A statistic whose sampling distribution has its average at the parameter is called *unbiased*. The second is that no single sample gives anything near 30. If the person from far away is in the sample, the mean is at least 45, and otherwise it is at most 22.5. Unbiased means right on average over all samples. It does not mean that your sample is right, or even close.

How far off is a typical sample? Take the standard deviation of the ten means around their average:

$$
\sqrt{\frac{(12.5-30)^2+(15-30)^2+\cdots+(52.5-30)^2}{10}}=\sqrt{243.75}=15.6 \text{ minutes}.
$$

The standard deviation of a sampling distribution has a name of its own, the *standard error*. It measures how much a statistic varies from sample to sample. The travel times themselves have the standard deviation 25.5 minutes, so a mean of two varies less than a single person does.

## Three distributions that are easily confused

There are now three collections of numbers in play, and most misunderstandings come from mixing them up.

The *population* is the five travel times. It is fixed. The *sample* is the two times you wrote down, and its histogram, if you drew one, would imitate the population. The *sampling distribution* is the collection of the ten means. It does not consist of travel times at all, but of values of a statistic, and nobody ever observes more than one of them.

To keep them apart in formulas, one writes $\bar X$ for the mean as a random variable, before the draw, and $\bar x$ for the number that came out. If you happened to ask the first two people, then $\bar x=12.5$, and nothing about that is random any more. The standard error belongs to $\bar X$. It describes the procedure that produced your number.

## Larger samples

With three people there are again ten possible samples, with four people five, and with all five just one.

![Sampling distributions of the mean for samples of one to four people, which draw together around 30 as the sample grows](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/sampling_distributions_sample_size.svg)

A few lines of Python list them all.

```python
from itertools import combinations
from statistics import fmean, pstdev

minutes = [10, 15, 20, 25, 80]
for n in range(1, 6):
    means = [fmean(sample) for sample in combinations(minutes, n)]
    print(n, f"{len(means):3d} {fmean(means):6.2f} {pstdev(means):6.2f}")
```

```text
1   5  30.00  25.50
2  10  30.00  15.61
3  10  30.00  10.41
4   5  30.00   6.37
5   1  30.00   0.00
```

The columns are the sample size, the number of samples, the average of the means and their standard deviation. The center stays at 30 for every sample size. What a larger sample improves is the spread. Its shape changes as well: with one or two people most means are too small, with four people most are slightly too large.

## The way of drawing is part of the distribution

Suppose the two people are drawn one after the other, and the first may be drawn again. This is called sampling *with replacement*. Now there are $5\cdot5=25$ equally likely ordered pairs, among them (10, 10) and (80, 80). The means range from 10 to 80 instead of from 12.5 to 52.5. Their average is still 30, but their standard deviation is 18.0 instead of 15.6.

So "the mean of two travel times" has no sampling distribution as long as we do not say how the two were chosen. Without replacement, someone who has been drawn cannot be drawn twice. After 80 has come up, only small values are left, and the second value partly makes up for the first. This is why the spread is smaller.

Real surveys have many more such details. A survey may draw whole households or school classes, and people who live together resemble each other. Then the mean varies more than the number of answers suggests. The note on the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) derives the formulas for all three cases. And if the person from far away never answers the phone, she is missing from every sample. The possible means then center on 17.5, not on 30, and asking more people does not repair it. That is a [bias of the sampling](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/introduction_to_statistics.md), and no calculation with the sample reveals it.

## Every statistic has its own

Nothing obliges us to calculate the mean. From the same ten samples of three people we can take the median or the largest value instead.

![Sampling distributions of the mean, the median and the largest value of three people, each compared with the value for the whole office](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/sampling_distributions_three_statistics.svg)

The mean of three lies between 15 and 41.7, around the true mean 30, with a standard error of 10.4. The median only takes the values 15, 20 and 25, with probabilities 0.3, 0.4 and 0.3. It centers on 20, the median of the whole office, and its standard error is 3.9. It varies so little because the extreme value 80 can never be the middle one of three.

The largest value behaves differently again. It equals 80 whenever the person from far away is in the sample, which happens in 6 of 10 cases, and otherwise it is 20 or 25. Its average is

$$
\frac{1\cdot20+3\cdot25+6\cdot80}{10}=57.5 ,
$$

far below the true maximum 80. The largest value of a sample is a *biased* estimate of the largest value in the population, and it is clear why: it can be too small but never too large.

Whether one should then prefer the median to the mean is a different question. They estimate different things. How to weigh bias against spread is the subject of the note on [point estimation](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md).

## When the list is too long: derive it

From 500 people one can draw 20 in more than $10^{35}$ ways. Lists are for tiny populations only. Often, however, the sampling distribution can be calculated from a model of how the data arise.

A bus leaves every $\theta$ minutes, but there is no timetable. You come to the stop at random moments and write down how long you wait. If the buses are punctual, each waiting time is [uniformly distributed](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/uniform_distribution.md) between 0 and $\theta$. After $n$ waits, the longest one, $M$, is a natural guess for $\theta$. What is its distribution?

The longest wait is at most $m$ exactly when every single wait is at most $m$. For one wait this has probability $m/\theta$, and for $n$ independent waits the probabilities multiply:

$$
P(M\leq m)=\left(\frac m\theta\right)^n,\qquad 0\leq m\leq\theta .
$$

That is the whole sampling distribution, in one line. Its derivative is the density $nm^{n-1}/\theta^n$, and the average follows from it:

$$
E[M]=\int_0^\theta m\cdot\frac{nm^{n-1}}{\theta^n}\thinspace dm=\frac{n}{n+1}\theta .
$$

Take $\theta=15$ minutes and $n=8$ waits. The longest wait is on average $\frac89\cdot15=13.3$ minutes. Again the maximum is too small on average, but this time we know by how much, and we can repair it: $\frac{n+1}{n}M$ is unbiased.

![Simulated distributions of the mean and of the longest of eight waiting times; the mean forms a bell around 7.5 minutes, the longest wait piles up against 15 minutes](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/sampling_distributions_longest_wait.svg)

The histograms come from 20,000 simulated series of eight waits, the orange line from the formula. The mean of the eight waits forms a symmetric bell around 7.5 minutes. The longest wait leans against the wall at 15.

This shape does not go away with more data. Look at the gap between $\theta$ and the longest wait, measured in units of $\theta/n$. For $x\geq0$ and $n\geq x$,

$$
P\left(\frac{n(\theta-M)}{\theta}>x\right)=P\left(M<\theta\left(1-\frac xn\right)\right)=\left(1-\frac xn\right)^n\longrightarrow e^{-x} .
$$

So the gap approaches an exponential distribution and never becomes normal. It also shrinks like $1/n$, much faster than the $1/\sqrt n$ of a mean. The [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md), which promises bell curves, is about means and sums. A large sample does not make every statistic normal.

For data from a normal distribution a few more sampling distributions can be derived exactly. They are so useful that they have names: [chi-square](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/chi_square_distribution.md) for the sample variance, [Student's t](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) for the mean divided by its estimated standard error, and [F](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/f_distribution.md) for the ratio of two variances.

## When nobody can derive it: simulate it

The third way always works, provided that we can write down how the data arise. Let the computer draw a sample, calculate the statistic, and repeat this many times. The histogram of the results approximates the sampling distribution.

Two numbers must then be kept apart, the sample size $n$ and the number of repetitions, which we call $B$. The figure draws from our office, with replacement.

![Top row: with samples of two, more repetitions bring the bars closer to the exact probabilities but the shape with three separate groups remains. Bottom row: with samples of 5, 20 and 80 the shape itself turns into a narrow bell](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/sampling_and_sampling_distributions/sampling_distributions_repetitions.svg)

In the top row $n$ is always 2, and the black marks show the exact probabilities from the list of 25 pairs. With 50 repetitions the bars are rough, with 50,000 they fit the marks. The shape stays what it is, two groups and a lone bar at 80. More repetitions give a sharper picture of the same thing. In the bottom row the number of repetitions is fixed and the samples grow. Now the thing itself changes, and it turns into a bell.

How sharp is the picture? If a result has probability $q$, its share among $B$ simulated samples has the standard error $\sqrt{q(1-q)/B}$. For $q=0.5$ and $B=1000$ this is 0.016. A simulated 50% can easily come out as 49% or 52%, and further digits mean nothing.

Repetitions cannot repair a wrong model either. If the real survey drew households but the program draws single people, it will determine the wrong standard error with great precision.

## What it is good for

A sampling distribution lets us examine a method before we trust it. Here is a small example with an unpleasant result. The usual 95% interval for a proportion is

$$
\hat p\pm1.96\sqrt{\frac{\hat p(1-\hat p)}{n}} .
$$

Does it contain the true $p$ in 95% of all samples? Toss a fair coin twice, so that $p=0.5$ and $n=2$, and list the four equally likely samples. Tails twice gives $\hat p=0$, and the interval shrinks to the single point 0. Heads twice gives the single point 1. Neither contains 0.5. The two mixed samples give $\hat p=0.5$, and their intervals do. So the "95% interval" is right in 50% of the cases. The formula borrows the normal curve, and with two tosses there is nothing normal about $\hat p$. The note on [confidence intervals](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) shows better ones.

In practice we have one sample and know neither the population nor $\theta$. The standard error must then be estimated from the sample itself, either with a formula or by drawing new samples from the sample we have, which is the idea of the [bootstrap](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/resampling.md). Both have the same limit. If you asked the people with 15, 20 and 25 minutes, your three answers lie close together, and any formula will report a small error. Nothing in the data hints at the fourth neighbor and the person from far away. Four of the ten samples of three are of this kind.

For practice with a larger data set there is [lesson 16 of the applied course](https://github.com/djeada/Statistics-Notes/blob/main/course/16-sampling-distributions-and-the-clt/theory.md).

## Questions

**1.** You ask two of the five people and write down the *smaller* of the two travel times. What is its sampling distribution? Is it unbiased for the shortest travel time in the office?

<details>
<summary>Answer</summary>

The person with 10 minutes is in four of the ten pairs, and then the minimum is 10. Without her, 15 is the minimum in three pairs, 20 in two and 25 in one. The average is $(4\cdot10+3\cdot15+2\cdot20+1\cdot25)/10=15$. The shortest time is 10, so the bias is $+5$ minutes. A minimum can only miss in one direction, just like a maximum.

</details>

**2.** A colleague draws samples of two from the office and complains that the histogram of the means is not bell-shaped. "I will run it again with a million samples, then the central limit theorem will take effect." What do you tell him?

<details>
<summary>Answer</summary>

A million repetitions will show the two groups and the lone bar at 80 even more clearly, because that is the exact distribution for $n=2$. The bell comes from larger samples, not from more of them. He should raise $n$ to 20 or more and can leave the number of repetitions alone.

</details>

**3.** At the bus stop your longest wait out of eight was 12.6 minutes. Give an unbiased estimate of $\theta$. Then judge whether the buses might leave every 15 minutes, or every 20.

<details>
<summary>Answer</summary>

The unbiased estimate is $\frac98\cdot12.6=14.2$ minutes. If $\theta=15$, eight waits all stay below 12.6 minutes with probability $(12.6/15)^8=0.25$, which is nothing unusual. If $\theta=20$, the probability is $(12.6/20)^8=0.025$. A bus every 20 minutes fits these waits badly.

</details>

**4.** The median of three people varies far less than their mean: its standard error is 3.9 minutes instead of 10.4. Is it the better number to report?

<details>
<summary>Answer</summary>

It depends on what is asked. The median of three is a good estimate of the median, 20 minutes, which describes a typical person. If you want to know the total travel time of the office, you need the mean, because $5\cdot30=150$ minutes is the total and $5\cdot20=100$ is not. A small standard error around the wrong quantity is of no use. With the mean one has to accept the large standard error of 10.4 minutes or ask more people.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/sampling_and_sampling_distributions/sampling_distributions.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/sampling_distributions.ipynb).
