# Standard Error and the Law of Large Numbers: Exercises

These problems belong to the note [Standard Error and the Law of Large Numbers](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/standard_error_and_lln.ipynb).

## 1. One euro on red

In European roulette a bet of 1 euro on red wins 1 euro with probability 18/37 and is lost with probability 19/37. Find the mean and the standard deviation of a single bet. What result do you expect after 100 bets, and after 10,000? How likely is it that a guest is ahead at the end?

<details>
<summary>Solution</summary>

The mean is $(18-19)/37=-0.027$ euros. The square of the result is always 1, so the variance is $1-0.027^2$ and the standard deviation practically 1 euro.

| Bets | Expected total | Standard error | Probability of being ahead |
| ---: | ---: | ---: | ---: |
| 100 | $-2.70$ | 10 | 0.36 |
| 10,000 | $-270$ | 100 | 0.003 |

The probabilities are exact binomial values. After 100 bets the loss is hidden in the noise, and more than a third of the guests go home with a profit. After 10,000 bets the expected loss has grown a hundredfold but the standard error only tenfold. A guest who is ahead would have to be 2.7 standard errors above the mean. The casino makes 10,000 bets every day. It does not gamble.

</details>

## 2. Two instruments

Instrument A has a random error with the standard deviation 3 units, and a measurement costs 1 euro. For instrument B it is 1 unit and 5 euros. The mean of the measurements shall have a standard error of 0.25. Which instrument is cheaper? What do you need to know besides these numbers?

<details>
<summary>Solution</summary>

Solve $\sigma/\sqrt n=0.25$ for $n$. Instrument A needs $(3/0.25)^2=144$ measurements, which cost 144 euros. Instrument B needs $(1/0.25)^2=16$, which cost 80 euros.

An instrument that is three times as precise replaces nine measurements, so it may cost up to nine times as much per measurement. This square is easily forgotten when one compares prices.

All this is only about random errors. If instrument A always shows 0.5 units too much, its mean settles at a wrong value, and no number of repetitions reveals it. One must know how both were calibrated.

</details>

## 3. Up two points

A party had 36% in last month's poll and has 38% in this month's. Each time 900 people were drawn at random. The newspaper writes: "The party gains two points. The standard error is only 1.6 points, so the gain is real." Find two mistakes.

<details>
<summary>Solution</summary>

The standard error of a single poll is $\sqrt{0.36\cdot0.64/900}=0.016$, as the newspaper says. But the gain is a *difference* of two polls, and both of them vary. For independent samples the variances add:

```math
\mathrm{SE}=\sqrt{\frac{0.36\cdot0.64}{900}+\frac{0.38\cdot0.62}{900}}=0.023 .
```

The second mistake is the comparison. Even with the wrong 1.6 points, a gain of 1.25 standard errors is nothing unusual. With the right 2.3 points it is only 0.88 standard errors. If nothing at all had changed among the voters, two polls would differ by 2 points or more in about 38% of the cases. The headline describes noise.

</details>

## 4. Stop when you are ahead

Somebody claims to have a coin that prefers heads. For each demonstration he tosses it until there are more heads than tails, but at most three times. Over many demonstrations he averages the share of heads and gets about 2/3. Show that a fair coin does the same. Which assumption about the mean is violated?

<details>
<summary>Solution</summary>

With probability 1/2 the first toss is heads, and he stops with the share 1. Otherwise he tosses twice more. (After tails and heads it is a tie, so he goes on.) The four possible continuations have probability 1/8 each:

| Tosses | H | THH | THT | TTH | TTT |
| --- | ---: | ---: | ---: | ---: | ---: |
| Probability | 1/2 | 1/8 | 1/8 | 1/8 | 1/8 |
| Share of heads | 1 | 2/3 | 1/3 | 1/3 | 0 |

The average is $\frac12\cdot1+\frac18\left(\frac23+\frac13+\frac13+0\right)=\frac12+\frac16=\frac23$.

That a mean is right on average was derived for a *fixed* number of observations. Here the data decide when to stop. Lucky series end early and keep their share of 1, and unlucky ones are continued. If all tosses of all demonstrations are put into one pot, the share of heads does approach 1/2, because every single toss is fair.

</details>

## 5. How many households per village

A survey in a rural region has a budget of 3,000 euros. Traveling to a village costs 100 euros, and each interview there costs 10 euros. Two households of the same village have the correlation $\rho=0.05$. Compare the plans with 1, 5, 10, 20 and 50 interviews per village by the number of independent interviews that they are worth.

<details>
<summary>Solution</summary>

With $m$ interviews a village costs $100+10m$ euros. The total number of interviews is divided by the design effect $1+(m-1)\cdot0.05$.

| Per village | Villages | Interviews | Design effect | Worth |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 27 | 27 | 1 | 27 |
| 5 | 20 | 100 | 1.2 | 83 |
| 10 | 15 | 150 | 1.45 | 103 |
| 20 | 10 | 200 | 1.95 | 103 |
| 50 | 5 | 250 | 3.45 | 72 |

The most interviews do not give the most information. Between 10 and 20 per village is best, and in this range the exact choice hardly matters. Ten seems wiser than twenty, because $\rho$ was only guessed. If the households resemble each other more than expected, the plan with more villages suffers less.

</details>

## 6. Can Chebyshev be improved?

For nine loaves of bread, Chebyshev's inequality gave a useless bound. Is the inequality simply badly made? Consider a variable $Y$ that is $-1$ or 1 with probability 1/8 each and otherwise 0. Compare $P(|Y|\geq1)$ with the bound. What do you conclude?

<details>
<summary>Solution</summary>

The mean is 0 and the variance $\frac18\cdot1+\frac18\cdot1=\frac14$. Chebyshev's inequality for $\varepsilon=1$ says $P(|Y|\geq1)\leq\frac14/1^2=\frac14$. The true probability is $\frac18+\frac18=\frac14$. The bound is reached.

So no better inequality is possible that uses only the mean and the variance. This $Y$ would violate it. In the proof two things were given away: large deviations were counted as if they were exactly $\varepsilon$, and small ones as if they were zero. For $Y$ both are true. A sharper statement needs to know more about the distribution, for example that it is nearly normal.

</details>

## 7. Pi by throwing points

A computer throws 10,000 random points into a square with side 1. A point is a hit if it lies in the quarter circle with radius 1 around one corner. There are 7,900 hits. Estimate $\pi$, give the estimated standard error, and find how many points are needed for a standard error of 0.001. Would you calculate $\pi$ in this way?

<details>
<summary>Solution</summary>

The quarter circle has the area $\pi/4$, so the share of hits estimates $\pi/4$. The estimate is $4\cdot0.79=3.16$ with the estimated standard error

```math
4\cdot\sqrt{\frac{0.79\cdot0.21}{10{,}000}}=0.016 .
```

The true value 3.1416 is 1.1 standard errors away, which is quite normal.

For a standard error of 0.001 we need $n=16\cdot\frac\pi4\left(1-\frac\pi4\right)/0.001^2\approx2.7$ million points, and for each further digit a hundred times as many. There are far better formulas for $\pi$. But the error of $1/\sqrt n$ stays the same in a problem with fifty dimensions, where most other methods of integration break down. That is where random points are worth their price.

</details>
