# Bayesian vs Frequentist Statistics

A new player joins a basketball club. In his first training he takes 12 free throws and hits 9. The coach wants to know how good he is, and asks two statisticians.

The first one says: "My best estimate is 75%. An interval from 43% to 95% is compatible with these shots." The second says: "I know the other players of this club, and most of them hit about half of their throws. So I expect about 58% from him, and with probability 95% his rate lies between 42% and 74%."

They have seen the same twelve throws. (Players and throws are made up.) Neither has miscalculated. They differ in what they mean by probability, and therefore in what they are willing to say about the player. The first is a *frequentist*, the second a *Bayesian*. This note lets both answer the same questions about the same data, and then looks at what exactly each of them has promised.

## What they agree on

Let $p$ be the rate at which the player hits in the long run. If the throws are independent and $p$ stays the same, the probability of 9 hits in 12 throws is [binomial](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md):

$$
L(p)=\binom{12}{9}p^9(1-p)^3=220p^9(1-p)^3 .
$$

Seen as a function of $p$ with the data held fixed, this is the *likelihood*. It says how well each value of $p$ explains what happened. A player with $p=0.5$ produces exactly this result in 5.4% of all series, a player with $p=0.7$ in 24%. The likelihood is largest where the derivative of $9\log p+3\log(1-p)$ vanishes. This is where $9/p=3/(1-p)$, so at $p=9/12=0.75$.

Both statisticians use this function. The question is what else is needed to get from "explains the data well" to "is probably true".

## The frequentist's answer

For the frequentist, a probability is a frequency in many repetitions. The throws can be repeated, so they have probabilities. The player's rate is a fixed number that we do not know. It is what it is, and to say "the rate is above 0.5 with probability 90%" makes no sense in this language.

So she asks how good her *method* is. The rule "divide hits by throws" gives 0.75 here and would scatter around the true $p$ in repetitions. For the interval she uses a rule that catches the true value in at least 95% of all series, whatever $p$ may be. The [exact interval](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) for 9 of 12 goes from 0.43 to 0.95. The *95% confidence* belongs to the rule. This particular interval contains $p$ or does not.

## The Bayesian's answer

For the Bayesian, a probability measures how strongly something is to be expected, given what is known. The player's rate is unknown, so it may have a probability distribution. This does not say that the rate itself jumps about. It describes our knowledge of it.

