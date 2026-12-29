# Central Limit Theorem: Exercises

These problems belong to the note [Central Limit Theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/central_limit_theorem.ipynb).

## 1. A full elevator

An elevator is approved for 16 people or 1,250 kg. The adults who use the building weigh 75 kg on average, with a standard deviation of 15 kg. Sixteen of them get in. What is the probability that the elevator is overloaded? And why does your answer not apply to a rugby team?

<details>
<summary>Solution</summary>

The total weight of 16 people has the mean $16\cdot75=1{,}200$ kg and the standard deviation $15\sqrt{16}=60$ kg. The limit lies at

```math
z=\frac{1{,}250-1{,}200}{60}=0.83,
```

and the normal curve has 0.20 of its area above that. One full load in five is too heavy, although the average load is within the limit.

The calculation treats the passengers as 16 independent draws from all adults in the building. Rugby players are drawn from a different population with a larger mean. A family with small children is no random draw either. The factor $\sqrt{16}$ relies on chance to mix heavy and light people.

</details>

## 2. Rounding 1,200 bills

A shop rounds every bill to the nearest 5 cents. The error of one bill lies between $-2.5$ and $2.5$ cents, and all values in between are equally likely. How far can the total of 1,200 bills be off? Give the worst case and the limits that hold with probability 95%.

Then the manager remembers that every price ends in 99 cents and that most customers buy a single item. What does this change?

<details>
<summary>Solution</summary>

In the worst case every bill is rounded in the same direction, and the total is off by $1{,}200\cdot2.5=3{,}000$ cents, or 30 euros.

A uniform error with the width 5 has the standard deviation $5/\sqrt{12}=1.443$ cents. The sum of 1,200 independent errors has the mean 0 and the standard deviation $1.443\cdot\sqrt{1{,}200}=50$ cents. By the central limit theorem the total stays within $1.96\cdot50=98$ cents with probability 95%. That is less than one euro instead of 30, because the errors mostly cancel.

With prices that end in 99 the cancellation is gone. A bill for one item is always rounded *up* by 1 cent, and 1,200 such errors add up to 12 euros. The theorem describes the scatter around the mean of the errors. It does not say that this mean is zero.

</details>

## 3. Tulips in the park

Nine out of ten tulip bulbs of a certain sort flower. A park plants 400 and wants at least 350 flowers. Approximate the probability with the normal curve, once with the limit 350 and once with the continuity correction. The exact binomial value is 0.956. Under what circumstances would you distrust all three numbers?

<details>
<summary>Solution</summary>

The number of flowers has the mean $400\cdot0.9=360$ and the standard deviation $\sqrt{400\cdot0.9\cdot0.1}=6$.

Without the correction, $z=(350-360)/6=-1.67$, and the probability of being above is 0.952. "At least 350" includes the whole bar of 350, which begins at 349.5. With this limit $z=-10.5/6=-1.75$, and the probability is 0.960. The exact 0.956 lies in between. The error that is left comes from the skewness of the binomial distribution, which the correction does not touch.

All three numbers assume that the bulbs succeed or fail independently of each other. A late frost hits many bulbs at once. Then the count scatters far more than 6, and a year with 200 flowers is quite possible, which the binomial distribution practically excludes.

</details>

## 4. Forty thousand visits

A web shop has recorded how long 40,000 visits lasted. The mean is 4 minutes, the standard deviation 6 minutes. The report says: "Because of the large sample the central limit theorem applies, so 95% of the visits last between $4-1.96\cdot6$ and $4+1.96\cdot6$ minutes." What is wrong, and which sentence with 95% could the author have written?

<details>
<summary>Solution</summary>

The interval goes from $-7.8$ to 15.8 minutes. No visit lasts a negative time. A positive quantity whose standard deviation is larger than its mean has a long tail to the right. More visits show this tail more clearly and do not remove it.

