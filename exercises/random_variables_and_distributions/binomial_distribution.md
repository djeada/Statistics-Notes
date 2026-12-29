# Binomial Distribution: Exercises

These problems belong to the note [Binomial Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/binomial_distribution.ipynb).

## 1. Which counts are binomial?

(a) The number of sixes in 10 throws of a die. (b) The number of throws until the third six. (c) The number of rainy days in a week. (d) The number of girls among 5 pupils drawn from a class of 12 girls and 12 boys. (e) The number of girls among 5 people drawn from a city. Say what fails where it is not.

<details>
<summary>Solution</summary>

(a) Yes, with $n=10$ and $p=\frac16$. (b) No, the number of trials is not fixed. This belongs to the [negative binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md). (c) No, or only badly. Rainy days come in spells, so the days are not independent, and the count varies more than the binomial distribution says. (d) No. Each girl who is drawn lowers the chance of the next, and the count is hypergeometric. (e) Practically yes. Strictly it is the same as (d), but in a city five draws change nothing that matters.

</details>

## 2. Guessing

A test has 5 questions with 4 possible answers each, and 3 right answers are needed to pass. How probable is it to pass by guessing? A second test has 20 questions of the same kind and also asks for 60%. Which one is better?

<details>
<summary>Solution</summary>

With $p=\frac14$,

```math
P(X\geq3)=10\cdot\frac{3^2}{4^5}+5\cdot\frac3{4^5}+\frac1{4^5}=\frac{90+15+1}{1024}=0.104 .
```

One guesser in ten passes. With 20 questions, 12 are needed, and `binom(20, 0.25).sf(11)` gives $0.0009$. The limit is the same share, but the share of right guesses scatters half as much around 25% when there are four times as many questions. A longer test separates knowledge from luck.

</details>

## 3. At least one

Each part is defective with probability $0.05$, independently. How probable is at least one defective part among 12? How many parts must one inspect to find at least one with a probability of 95%?

<details>
<summary>Solution</summary>

$1-0.95^{12}=0.46$, although only $12\cdot0.05=0.6$ defective parts are expected.

For $n$ parts we need $0.95^n\leq0.05$, so $n\geq\ln0.05/\ln0.95=58.4$, which means 59 parts. Since $\ln0.05\approx-3$ and $\ln(1-p)\approx-p$, the rule of thumb is $n\approx3/p$, here 60. An inspection of 12 parts without a defect proves very little.

</details>

## 4. A rule for deliveries

A buyer takes 50 parts from every large delivery and accepts it if at most 2 of them are defective. A delivery with 2% defective parts is considered good, one with 10% bad. How often is a good one rejected and a bad one accepted? The buyer wants both errors below 6%. Is it enough to change the limit of 2? Try 100 parts and a limit of 4 or 5.

<details>
<summary>Solution</summary>

| parts | limit | good one rejected | bad one accepted |
|--:|--:|--:|--:|
| 50 | 2 | 0.078 | 0.112 |
| 50 | 3 | 0.018 | 0.250 |
| 50 | 1 | 0.264 | 0.034 |
| 100 | 4 | 0.051 | 0.024 |
| 100 | 5 | 0.015 | 0.058 |

(For the first line, `1 - binom(50, 0.02).cdf(2)` and `binom(50, 0.10).cdf(2)`.) A change of the limit only moves the errors from one side to the other. With 100 parts both limits meet the demand. With 4 the buyer is better protected, with 5 the supplier. These are the two errors of a [hypothesis test](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md), and more data are the only way to reduce both.

</details>

## 5. The same number of heads

Anna and Ben each toss a fair coin $n$ times. Show that they get the same number of heads with probability $\binom{2n}n/4^n$. How large is this for $n=10$?

<details>
<summary>Solution</summary>

Let $X$ and $Y$ be the numbers of heads. $X=Y$ means the same as $X+(n-Y)=n$. Now $n-Y$ is the number of Ben's *tails*, and for a fair coin it has the same distribution as the number of heads. So $X+(n-Y)$ is $\mathrm{Binomial}(2n,\frac12)$, and it is $n$ with probability $\binom{2n}n/2^{2n}$.

For $n=10$ this is $184{,}756/1{,}048{,}576=0.176$. For large $n$ it is about $1/\sqrt{\pi n}$, here $0.178$, so equal results become rarer with more tosses. The number of heads has more and more possible values. That the *shares* come closer to each other is no contradiction.

</details>

## 6. Twenty eggs in a nest

A biologist looks at 30 nests with 20 eggs each. On average 16 eggs hatch, and the variance between the nests is $9.6$. Does this fit a binomial distribution? She reports the hatching rate as $0.80$ with the standard error $\sqrt{0.8\cdot0.2/600}=0.016$. What is wrong, and what is a better value? Which correlation between two eggs of a nest would explain the variance?

<details>
<summary>Solution</summary>

With $p=0.8$ a binomial count would have the variance $20\cdot0.8\cdot0.2=3.2$. The observed one is three times as large. Eggs of one nest share the weather, the parents and the enemies.

Her standard error treats 600 eggs as independent. But the independent units are the 30 nests. The mean number per nest has the estimated standard error $\sqrt{9.6/30}=0.566$, and divided by 20 that is $0.028$ for the rate. It is $\sqrt3$ times as large as hers.

If any two eggs of a nest have the correlation $\rho$, the variance is $3.2\thinspace(1+19\rho)$, because there are $20\cdot19$ ordered pairs. Setting $1+19\rho=3$ gives $\rho=0.105$. That is a weak correlation, one that nobody would notice by looking at pairs of eggs, and it triples the variance.

</details>
