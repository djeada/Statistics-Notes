# Sampling Distributions: Exercises

These problems belong to the note [Sampling Distributions](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/sampling_distributions.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/sampling_distributions.ipynb).

## 1. A majority among five friends

In a town 40% of the people are in favor of a new bridge. You ask five of them at random. What is the sampling distribution of the number in favor? How often does your little poll show a majority for the bridge? For 101 people this happens with probability 0.02. What has changed?

<details>
<summary>Solution</summary>

The number of supporters is binomial with $n=5$ and $p=0.4$:

| In favor | 0 | 1 | 2 | 3 | 4 | 5 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Probability | 0.078 | 0.259 | 0.346 | 0.230 | 0.077 | 0.010 |

Three or more have the probability $0.230+0.077+0.010=0.317$. Nearly one of three such polls gets the majority wrong, without any mistake by the person who asks.

The town is the same in both cases, and both polls are right on average. What changed is the spread. The standard error of the share is $\sqrt{0.4\cdot0.6/5}=0.22$ for five people and 0.049 for 101. The distance of 0.10 between the truth and a majority is less than half a standard error in the first case and two in the second.

</details>

## 2. Which spread is which?

The waiting times at a clinic are strongly skewed, with mean 20 and standard deviation 15 minutes. A student has three histograms on her desk and has forgotten to label them. One shows all 9,000 waiting times of last year, one shows a random sample of 200 of them, and one shows the means of 1,000 such samples. Their standard deviations are 14.2, 1.1 and 15.0. Which is which, and which of them look skewed?

<details>
<summary>Solution</summary>

The means must have the standard deviation $15/\sqrt{200}=1.06$, so 1.1 belongs to them. The value 15.0 is that of the population. The sample of 200 imitates the population and has nearly the same spread, 14.2.

The population and the sample are skewed, with a long tail to the right. The histogram of the means is nearly symmetric. A larger sample would make the first two histograms even more alike, and it would not make either of them narrower. Only the histogram of the means would shrink.

</details>

## 3. Three tickets

A box contains three tickets with the numbers 1, 2 and 3. You draw one, put it back, and draw again. Write down all possible samples and find the sampling distribution of the sample variance $S^2$ (with the divisor $n-1=1$). Is it unbiased for $\sigma^2$? Is $S$ unbiased for $\sigma$?

<details>
<summary>Solution</summary>

There are nine equally likely pairs. For two numbers $S^2$ is half their squared difference.

| Pairs | $S^2$ | Probability |
| --- | ---: | ---: |
| (1,1), (2,2), (3,3) | 0 | 3/9 |
| (1,2), (2,1), (2,3), (3,2) | 0.5 | 4/9 |
| (1,3), (3,1) | 2 | 2/9 |

The average is $(4\cdot0.5+2\cdot2)/9=2/3$. The variance of the box is $\sigma^2=(1+0+1)/3=2/3$ as well, so $S^2$ is unbiased.

The average of $S$ is $(4\cdot0.707+2\cdot1.414)/9=0.63$, while $\sigma=\sqrt{2/3}=0.82$. So $S$ is too small on average. Unbiasedness does not survive a square root. The root pulls large values down more than small ones, and the average of the roots is therefore below the root of the average.

</details>

## 4. Ten blocks

An analyst has 1,000 independent measurements. To see how reliable their mean is, he cuts the data into ten blocks of 100, calculates the ten block means, and finds that they have the standard deviation 3.1. He reports 3.1 as the standard error of the overall mean. What is wrong, and what should he report? When is his idea of using blocks really useful?

<details>
<summary>Solution</summary>

The ten block means are ten draws from the sampling distribution for $n=100$. Their spread estimates the standard error of a mean of *100* values. The overall mean is the average of ten independent block means, so its standard error is $3.1/\sqrt{10}=0.98$. He overstated the uncertainty by a factor of three.

For independent data the blocks are a detour, since $s/\sqrt{1{,}000}$ does the same with less error of its own. They are useful when neighboring measurements resemble each other, as in a time series. If the blocks are much longer than the memory of the series, the block means are nearly independent, and $3.1/\sqrt{10}$ is right where $s/\sqrt n$ is too small.

</details>

## 5. Numbered taxis

The taxis of a town carry the numbers 1 to $N$. You note five different taxis at random, and the largest number is 60. The average of the largest of $n$ numbers drawn without replacement is $\frac{n}{n+1}(N+1)$. Give an unbiased estimate of $N$. A friend prefers twice the mean of the five numbers minus 1. Is that also unbiased? Find five numbers for which it is absurd.

<details>
<summary>Solution</summary>

If $M$ is the largest number, then $\frac{n+1}{n}M-1$ has the average $N$. Here it is $\frac65\cdot60-1=71$.

The mean of the numbers 1 to $N$ is $(N+1)/2$, so $2\bar X-1$ also has the average $N$. Both estimates are right on average. But take the numbers 4, 9, 12, 20 and 60 with the mean 21. The friend gets $2\cdot21-1=41$, although he has seen taxi number 60.

His estimate also varies more. The gap between the largest number and $N$ is of the order $N/n$, while the mean has an error of the order $N/\sqrt n$. Being unbiased says where the center of a sampling distribution is and nothing about its width.

</details>

## 6. Unbiased and useless

Light bulbs last an exponentially distributed time with an unknown mean $\theta$. You switch on $n$ bulbs together and stop when the first one fails, at time $M$. Show that $nM$ is an unbiased estimate of $\theta$. Then find its standard error and compare it with that of the mean lifetime of all $n$ bulbs.

<details>
<summary>Solution</summary>

The first failure is later than $m$ only if all $n$ bulbs last longer than $m$:

```math
P(M>m)=\left(e^{-m/\theta}\right)^n=e^{-nm/\theta} .
```

So $M$ is exponential with mean $\theta/n$, and $nM$ is exponential with mean $\theta$. It is unbiased. But the standard deviation of an exponential variable equals its mean, so the standard error of $nM$ is $\theta$, whatever $n$ is. With 1,000 bulbs the estimate is exactly as uncertain as with one.

The mean of all lifetimes has the standard error $\theta/\sqrt n$, for 100 bulbs a tenth of $\theta$. The price is that we have to wait until the last bulb fails. In practice one stops after a certain number of failures. The precision then depends on the number of *failures* that were seen, not on the number of bulbs.

</details>

## 7. A standard error without a formula

You have 25 waiting times from an exponential distribution with mean 1 and use their median. Find its standard error with a simulation of 20,000 samples. How many digits of the result can be trusted, and does the median estimate the mean?

<details>
<summary>Solution</summary>

```python
import numpy as np

rng = np.random.default_rng(6)
medians = np.median(rng.exponential(size=(20_000, 25)), axis=1)
print(f"average {medians.mean():.2f}, standard error {medians.std():.3f}")
```

```text
average 0.71, standard error 0.203
```

A standard deviation that is calculated from $B$ nearly normal values is uncertain by a share of about $1/\sqrt{2B}$, here $1/200$. So the third decimal may be off by one or so. The size of the sample, 25, has nothing to do with this precision, only the number of repetitions has.

The medians center near 0.7 and not near 1. The median of the population is $\ln2=0.69$. If you want the mean of a skewed population, a small standard error of the median is no argument.

</details>
