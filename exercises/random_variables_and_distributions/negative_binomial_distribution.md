# Negative Binomial Distribution: Exercises

These problems belong to the note [Negative Binomial Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/negative_binomial_distribution.ipynb). As in the note, $Y$ counts the *failures* before the $r$-th success and $T=Y+r$ all trials.

## 1. The fourth basket

A basketball player hits with probability $0.7$, independently each time. How probable is it that her fourth hit comes exactly with the sixth throw? How many throws does she need on average for four hits, and with which standard deviation?

<details>
<summary>Solution</summary>

The sixth throw is a hit, and the five before it contain 3 hits and 2 misses:

```math
P(Y=2)=\binom52\cdot0.7^4\cdot0.3^2=10\cdot0.2401\cdot0.09=0.216 .
```

On average there are $4\cdot0.3/0.7=1.71$ misses, so $5.71$ throws. The variance is $4\cdot0.3/0.49=2.45$ and the standard deviation $1.6$ throws, for misses and throws alike.

</details>

## 2. Two ways to the same number

A trial succeeds with probability $0.4$. How probable is it that the third success comes within the first 5 trials? Calculate it from the negative binomial distribution, and again with a binomial one.

<details>
<summary>Solution</summary>

At most 5 trials means 0, 1 or 2 failures:

```math
0.4^3\left(1+3\cdot0.6+6\cdot0.6^2\right)=0.064\cdot4.96=0.317 .
```

The same event is "at least 3 successes in 5 trials", with the probability $10\cdot0.4^3\cdot0.6^2+5\cdot0.4^4\cdot0.6+0.4^5=0.2304+0.0768+0.0102=0.317$.

In the second calculation all five trials are carried out, even if the third success has come earlier. That does not change whether the event has happened.

</details>

## 3. What does the program count?

A student wants the probability that the third success comes with trial 7, for $p=0.4$. She types `nbinom(3, 0.4).pmf(7)` and gets $0.0645$. Which question has she answered? What is the right number, and how could she have noticed?

<details>
<summary>Solution</summary>

SciPy counts failures. Seven failures before the third success means that the success comes with trial 10. Trial 7 means 4 failures, and `nbinom(3, 0.4).pmf(4)` is $\binom62\cdot0.4^3\cdot0.6^4=0.124$.

The mean gives it away. `nbinom(3, 0.4).mean()` is $4.5$, but nobody can expect the third success after $4.5$ trials when a success needs $2.5$ trials on average. The $4.5$ are failures, and $7.5$ trials are right.

</details>

## 4. Two streets

Two streets have 3 accidents per year on average. In the first the variance over many years is $3.1$, in the second $7.5$. Find $r$ for both from $\mu+\mu^2/r$. How probable is a year without an accident under each model? What do the two numbers $r$ mean?

<details>
<summary>Solution</summary>

$r=\mu^2/(s^2-\mu)$. The first street has $9/0.1=90$ and the second $9/4.5=2$.

With $p=r/(r+\mu)$ a year without an accident has the probability $p^r$. That is $(90/93)^{90}=0.052$ for the first, hardly more than the $e^{-3}=0.050$ of a Poisson distribution, and $(2/5)^2=0.16$ for the second.

For $r=90$ the rate is practically the same every year. For $r=2$ the rate itself scatters, with the standard deviation $3/\sqrt2=2.1$. Hard winters might be a reason, or building sites. In the second street three quiet years in a row prove little about a new speed limit.

</details>

## 5. The matchboxes of Banach

A man has a full box of $n$ matches in each of his two pockets. Whenever he needs a match, he reaches into a random pocket. At some moment he finds the box he has taken *empty*. Show that the other box then holds exactly $k$ matches with probability $\binom{2n-k}{n}\left(\frac12\right)^{2n-k}$. How probable is it for $n=50$ that the other one is empty too?

<details>
<summary>Solution</summary>

Let the right box be the one found empty. The right pocket was then chosen $n+1$ times, the last time in vain, and the left one $n-k$ times. Call "right" a success. We need $n-k$ failures before success number $n+1$, with $p=\frac12$:

```math
\binom{2n-k}{n-k}\left(\frac12\right)^{2n-k+1} .
```

The left box may be the empty one just as well, so we double this, and $\binom{2n-k}{n-k}=\binom{2n-k}n$.

For $n=50$ and $k=0$ this is $\binom{100}{50}/2^{100}=0.080$. For $k=1$ it is the same, and then it falls. The most probable numbers are 0 and 1, but the mean is about 7 matches. Random choices do not keep the two boxes level.

</details>

## 6. Who stops, and why?

A tea shop asks passers-by whether they like the new tea. The owner reports: "10 of 12 liked it." Consider two plans: (a) ask 12 people, (b) ask until 2 people have said no. How probable are at least 10 friendly answers under each plan if in truth only half of the people like the tea? What does it show?

<details>
<summary>Solution</summary>

(a) At least 10 of 12 with $p=\frac12$: $(66+12+1)/4096=0.0193$.

(b) Now "no" is the success, $r=2$, and at least 10 friendly answers must come before the second "no". That means at most one "no" among the first 11 people: $(1+11)/2048=0.0059$.

The data are the same and the probabilities differ by a factor of 3. "At least as extreme" includes different things, depending on when the owner would have stopped. A [p-value](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md) belongs to a plan and not to the data alone. That is why the plan should be written down before the first question is asked.

</details>
