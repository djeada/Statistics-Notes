# Bayesian vs Frequentist Statistics: Exercises

These problems belong to the note [Bayesian vs Frequentist Statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/extensions/bayesian_vs_frequentist.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/extensions/bayesian_vs_frequentist.ipynb).

## 1. A machine with two states

A machine works properly on 80% of all days and then 10% of its parts are defective. On the other days 30% are (invented). This morning 2 of the first 5 parts are defective. How probable is it that the machine is out of order? By which factor have the odds changed?

<details>
<summary>Solution</summary>

The likelihoods are $\binom52\cdot0.1^2\cdot0.9^3=0.0729$ for a proper machine and $\binom52\cdot0.3^2\cdot0.7^3=0.3087$ for a faulty one. Multiplied by the prior probabilities they give 0.0583 and 0.0617, so the posterior probability of a fault is

```math
\frac{0.0617}{0.0583+0.0617}=0.51 .
```

The odds for a fault were $0.2:0.8$, or 1 to 4. The data multiply them by $0.3087/0.0729=4.2$. This factor, the ratio of the two likelihoods, contains everything the data say.

A frequentist would accept this calculation too. The states of the machine have real frequencies here, so nobody has to interpret a probability as a degree of belief. The schools disagree only when the prior has no such meaning.

</details>

## 2. Cake with the coffee

A café expects that about 20% of its customers will order a new cake, and describes this by Beta(2, 8). Of the first 30 customers 12 order it. Find the posterior and its mean, and write the mean as a weighted average. How strong would the prior have to be for the mean to lie halfway between 20% and 40%?

<details>
<summary>Solution</summary>

The posterior is Beta(14, 26) with the mean $14/40=0.35$. The prior counts like 10 customers, the data are 30, and

```math
\frac{10}{40}\cdot0.2+\frac{30}{40}\cdot0.4=0.35 .
```

The 95% credible interval runs from 0.21 to 0.50.

For a mean of 0.30 both sources need the same weight, so the prior must count like 30 customers. With the mean 0.2 that is Beta(6, 24). Whoever chooses it claims to know as much about the new cake as thirty customers could tell.

</details>

## 3. Who may say this?

A study finds a 95% confidence interval from 2.1 to 3.9 for a mean difference. Which sentences are correct? (a) "The difference lies between 2.1 and 3.9 with probability 95%." (b) "95% of the patients have a difference between 2.1 and 3.9." (c) "If the study were repeated many times, 95% of the intervals calculated in this way would contain the true difference." (d) "If the study were repeated, the new estimate would lie between 2.1 and 3.9 with probability 95%."

<details>
<summary>Solution</summary>

Only (c) is correct, if the assumptions of the method hold.

(a) is a Bayesian sentence. It needs a prior. With a flat prior and much data it would often be nearly true for the same numbers, but then one should say that this prior was used.

(b) confuses the mean with single patients. It is wrong in both schools, and it is the mistake with the worst consequences, since a doctor may promise the effect to everybody. Single patients can differ far more.

(d) confuses the true value with the next estimate. The new estimate has an error of its own, and the first one had one too. The difference between two such estimates scatters $\sqrt2$ times as much as one of them. So the new estimate falls into the old interval in only about 83% of the cases.

</details>

## 4. Ten good launches

A new rocket has been launched ten times without a failure. What does the estimate "hits divided by trials" say about the next launch? With the flat prior, what is the probability that the next launch succeeds, and that the next *ten* all succeed? (The posterior density is $11p^{10}$.)

<details>
<summary>Solution</summary>

The simple estimate is $10/10=1$. Taken literally, a failure is impossible, and nobody would insure the rocket on these terms.

The Bayesian averages over the posterior:

```math
\int_0^1p\cdot11p^{10}\thinspace dp=\frac{11}{12}=0.92,\qquad
\int_0^1p^{10}\cdot11p^{10}\thinspace dp=\frac{11}{21}=0.52 .
```

The second is larger than $(11/12)^{10}=0.42$, because the launches are connected through the unknown $p$. If the rocket is good, it is good ten times.

The frequentist does not have to say 1 either. Ten successes occur with a probability of at least 5% if $p\geq0.05^{1/10}=0.74$, so with 95% confidence the reliability is at least 74%. Both agree that ten launches prove much less than they seem to.

</details>

## 5. Knowing nothing about a square

All that is known about a square is that its side is between 0 and 1 metre. Anna knows nothing and takes a flat prior for the side. Bert knows nothing either and takes a flat prior for the area, between 0 and 1 m². What probability does each give to a side below half a metre? Who is right?

<details>
<summary>Solution</summary>

For Anna it is $\frac12$. For Bert a side below 0.5 means an area below 0.25, and he says $\frac14$. His median side is $\sqrt{0.5}=0.71$ m.

Neither is right. "I know nothing" does not determine a distribution, since a density that is flat on one scale is not flat on another. Anna's prior, translated into areas, prefers small ones.

So a flat prior is a choice like any other and has to be justified. Often one can ask what is known about the way the thing came about. If the squares are tiles, a look at a catalogue helps more than philosophy.

</details>

## 6. The parcel

The sender writes that a parcel weighs 5.0 kg. From experience such statements have an error with the standard deviation 0.2 kg. Your scale shows 5.6 kg, with the standard deviation 0.1 kg. Combine both, with normal distributions. Is there anything in the result that should worry you?

<details>
<summary>Solution</summary>

The information is $1/0.2^2=25$ from the sender and $1/0.1^2=100$ from the scale. The posterior mean is

```math
\frac{25\cdot5.0+100\cdot5.6}{125}=5.48\text{ kg},
```

with the standard deviation $1/\sqrt{125}=0.09$ and the 95% interval from 5.30 to 5.66.

The worry is that the two sources contradict each other. Their difference should scatter with $\sqrt{0.2^2+0.1^2}=0.22$ kg, and 0.6 kg is 2.7 times as much. Yet the posterior is narrower than either source alone. With normal distributions and known variances its width does not depend on the data at all, so the formula cannot show surprise.

Compare the data with what the prior led you to expect *before* you combine them. Here one would weigh again, or ask whether the sender has put something else into the box.

</details>

## 7. Ten thousand tosses

A coin shows 5,100 heads in 10,000 tosses. Calculate the two-sided p-value for $p=0.5$ with the normal approximation. Then give the value 0.5 the prior probability one half and spread the other half evenly over all $p$, as in the note. The probability of exactly 5,100 heads is 0.00108 for a fair coin. What is the posterior probability of $p=0.5$? How can both be right?

<details>
<summary>Solution</summary>

The standard deviation of the number of heads is $\sqrt{10{,}000}/2=50$, so $z=2$ and the p-value is 0.046. "Significant."

Under the flat alternative every number from 0 to 10,000 is equally likely, with probability $1/10{,}001=0.00010$. So the posterior probability of a fair coin is

```math
\frac{0.00108}{0.00108+0.00010}=0.92 .
```

It has *risen* from 50% to 92%. This is known as Lindley's paradox. The p-value asks whether the data are unusual for a fair coin. They are, a little. The Bayesian asks which of two hypotheses explains them better. The alternative had spread its bets over all $p$, from 0 to 1, and most of these explain 51% heads far worse than 0.5 does.

An alternative that expected only small deviations would have done much better. So the 92% depends heavily on the prior, and more data do not remove this. The interval from 0.500 to 0.520 is the most useful statement: the coin is practically fair, whether or not it is exactly so.

</details>
