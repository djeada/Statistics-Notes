# Statistical Moments: Exercises

These problems belong to the note [Statistical Moments](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/statistical_moments.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/statistical_moments.ipynb).

## 1. Three values

$X$ takes the values 0, 1 and 2 with the probabilities $0.2$, $0.5$ and $0.3$. Find the mean, the variance, the third central moment and the skewness. Which side has the longer tail?

<details>
<summary>Solution</summary>

The raw moments are $E[X]=0.5+0.6=1.1$, $E[X^2]=0.5+1.2=1.7$ and $E[X^3]=0.5+2.4=2.9$. So

```math
\sigma^2=1.7-1.1^2=0.49,\qquad\mu_3=2.9-3\cdot1.1\cdot1.7+2\cdot1.1^3=-0.048 .
```

With $\sigma=0.7$ the skewness is $-0.048/0.343=-0.14$. The left side has the slightly longer tail: 0 lies $1.1$ below the mean, and 2 only $0.9$ above it.

</details>

## 2. Change the units

Delivery times in minutes have the mean 30, the variance 25, the skewness $1.2$ and the kurtosis 5. Find these four numbers (a) in seconds, (b) for the time that is left of an hour, $60-X$ minutes.

<details>
<summary>Solution</summary>

(a) The mean is multiplied by 60 and the variance by $60^2$, which gives 1,800 seconds and 90,000 square seconds. Skewness and kurtosis are averages of powers of $Z$, which has no unit, so they stay.

(b) The mean is $60-30=30$ and the variance stays 25. $Z$ changes its sign. The third power sees that and the fourth does not, so the skewness becomes $-1.2$ and the kurtosis stays 5. What was a long tail of late deliveries is now a long tail of little time left.

</details>

## 3. An impossible report

A report on 20 patients gives a sample skewness of $4.5$ (calculated with division by $n$). Show that something is wrong. What would you suspect?

<details>
<summary>Solution</summary>

The note says that $n$ values cannot have a skewness above $(n-2)/\sqrt{n-1}$, which is $18/\sqrt{19}=4.13$ here. It is reached if 19 values are equal and one is far away.

The program may have used the corrected version. It multiplies by $\sqrt{20\cdot19}/18=1.083$, so its largest possible value is $4.47$, still less than $4.5$. So either $n$ is wrong or the number is. In any case a value close to the limit has a simple meaning: one patient differs from all others, and one should look at this patient and not at the skewness.

</details>

## 4. Late on one side

Delivery times have the mean 30 and the standard deviation 5 minutes. Nothing else is known. (a) What share lies between 20 and 40 minutes at least? (b) Chebyshev's inequality bounds the share above 40 by $\frac14$. Show that it is even at most $\frac15$. (Hint: apply his argument to $(X-30+c)^2$ and choose $c$ well.)

<details>
<summary>Solution</summary>

(a) At most $1/2^2$ lies two or more standard deviations away, so at least 75% lies between.

(b) Let $D=X-30$. For every $c>0$, $D\geq10$ implies $(D+c)^2\geq(10+c)^2$. The average of $(D+c)^2$ is $25+c^2$, so

```math
P(D\geq10)\leq\frac{25+c^2}{(10+c)^2} .
```

For $c=2.5$ this is $31.25/156.25=0.2$, and no other $c$ gives less. In general the share above $\mu+k\sigma$ is at most $1/(1+k^2)$.

It cannot be improved. Let 20% of the deliveries take 40 minutes and 80% take $27.5$. The mean is $8+22=30$, the variance $0.2\cdot100+0.8\cdot6.25=25$, and exactly one fifth takes 40 minutes.

</details>

## 5. Two normal days

On 90% of all days a price change is $N(0,1)$, on the other 10%, the nervous days, it is $N(0,9)$. Find the variance and the kurtosis of a change on a random day. How often is it more than three standard deviations from 0, compared with a normal distribution?

<details>
<summary>Solution</summary>

All means are 0, so moments can be averaged over the two kinds of day. The variance is $0.9\cdot1+0.1\cdot9=1.8$. A normal variable has the fourth moment $3\sigma^4$, hence

```math
\kappa=\frac{0.9\cdot3+0.1\cdot3\cdot81}{1.8^2}=\frac{27}{3.24}=8.3 .
```

Each day is perfectly normal, and the mixture has heavy tails. Three standard deviations are $3\sqrt{1.8}=4.02$. On a quiet day that almost never happens. On a nervous day it is only $1.34$ standard deviations, with probability $0.18$. Together this is $0.018$, against $0.0027$ for a normal distribution, almost seven times as often. Heavy tails do not need a strange law. It is enough that the standard deviation changes.

</details>

## 6. How many customers?

The insurer in the note has customers with a skewness of $-2.67$ and a kurtosis of $8.11$. How many independent customers are needed until the skewness of the total is smaller than $0.1$ in size? What is the excess kurtosis then? Which of the two dies out faster?

<details>
<summary>Solution</summary>

The skewness of a sum is $\gamma/\sqrt n$. With $\gamma=-\frac83$ we need $\sqrt n>\frac83/0.1=26.7$, so $n>711.1$, which means 712 customers. The excess kurtosis is $5.11/712=0.007$.

The kurtosis falls like $1/n$ and the skewness only like $1/\sqrt n$. So a large sum of skewed parts is first of all still a little lopsided, and that is the main error when it is treated as normal. For symmetric parts this error is missing from the start, and the approximation is good much earlier.

</details>
