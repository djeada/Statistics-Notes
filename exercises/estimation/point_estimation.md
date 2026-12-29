# Point Estimation: Exercises

These problems belong to the note [Point Estimation](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/estimation/point_estimation.ipynb).

## 1. An unbiased 48.2

A report says: "From 25 measurements we obtained the unbiased estimate 48.2. Since it is unbiased, the true mean is 48.2 up to rounding." Which words are used wrongly, and what could the report say instead?

<details>
<summary>Solution</summary>

Unbiased is the *estimator* $\bar X$, the rule "take the mean of 25 measurements". Over many samples its results are right on average. The estimate 48.2 is one of these results. It is a fixed number, and asking whether a number is unbiased makes no sense.

The conclusion is wrong as well. An unbiased rule can miss by a lot every single time, as long as it misses equally in both directions. How far it usually misses is the standard error. The report could say: "The mean of 25 measurements is 48.2, with an estimated standard error of $s/5$."

</details>

## 2. Two scales

Two scales weigh the same parcel. Both are unbiased. The error of the first has the variance 1, that of the second the variance 4 (in square grams), and they are independent. (a) What is the variance of the plain mean of the two readings? (b) Which weighted mean $wX_1+(1-w)X_2$ is best? (c) Should one throw the second scale away?

<details>
<summary>Solution</summary>

(a) $(1+4)/4=1.25$. That is worse than the first scale alone!

(b) Every such weighted mean is unbiased, because the weights add up to 1. Its variance is $w^2+4(1-w)^2$, with the derivative $2w-8(1-w)$. This is zero at $w=0.8$, where the variance is $0.64+4\cdot0.04=0.8$.

(c) No. Even the poor reading lowers the variance from 1 to $0.8$, provided that it gets a small weight. In general the best weights are proportional to 1 divided by the variance, here $1:\frac14$. The precisions $1/\sigma^2$ then add up: $1+\frac14=1.25=1/0.8$. Only for equal variances is the plain mean the best choice.

</details>

## 3. Mails per hour

In six hours you receive 2, 0, 3, 1, 4 and 2 mails. Assume a Poisson distribution with mean $\lambda$ and independent hours. Find the maximum likelihood estimate and its estimated standard error. Estimate the probability of an hour without mail in two ways. How many hours are needed for a standard error of 0.1?

<details>
<summary>Solution</summary>

The log-likelihood is $\ell(\lambda)=12\log\lambda-6\lambda$ plus a constant. Its derivative $12/\lambda-6$ is zero at $\hat\lambda=2$, the mean. A Poisson variable has the variance $\lambda$, so the standard error of a mean of six is about $\sqrt{2/6}=0.58$.

For an hour without mail, the model gives $e^{-2}=0.135$. Counting gives one hour of six, $0.167$. The first uses all six numbers and is more precise if the Poisson model is right. The second needs no model, but with six hours it can only be a multiple of $\frac16$.

For the last question, $\sqrt{2/n}=0.1$ gives $n=200$ hours. To make the error about six times smaller, one needs over thirty times as many hours.

</details>

## 4. Lamps that did not fail

Ten lamps burn in a test that ends after 1,000 hours. Four fail, after 150, 380, 610 and 860 hours. The other six are still burning. A report gives the mean lifetime as $(150+380+610+860)/4=500$ hours. What is wrong? Assume an exponential distribution with rate $\lambda$ and find the maximum likelihood estimate of the mean lifetime.

<details>
<summary>Solution</summary>

The report leaves out the best lamps. Six of ten last longer than 1,000 hours, so 500 cannot be right.

What do we know about a lamp that is still burning? Only that its lifetime is longer than 1,000 hours, and that has the probability $e^{-1000\lambda}$. A failed lamp contributes its density $\lambda e^{-\lambda x}$. The product over all ten is

```math
L(\lambda)=\lambda^4e^{-\lambda(150+380+610+860)}\cdot e^{-6\cdot1000\lambda}=\lambda^4e^{-8000\lambda} .
```