The theorem speaks about the mean of the 40,000 values. Its estimated standard error is $6/\sqrt{40{,}000}=0.03$ minutes, so $4\pm1.96\cdot0.03$, from 3.94 to 4.06 minutes, is a 95% interval for the mean length of all visits. For a statement about 95% of the *visits* the author needs the 2.5% and 97.5% quantiles of the data.

</details>

## 5. How many policies are enough?

An insurer has 1,000 policies. Each brings a claim of 10,000 euros with probability 0.002 during the year, independently of the others. The insurer keeps enough money for the expected number of claims plus three standard deviations and relies on the normal value 0.0013 for the probability that this is not enough.

Find the true probability. Then use the skewness of a count of successes, $(1-2p)/\sqrt{np(1-p)}$, to decide how many policies would bring the skewness down to 0.1.

<details>
<summary>Solution</summary>

The number of claims has the mean 2 and the standard deviation $\sqrt{1{,}000\cdot0.002\cdot0.998}=1.413$. The reserve covers $2+3\cdot1.413=6.24$ claims, that is six. The binomial distribution gives seven or more the probability 0.0045, more than three times the normal value.

The skewness is $0.996/1.413=0.70$, far from the zero of the bell. For a skewness of 0.1 we need

```math
\sqrt{np(1-p)}=\frac{0.996}{0.1}=9.96,\qquad n=\frac{9.96^2}{0.002\cdot0.998}\approx49{,}700 .
```

A thousand looks like a large sample, but only about two policies bring a claim. What makes the curve fit is the number of expected *events*, here about 100, and not the number of policies.

</details>

## 6. One Poisson variable is enough

A Poisson variable with mean 25 is a single number, not a sum. Yet its distribution is close to normal. Explain this with the central limit theorem, and check it at $P(X\leq20)$, whose exact value is 0.1855. Why does the same argument not help for a mean of 0.25?

<details>
<summary>Solution</summary>

A sum of independent Poisson variables is again a Poisson variable, and the means add up. So $X$ behaves exactly like the sum of 25 independent Poisson variables with mean 1. Whether somebody actually added them does not matter.

The mean is 25 and the standard deviation $\sqrt{25}=5$. With the continuity correction

```math
P(X\leq20)\approx\Phi\left(\frac{20.5-25}{5}\right)=\Phi(-0.9)=0.1841 .
```

A variable with mean 0.25 can be split into 25 parts as well, but each part then has the mean 0.01 and is itself extremely lopsided. The splitting changes nothing about the sum. Its skewness is $1/\sqrt{0.25}=2$, against $1/\sqrt{25}=0.2$ before. For such a variable the probability of zero is 0.78, and no bell has that much in one place.

</details>

## 7. A sum of coins without a bell

Toss a fair coin again and again. The first toss wins or loses 1/2, the second wins or loses 1/4, the third 1/8, and so on. List the possible totals after three tosses with their probabilities. What is the distribution of the total after very many tosses? It is a sum of many independent terms with a finite variance. Why is it not normal?

<details>
<summary>Solution</summary>

After three tosses the total is $\pm\frac12\pm\frac14\pm\frac18$. The eight combinations give

```math
-\tfrac78,\quad-\tfrac58,\quad-\tfrac38,\quad-\tfrac18,\quad\tfrac18,\quad\tfrac38,\quad\tfrac58,\quad\tfrac78,
```

each with probability 1/8 and with equal gaps of 1/4. Every further toss splits each value into two neighbors halfway to the next ones. After $n$ tosses there are $2^n$ equally spaced and equally likely values between $-1$ and 1. In the limit the total is *uniform* on this interval.

The variances confirm it: $\frac14+\frac1{16}+\frac1{64}+\cdots=\frac13$, which is the variance of a uniform variable between $-1$ and 1.

The terms are independent but not equally large. The first toss alone contributes 1/4 of the total variance of 1/3, that is three quarters. The bell appears when many terms contribute and each of them is negligible. Here the first few decide everything, however many follow.

</details>
