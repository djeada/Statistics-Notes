# Confidence Intervals: Exercises

These problems belong to the note [Confidence Intervals](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/confidence_intervals.ipynb).

## 1. Support for a cycle path

Of 800 randomly chosen inhabitants of a town 312 support a new cycle path. Give a 95% interval for the share of supporters. The council wants the next survey to have a margin of only one percentage point. How many people must be asked if the share stays about the same? And if nobody dares to guess it?

<details>
<summary>Solution</summary>

The share is $312/800=0.39$ with the estimated standard error $\sqrt{0.39\cdot0.61/800}=0.0172$. The margin is $1.96\cdot0.0172=0.034$, so the interval goes from 35.6% to 42.4%. A majority is out of the question.

For a margin of 0.01,

```math
n\geq\frac{1.96^2\cdot0.39\cdot0.61}{0.01^2}=9139.2 ,
```

so 9,140 people. Without a guess one plans with $p=0.5$, where $p(1-p)$ is largest, and needs 9,604. The margin is 3.4 times smaller and the survey more than eleven times larger. The council should ask itself which decision depends on the difference between 38% and 40%.

</details>

## 2. Are all values in the interval equally good?

From 16 mornings somebody calculates the 95% interval 24 to 36 minutes for the mean duration of the way to work ($t_{0.975,15}=2.131$). "The mean is somewhere between 24 and 36, and each value is as plausible as the others." Compare the values 24, 27 and 30 by the p-values that they would get as null hypotheses.

<details>
<summary>Solution</summary>

The estimate is the center, 30 minutes, and the margin of 6 minutes corresponds to 2.131 estimated standard errors, so one of them is $6/2.131=2.82$ minutes.

For $\mu_0=30$ we have $t=0$ and the p-value 1. For $\mu_0=27$ we have $t=3/2.82=1.07$ and the p-value 0.30. For $\mu_0=24$ it is 0.05, by construction.

The data fit 30 better than 27, and 27 better than 24. The end of the interval is not a wall either. A mean of 23.9 fits practically as well as 24.1. The interval cuts a gradual transition at a conventional place. It helps to imagine it as a line that is thick in the middle and fades towards the ends.

</details>

## 3. None of three hundred

A new vaccine was given to 300 people, and none of them had a certain severe side effect. Up to which probability $p$ of the side effect is this result not surprising, in the sense that it has a probability of at least 5%? Derive the *rule of three*, $p\approx3/n$. Would you be calmed?

<details>
<summary>Solution</summary>

Nobody among $n$ independent people is affected with probability $(1-p)^n$. Setting this equal to 0.05 gives

```math
p=1-0.05^{1/300}=0.0099 .
```

For the rule take logarithms: $n\ln(1-p)=\ln0.05=-3.0$. For small $p$, $\ln(1-p)\approx-p$, so $p\approx3/n$, here 0.01.

The data are compatible with a rate of up to one in a hundred. If a million people are vaccinated, that would be 10,000 cases. Even a rate of one in a thousand would most likely have gone unnoticed, because $0.999^{300}=0.74$. "No case was observed" is a statement about the size of the study as much as about the vaccine. To exclude more than one in 10,000, about 30,000 people have to be observed.

</details>

## 4. Two laboratories

Two laboratories measure the same quantity independently. The first reports $10.2\pm0.6$, the second $9.6\pm0.3$, both as 95% intervals with known standard deviations. How should the results be combined? Compare the plain average with an average in which each result has the weight $1/\mathrm{SE}^2$.

<details>
<summary>Solution</summary>

The plain average is 9.9. Its margin is $\frac12\sqrt{0.6^2+0.3^2}=0.34$, which is *worse* than the second laboratory alone.

The second standard error is half of the first, so the weight is four times as large, 0.8 against 0.2. The weighted average is $0.2\cdot10.2+0.8\cdot9.6=9.72$, and its margin

```math
\sqrt{0.2^2\cdot0.6^2+0.8^2\cdot0.3^2}=0.27,
```