The maximum is at $\hat\lambda=4/8000$, a mean lifetime of 2,000 hours. In words: 8,000 lamp hours were observed, with 4 failures. That is the pump of the note again, and lamps that have not failed count with their hours.

The estimate lies beyond the end of the test, so it depends on the model. If lamps wear out, more of them will fail between 1,000 and 2,000 hours than the exponential distribution expects, and the mean is lower. The data cannot show that.

</details>

## 5. Counting fish

You catch 50 fish in a pond, mark them and put them back. A week later you catch 40, and 8 of them are marked. Estimate the number $N$ of fish. What does the rule assume? Why can its average not be calculated in the usual way, and does $\frac{51\cdot41}{9}-1$ look like a reasonable alternative?

<details>
<summary>Solution</summary>

In the second catch $8/40=20$% are marked. If the same holds for the pond, 50 is 20% of $N$, and $\hat N=50\cdot40/8=250$. This matches one moment, the expected number of marked fish $40\cdot50/N$, with the observed one. Maximum likelihood gives practically the same.

The rule assumes that marked fish mix with the others, are as easy to catch, and that none leave, die or arrive. If marked fish have learned to avoid the net, 8 is too small and $N$ comes out too large.

The second catch may contain no marked fish at all. That has a small but positive probability if at least 40 fish are unmarked. Then $\hat N$ is infinite, and so is its average. Adding 1 to each count avoids the division by zero and gives $\frac{51\cdot41}9-1=231$. As with the pump, the obvious rule has the count in the denominator and is too large on average, so a smaller value is sensible.

</details>

## 6. The best divisor

A sample of $n=10$ normal values has the true variance $\sigma^2=4$. The sum of squares $Q=\sum(X_i-\bar X)^2$ has the mean $(n-1)\sigma^2$ and the variance $2(n-1)\sigma^4$. Compare the mean squared errors of $Q/9$ and $Q/10$. Which divisor makes it smallest?

<details>
<summary>Solution</summary>

$Q/9$ is unbiased, so its error is its variance, $2\cdot9\cdot16/81=3.56$. $Q/10$ has the variance $2\cdot9\cdot16/100=2.88$ and the bias $36/10-4=-0.4$, together $2.88+0.16=3.04$.

For the estimator $cQ$ in general,

```math
\mathrm{MSE}=2(n-1)\sigma^4c^2+\bigl(c(n-1)-1\bigr)^2\sigma^4 .
```

The derivative with respect to $c$ is zero if $2c+c(n-1)-1=0$, so $c=\frac1{n+1}$. With the divisor 11 the error is $\frac{2\sigma^4}{n+1}=\frac{32}{11}=2.91$.

The gain is modest, and it is counted in squared errors, which punish values that are too large more than values that are too small: a variance can be overestimated without limit, but never by more than 100% underestimated. Somebody who fears to underestimate a risk should not use the divisor 11.

</details>

## 7. Empty or not?

Counting is expensive. An observer could note only whether an hour was empty or not. Let the counts be Poisson with mean $\lambda$. How much information about $\lambda$ is lost? Calculate the Fisher information of one hour for both plans, and compare them for $\lambda=2$ and $\lambda=0.1$.

<details>
<summary>Solution</summary>

For a full count $x$, $\ell=x\log\lambda-\lambda$ and $-\ell''=x/\lambda^2$, with the average $1/\lambda$.

"Empty" is a single trial with the probability $p=e^{-\lambda}$, whose information about $p$ is $1/(p(1-p))$. A small change of $\lambda$ changes $p$ by $-p$ times as much, and information is multiplied by the square of this factor:

```math
I(\lambda)=\frac{p^2}{p(1-p)}=\frac p{1-p}=\frac1{e^\lambda-1} .
```

For $\lambda=2$ the full count has the information $0.5$ and the short note $0.157$. So one needs $0.5/0.157=3.2$ times as many hours for the same precision. For $\lambda=0.1$ it is 10 against $9.5$, and almost nothing is lost. If the counts are nearly always 0 or 1, "empty or not" already says everything. Which data to collect depends on the value one wants to find out, so a rough guess has to come first.

</details>
