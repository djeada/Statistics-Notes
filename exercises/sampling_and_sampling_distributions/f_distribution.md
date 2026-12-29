# F Distribution: Exercises

These problems belong to the note [F Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/f_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/f_distribution.ipynb).

## 1. A p-value by hand

Three fertilizers are tried on ten plots each. The sum of squares between the groups is SSB = 48, within the groups SSW = 270. Calculate $F$. For 2 degrees of freedom in the numerator there is the formula

$$
P(F>x)=\left(1+\frac{2x}{d_2}\right)^{-d_2/2} .
$$

Use it for the p-value and for the critical value at the 5% level.

<details>
<summary>Solution</summary>

Between the groups there are $3-1=2$ degrees of freedom, within them $30-3=27$, so

```math
F=\frac{48/2}{270/27}=\frac{24}{10}=2.4,\qquad P(F>2.4)=\left(1+\frac{4.8}{27}\right)^{-13.5}=0.11 .
```

Set the formula equal to 0.05 and solve for $x$. The critical value is $x=13.5\thinspace(0.05^{-1/13.5}-1)=3.35$.

If the fertilizers were equally good, group means would differ this much or more in 11% of such trials. The trial does not show a difference. It does not show that there is none either.

</details>

## 2. Two ways to work

Someone wants a commute that takes about the same time every day. Route A took 22, 30, 25, 35 and 28 minutes, route B took 27, 29, 28, 26 and 30 minutes (invented numbers). Compare the variances.

You do not need a table. For $F(4,4)$ the share $Q=F/(F+1)$ has the beta distribution with the parameters 2 and 2, for which $P(Q>q)=1-3q^2+2q^3$.

<details>
<summary>Solution</summary>

Both routes take 28 minutes on average. The squared deviations add up to $36+4+9+49+0=98$ for A and to $1+1+0+4+4=10$ for B. The variances are 24.5 and 2.5, and $F=9.8$.

The share is $q=98/108=0.907$. Route A is responsible for 91% of all squared deviations. The probability of such a share or a larger one is

```math
1-3\cdot0.907^2+2\cdot0.907^3=0.024 ,
```

and since B could have turned out worse just as well, we double it to 0.048. That is some evidence that B is more regular, just below the usual 5%. But it assumes normal travel times, and a single traffic jam on route B would have reversed it. Ten days are little for a decision that could easily be based on fifty.

</details>

## 3. Larger than one on average

A colleague notices that $F(5,5)$ has the mean $5/3$. "So with two equal variances the one in the numerator tends to be larger." Show that for equal degrees of freedom $P(F>1)$ is exactly 1/2, and explain where the mean of $5/3$ comes from.

<details>
<summary>Solution</summary>

If $F=S_1^2/S_2^2$ has the distribution $F(5,5)$, then so has $1/F$, because exchanging the two samples changes nothing. Therefore $P(F>1)=P(1/F>1)=P(F<1)$. The two probabilities add up to 1, so each is 1/2. The median is 1, and neither variance tends to be the larger one.

The mean is above 1 because ratios are not symmetric around 1. If one variance is four times the other, the ratio is 4 or 1/4, depending on which is on top. These two are equally likely, and their average is 2.125. The logarithm of the ratio is symmetric around 0. That is why a variance ratio is best shown on a logarithmic axis.

</details>

## 4. From two sides to one

An analysis of variance with two groups, plots with and without lime, yields $F=6.25$ with 1 and 20 degrees of freedom and the p-value 0.021. Before the trial the farmer had written down: "Lime increases the yield." Which one-sided p-value belongs to this claim? What do you have to look up first?

<details>
<summary>Solution</summary>

With one degree of freedom in the numerator $F=t^2$, so $t=\pm2.5$ with 20 degrees of freedom. The square has erased the sign. We must look at the two group means.

If the limed plots yielded more, the one-sided p-value is $P(T>2.5)=0.011$, half of the value from the F test. If they yielded less, it is $P(T>-2.5)=0.989$. The F test is an upper-tail test for $F$ but a two-sided test for the difference of the means, since large differences of either sign make $F$ large.

</details>

## 5. Testing before testing

A guideline says: "First compare the two variances with an F test. If it does not reject at the 5% level, treat them as equal." Groups usually have five values each. How often does this test notice that one standard deviation is *twice* the other? The 0.975 quantile of $F(4,4)$ is 9.60, and problem 2 gives the formula for the probabilities.

<details>
<summary>Solution</summary>

Let $\sigma_1=2\sigma_2$. Then $S_1^2/S_2^2$ is four times a variable with the distribution $F(4,4)$. The test rejects if $4F>9.60$, that is if $F>2.40$. The share is $q=2.40/3.40=0.706$, and $1-3q^2+2q^3=0.21$. (Rejecting on the other side adds only 0.002.)

So in four of five cases a twofold standard deviation passes as "equal". The guideline confuses "no difference was found" with "there is no difference". It is better to use a method that does not need equal variances, such as Welch's t test, without asking the data for permission first.

</details>

## 6. Two models, two data sets

A regression with $p=5$ coefficients on $n=30$ flats has the residual sum of squares SSE = 200. Without the two variables "age" and "floor" it is 260. Test whether the two variables can be left out.

A student finds $F=6.9$ for the same question. His program had fitted the smaller model to 34 flats, because four flats had no entry for age, and its SSE was 310. What went wrong?

<details>
<summary>Solution</summary>

Two coefficients are tested, and $30-5=25$ degrees of freedom are left for the errors:

```math
F=\frac{(260-200)/2}{200/25}=\frac{30}{8}=3.75 .
```

The formula from problem 1 gives the p-value $(1+7.5/25)^{-12.5}=0.038$. The two variables together explain more than chance would, though not by a wide margin.

The student calculated $(110/2)/8=6.9$. His difference of 110 contains 60 from the two variables and 50 from four additional flats. More rows always add to a sum of squares. The comparison is valid only if both models are fitted to the same rows, so the four incomplete flats must be removed from both.

</details>

## 7. The best against the worst

A factory has six machines and measures five parts from each. An engineer picks the largest and the smallest of the six variances, divides them, and compares the ratio with 9.60, the 0.975 quantile of $F(4,4)$. Suppose all machines are equal. Estimate his error rate by simulation, and explain the result.

<details>
<summary>Solution</summary>

```python
import numpy as np

rng = np.random.default_rng(4)
variances = rng.normal(size=(20_000, 6, 5)).var(axis=2, ddof=1)
ratio = variances.max(axis=1) / variances.min(axis=1)
print(f"above 9.60: {np.mean(ratio > 9.60):.2f}")
print(f"95% of the ratios are below {np.quantile(ratio, 0.95):.0f}")
```

```text
above 9.60: 0.32
95% of the ratios are below 30
```

The F distribution describes two machines that were chosen before the measurement. The engineer chose the most extreme of 15 possible pairs *because* it was extreme. In a third of all cases he finds a "significant" difference between equal machines. For his procedure the limit would have to be about 30. It must come from the distribution of the largest ratio, which is what the simulation approximates.

</details>