He needs a distribution to start from, the *prior*. Suppose for a moment that there are only five kinds of players, and that he knows how common they are in the club. [Bayes' theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md) then tells him to multiply each share by the likelihood and to divide by the sum:

| rate $p$ | prior | likelihood | product | posterior |
|--:|--:|--:|--:|--:|
| 0.4 | 0.25 | 0.012 | 0.0031 | 0.030 |
| 0.5 | 0.30 | 0.054 | 0.0161 | 0.157 |
| 0.6 | 0.25 | 0.142 | 0.0355 | 0.346 |
| 0.7 | 0.15 | 0.240 | 0.0360 | 0.351 |
| 0.8 | 0.05 | 0.236 | 0.0118 | 0.115 |
| sum | 1 | | 0.1025 | 1 |

The last column is the *posterior*, the distribution of $p$ after the throws. The rates 0.7 and 0.8 explain the data equally well, but a player with 0.8 is rare in this club, and so he remains less probable.

Of course $p$ can be any number between 0 and 1. Then the prior is a density $f(p)$, and the sum becomes an integral:

$$
f(p\mid\text{data})=\frac{f(p)L(p)}{\int_0^1f(q)L(q)\thinspace dq} .
$$

One family of priors makes this easy. The [Beta density](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/beta_distribution.md) with parameters $a$ and $b$ is proportional to $p^{a-1}(1-p)^{b-1}$. Multiply it by the likelihood of $x$ hits in $n$ throws, and the exponents add up:

$$
p^{a-1}(1-p)^{b-1}\cdot p^x(1-p)^{n-x}=p^{a+x-1}(1-p)^{b+n-x-1} .
$$

This is again a Beta density, with $a+x$ and $b+n-x$. Constant factors such as the 220 do not matter, since the integral in the denominator makes the area 1 anyway. The prior acts as if one had already seen $a$ hits and $b$ misses.

Our Bayesian describes the club by Beta(12, 12). It is centred at 0.5 with a standard deviation of 0.10, so most players hit between 40% and 60%. After 9 hits and 3 misses he has Beta(21, 15). Its mean is $21/36=0.583$, and its quantiles for 2.5% and 97.5% are 0.42 and 0.74. This is his *95% credible interval*.

If he knew nothing about the club, he might take Beta(1, 1), which gives every rate the same density. The posterior is then Beta(10, 4), with mean $10/14=0.714$ and the interval from 0.46 to 0.91.

![Left: with a flat prior the posterior has the shape of the likelihood, with its peak at 0.75. Right: the club prior around 0.5 and the likelihood around 0.75 combine to a narrower posterior around 0.58](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/extensions/bayesian_vs_frequentist_update.svg)

The posterior on the right lies between the prior and the likelihood, and it is narrower than both, since two sources of information have been used. The mean can be written as

$$
\frac{a+x}{a+b+n}=\frac{24}{36}\cdot0.5+\frac{12}{36}\cdot0.75=0.583 .
$$

It is an average of the club's 50% and the player's 75%, weighted by the 24 imagined and the 12 real throws. This pull towards the group is called *shrinkage*. It is the statistical form of the suspicion that a brilliant first training was partly luck.

## Two meanings of 95%

The confidence interval goes from 0.43 to 0.95, the credible interval with the flat prior from 0.46 to 0.91. They look like two versions of the same thing. They are answers to different questions, and we can simulate each question.

![Left: fifty confidence intervals for a player with rate 0.6, two of which miss it. Right: the rates of simulated players who hit 9 of 12, which follow the posterior](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/extensions/bayesian_vs_frequentist_meaning.svg)

*On the left the player is fixed and the data vary.* His rate is 0.6. He throws fifty series of 12, and each series gives an interval. In this simulation two of the fifty miss the 0.6. In the long run 96.5% catch it. (It is not exactly 95%, because the number of hits jumps in whole steps, and the rule promises "at least".) The confidence interval keeps this promise for every player.

*On the right the data are fixed and the player varies.* We drew 400,000 players from the club's distribution and let each throw 12 times. About 29,300 of them hit exactly 9. The histogram shows the true rates of these players. It follows the posterior curve, and 95% of them lie between 0.42 and 0.74. That is what the credible interval says: among all cases that look like this one, how often is $p$ in here?

The second question is the one that the coach has in mind. The price for answering it is the prior. The next figure shows what happens to the credible interval with the club prior when it is judged by the frequentist's question.

![Share of intervals that contain p for every true rate: the exact confidence interval stays above 95% everywhere, the credible interval with the club prior is near 100% around 0.5 and falls to 39% at 0.75 and 0% at 0.9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/extensions/bayesian_vs_frequentist_coverage.svg)

For a player with $p=0.5$ the credible interval practically always contains the truth, and for one with $p=0.75$ only in 39% of the series. A star with $p=0.9$ would never be recognized after 12 throws. Averaged over the players of the club it is exactly 95%. So the Bayesian promise holds for the population that the prior describes. If the new player comes from another league, the prior is wrong for him, and so is the interval. The confidence interval needs no such assumption, and it pays by being wider: 0.52 against 0.32.

## Is he better than one half?

The coach wants a yes or no: does the player hit more than half of his throws?

The frequentist tests $H_0$: $p=0.5$ against $p>0.5$. If $p$ were 0.5, nine or more hits would occur with probability

$$
\frac{220+66+12+1}{2^{12}}=\frac{299}{4096}=0.073 .
$$

This is the [p-value](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md). At the usual 5% level she does not reject $H_0$. She does *not* say that the player hits half of his throws with probability 7.3%. The p-value is a probability of data, calculated as if $H_0$ were true. It cannot also be the probability that $H_0$ is true.

The Bayesian can give that probability. He adds up the posterior below 0.5 and gets 0.155 with the club prior and 0.046 with the flat one. "He is better than one half with probability 84%" is a direct answer. But it depends on the prior, and he has to say so.

The flat prior gives a number close to the p-value, and this is common for one-sided questions. It would be wrong to conclude that p-values are almost posterior probabilities after all. Ask whether $p$ is *exactly* 0.5, as one does for a coin. Give this value the prior probability one half and spread the other half evenly over all rates. Under $p=0.5$ the data have the probability $220/4096=0.0537$. Under the flat alternative every number of hits from 0 to 12 is equally likely, so the data have the probability $1/13=0.0769$. The posterior probability of $p=0.5$ is

$$
\frac{0.0537}{0.0537+0.0769}=0.41 .
$$

A p-value of 0.073 (or 0.146, two-sided) may look like some evidence against 0.5. Here the probability of 0.5 has only fallen from 50% to 41%.

## Does it matter what was planned?

There is a stranger difference. Suppose the player did not plan 12 throws. He threw until he missed for the third time, and this happened at throw number 12. The data are the same: nine hits and three misses, the last throw a miss.

For the p-value we now have to ask how probable it is to need 12 throws or more. That means at most 2 misses in the first 11:

$$
\frac{1+11+55}{2^{11}}=\frac{67}{2048}=0.033 .
$$

Now the result is significant at the 5% level. The p-value includes results that did not happen but could have happened, and these depend on the plan. For the Bayesian nothing changes. The likelihood is $55p^9(1-p)^3$ in place of $220p^9(1-p)^3$, the constant cancels, and the posterior is the same. Lindley and Phillips made this example with nine and three famous in 1976.

Is it an absurdity that intentions count, or a virtue? If somebody keeps throwing until the result looks good, a frequentist analysis that knows the plan can keep the rate of false alarms at 5%. A Bayesian who ignores the plan still has a correct posterior, given his prior. But he cannot claim that at most 5% of useless players get through. So a frequentist analysis needs a plan that is fixed before the data come in, and a Bayesian analysis needs a prior that is fixed before the data come in. Both can be abused by choosing afterwards.

## With more data they meet

Let the player continue and keep hitting three of four.

| throws | exact confidence interval | flat prior | club prior |
|--:|---|---|---|
| 12 | 0.43 to 0.95 | 0.46 to 0.91 | 0.42 to 0.74 |
| 120 | 0.66 to 0.82 | 0.67 to 0.82 | 0.63 to 0.78 |
| 1,200 | 0.72 to 0.77 | 0.72 to 0.77 | 0.72 to 0.77 |

The 24 imagined throws of the prior weigh a lot against 12 real ones and hardly anything against 1,200. For large samples and simple models the two schools report nearly the same numbers, and only the meaning differs.

It is the same with a mean. Take 100 measurements with the known standard deviation $\sigma=2$ and the mean 4.79, and a normal prior for $\mu$ with mean 5 and standard deviation $\tau=1$. In the product of prior and likelihood the exponents are quadratic in $\mu$ and add up, so the posterior is normal. The information in each source is one over its variance: $1/\tau^2=1$ for the prior and $n/\sigma^2=100/4=25$ for the data. Together that is 26, and

$$
\text{posterior mean}=\frac{1\cdot5+25\cdot4.79}{26}=4.80,\qquad
\text{posterior SD}=\frac1{\sqrt{26}}=0.196 .
$$

The credible interval runs from 4.41 to 5.18, the confidence interval $4.79\pm1.96\cdot0.2$ from 4.40 to 5.18.

The schools stay apart when the data are few, when many quantities are estimated from little data each, when a parameter lies at the edge of its range, or when the data hardly say anything about it. In these cases the prior matters, and so does its choice.

## Choosing a prior

This is the point where Bayesians are attacked, so it deserves care.

A prior can come from real knowledge, like the records of the other players. It can be *weakly informative* and only rule out nonsense, such as a snake that lives for 1,000 years. The flat prior seems to be neutral, but it is not. It says that a rate above 0.9 has the probability 10%, that is, that odds of better than 9 to 1 are quite normal. A density that is flat for $p$ is not flat for the odds or for $\log p$, so no prior expresses "I know nothing" in every form.

Never give the prior probability zero to something that is possible. Zero times any likelihood is zero, and no amount of data can bring the value back.

In a report, name the prior, say where it comes from, and show what a different reasonable prior would give. If the conclusion changes, as it does between our two priors at 0.046 and 0.155, then the honest result is that the data do not settle the question.

For most models the integral cannot be solved with pencil and paper. With one or two parameters a grid will do, as in the code below. For more parameters one draws random values from the posterior by *Markov chain Monte Carlo*, for which there are programs such as Stan and PyMC. The draws must be checked, since a chain that has not run long enough gives wrong answers without an error message.

## Which one should you use?

Think of what the answer is for. If a procedure will be used again and again and its error rate must be guaranteed, as in the approval of drugs or in quality control, frequentist methods say exactly what is needed, and nobody has to agree on a prior. If a decision about this one case is due, if there is earlier knowledge that would be foolish to ignore, or if many similar groups are estimated together, the Bayesian answer is more useful.

The border is not as sharp as the names suggest. Frequentists also shrink estimates towards a group, in mixed models and in penalized regression. Bayesians check how often their intervals would be right in repetitions. And both depend on the same likelihood. If the player gets tired, so that $p$ falls during the training, both intervals are wrong, and no philosophy helps.

## In Python

```python
import numpy as np
from scipy.stats import beta, binom, binomtest

test = binomtest(9, 12, 0.5, alternative="greater")
interval = binomtest(9, 12).proportion_ci()
print("confidence interval:", round(interval.low, 3), round(interval.high, 3), " p-value:", round(test.pvalue, 3))

posterior = beta(12 + 9, 12 + 3)
print("credible interval:  ", posterior.ppf([0.025, 0.975]).round(3), " P(p <= 0.5):", posterior.cdf(0.5).round(3))

# The same without the Beta family: multiply on a grid, which works for any prior.
p = np.linspace(0, 1, 10_001)
weights = beta.pdf(p, 12, 12) * binom.pmf(9, 12, p)
weights /= weights.sum()
print("on a grid: mean", np.sum(p * weights).round(3), " P(p <= 0.5):", weights[p <= 0.5].sum().round(3))
```

```text
confidence interval: 0.428 0.945  p-value: 0.073
credible interval:   [0.421 0.737]  P(p <= 0.5): 0.155
on a grid: mean 0.583  P(p <= 0.5): 0.155
```

## Questions

**1.** A newspaper writes: "The rate of the player lies between 43% and 95% with a probability of 95%." How would the frequentist correct the sentence? What would the Bayesian with the flat prior say about this interval?

<details>
<summary>Answer</summary>

The frequentist: "The interval was calculated by a rule that contains the true rate in at least 95% of all series." She does not attach a probability to this one interval. The Bayesian can attach one. Under Beta(10, 4) the probability between 0.428 and 0.945 is 98.2%. With the club prior it would be 97.0%. The sentence in the newspaper needs a prior, and the interval was made without one.

</details>

**2.** A coin is thrown three times and shows heads each time. What does each school say about the probability $p$ of heads, the Bayesian with a flat prior?

<details>
<summary>Answer</summary>

The frequentist estimate is $3/3=1$, with the exact interval from 0.29 to 1. The posterior is Beta(4, 1) with density $4p^3$ and mean 0.8, the credible interval runs from 0.40 to 0.99, and $p>0.5$ has the probability $1-0.5^4=0.94$. But who would believe this of an ordinary coin? We know that coins are nearly fair. A prior that says so, for example Beta(500, 500), gives a mean of $503/1003=0.501$. Here the flat prior is the unreasonable one.

</details>

**3.** What is the probability that the player hits both of his next two throws, according to the Bayesian with the club prior? Is it $0.583^2$?

<details>
<summary>Answer</summary>

Given $p$ it is $p^2$, and this has to be averaged over the posterior. After a first hit the distribution becomes Beta(22, 15), so the probability is $\frac{21}{36}\cdot\frac{22}{37}=0.347$. This is a little more than $0.583^2=0.340$, because a first hit is itself a sign of a good player. A prediction that uses only the estimate 0.583 ignores the uncertainty about $p$.

</details>

**4.** The player hits 5 of the first 6 throws and 4 of the next 6. Does it matter whether the Bayesian updates once after 12 throws or twice after 6?

<details>
<summary>Answer</summary>

No. Beta(12, 12) becomes Beta(17, 13) and then Beta(21, 15). The posterior of the first half is the prior of the second. The likelihoods are multiplied, and the order of the factors is irrelevant.

</details>

**5.** Twenty clubs test one new player each, and every player hits 9 of 12. All clubs use the prior of Beta(12, 12), and in truth all players come from such clubs. How many of the twenty have a rate of at most 0.5?

<details>
<summary>Answer</summary>

About $20\cdot0.155=3.1$. This is what a posterior probability means when the prior describes a real population: a frequency among cases with the same data. In such a situation the two schools have nothing to quarrel about.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/extensions/bayesian_vs_frequentist.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/extensions/bayesian_vs_frequentist.ipynb).