better than either of the two. A result with half the standard error counts like four results of the other kind, and this is exactly what the weights express.

First check whether the results agree. They differ by 0.6, and the margin of the difference is $\sqrt{0.6^2+0.3^2}=0.67$. That is just about compatible. If they did not agree, one of the laboratories would have a systematic error, and an average of both would not help.

</details>

## 5. From the radius to the area

A machine cuts discs. The 95% interval for the mean radius $\mu$ is 9.8 to 10.2 cm. Somebody squares both ends, multiplies by $\pi$, and gets 301.7 to 326.9 cm². Is that a 95% interval for the area of a disc with the radius $\mu$? Is it one for the mean area of the discs? Suppose the radius has the standard deviation 1 cm.

<details>
<summary>Solution</summary>

For the first question yes. The inequality $9.8\leq\mu\leq10.2$ is true exactly when $\pi\cdot9.8^2\leq\pi\mu^2\leq\pi\cdot10.2^2$ is. The two statements describe the same event, so they have the same probability. An interval can be carried through any increasing function in this way.

For the second question no. The mean area is not the area of the mean disc:

```math
E[\pi R^2]=\pi(\mu^2+\sigma^2) .
```

With $\mu=10$ and $\sigma=1$ this is $101\pi=317.3$ instead of $100\pi=314.2$ cm². The interval aims at the wrong quantity, by one percent here and by more if the radii vary more. Whoever wants the mean area should calculate the area of each disc and then the interval for their mean.

</details>

## 6. Dividing the five percent

Why does one cut off 2.5% on each side of the normal curve, and not 1% on one side and 4% on the other? Compare the lengths. When would you put all 5% on one side?

<details>
<summary>Solution</summary>

Any division gives a correct 95% interval. With 4% and 1% the quantiles are $z_{0.96}=1.751$ and $z_{0.99}=2.326$, and the length is 4.08 standard errors instead of $2\cdot1.960=3.92$. It is 4% longer.

That the equal division is the shortest can be seen without calculation. Suppose the curve is higher at one end of the interval than at the other. Then move the interval a little towards the higher side. It gains more probability than it loses, so it can be shortened. This stops only when the curve is equally high at both ends, and for a symmetric bell that is the symmetric interval. For a skewed distribution such as chi-square, equal tails are *not* the shortest solution, only the usual one.

All 5% belong on one side if only one direction is of interest, for example the strength that a rope has *at least*. Then $\bar x-1.645\thinspace\mathrm{SE}$ is a lower limit, and nothing is said about the upper side.

</details>

## 7. Measuring until it looks precise

A student takes normal measurements with $\sigma=1$. After each one, from the third on, he calculates the 95% t interval, and he stops as soon as the margin is at most 0.5. How often does his final interval contain $\mu$? Simulate it, and explain the result.

<details>
<summary>Solution</summary>

```python
import numpy as np
from scipy.stats import t

n = np.arange(3, 101)
x = np.random.default_rng(7).normal(size=(20_000, 100))  # the true mean is 0
mean = x.cumsum(axis=1)[:, 2:] / n
s = np.sqrt(((x**2).cumsum(axis=1)[:, 2:] - n * mean**2) / (n - 1))
margin = t.ppf(0.975, n - 1) * s / np.sqrt(n)
stop = np.argmax(margin <= 0.5, axis=1)  # the first time
rows = np.arange(len(x))
print(f"measurements on average: {n[stop].mean():.0f}")
print(f"coverage: {np.mean(np.abs(mean[rows, stop]) <= margin[rows, stop]):.2f}")
```

```text
measurements on average: 16
coverage: 0.90
```

The margin is small either because there are many values or because $s$ happens to be small. The student stops preferably in the second case, when the first few values lie close together by luck. These are the samples in which the t interval is too short.

The 95% hold for a sample size that was fixed in advance. The remedy is a plan in two steps: estimate $\sigma$ from a first sample, calculate $n$ from it, and then measure to the end without looking.

</details>
