# Uniform Distribution: Exercises

These problems belong to the note [Uniform Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/uniform_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/uniform_distribution.ipynb).

## 1. A tram every 15 minutes

A tram leaves every 15 minutes, and you arrive without looking at the timetable. How probable is a wait of more than 10 minutes? Which waiting time is exceeded in only one case out of five? You have already waited 5 minutes. How probable is it now that you wait at least 5 more?

<details>
<summary>Solution</summary>

The wait is uniform between 0 and 15. More than 10 minutes has the probability $5/15=\frac13$. The quantile 0.8 is $0.8\cdot15=12$ minutes.

After 5 minutes without a tram, the rest of the wait is uniform between 0 and 10. At least 5 more has the probability $\frac12$. At the start, at least 5 minutes had the probability $\frac23$. Unlike the exponential distribution, this one remembers: every minute of waiting brings the tram closer.

</details>

## 2. The middle half

Which interval around the mean of a uniform variable on $(a,b)$ contains half of the probability? How much lies within one standard deviation of the mean, and how much within two? Compare with the normal distribution.

<details>
<summary>Solution</summary>

Half of the probability needs half of the length, so the interval is $\frac{a+b}2\pm\frac{b-a}4$.

The standard deviation is $(b-a)/\sqrt{12}$. The interval of one standard deviation on both sides has the length $2(b-a)/\sqrt{12}$, a share of $1/\sqrt3=0.577$. Two standard deviations on each side would be longer than the whole range, so the share is 1. A normal distribution has 0.683 and 0.954. The uniform one has less in the middle and nothing far out.

</details>

## 3. A scale in steps of 5 grams

A kitchen scale rounds to the nearest 5 grams. (a) What is the standard deviation of the rounding error? (b) A cook weighs the same egg 12 times and takes the mean "to get a more precise value". (c) Another weighs 20 different eggs one by one and adds the results. How wrong is the total typically?

<details>
<summary>Solution</summary>

(a) The error is uniform between $-2.5$ and $2.5$ g, so the standard deviation is $5/\sqrt{12}=1.44$ g.

(b) If the scale is steady, the same egg gives the same reading 12 times, with the same error. The mean of 12 equal numbers is no better than one of them. The errors are uniform *between* eggs and not between weighings of one egg.

(c) Here the 20 errors are different and practically independent. The total has the standard deviation $\sqrt{20}\cdot1.44=6.5$ g. (Weighing all eggs together would be better still: one error of 1.44 g.)

There is a trick for (b). Put the egg into bowls of different weights, or let the scale shake a little. Then the errors change from weighing to weighing, and averaging works. Some noise can improve a measurement.

</details>

## 4. The meeting begins when all are there

Each of $n$ people arrives at a random time within the 10 minutes after the hour, uniformly and independently. The meeting begins when the last one is there. Find the distribution of the starting time and its mean. Evaluate it for 3 and for 9 people. How likely do 9 people start in the first 5 minutes?

<details>
<summary>Solution</summary>

Take 10 minutes as the unit. The last arrival is before $x$ if all are before $x$, so $F(x)=x^n$ and $f(x)=nx^{n-1}$. The mean is

```math
\int_0^1x\cdot nx^{n-1}\thinspace dx=\frac n{n+1} .
```

With 3 people the meeting starts after $7.5$ minutes on average, with 9 after 9 minutes. The first half of the interval is enough for 9 people with probability $1/2^9=0.002$.

By symmetry, the first of 9 people comes after 1 minute on average. The $n$ arrivals divide the time into $n+1$ parts, and all of them have the same mean length $\frac1{n+1}$.

</details>

## 5. Making a triangle

You need random numbers with the density $f(x)=2(1-x)$ between 0 and 1. Derive the formula that turns a uniform number $u$ into such a number. What becomes of $u=0.75$? A friend has a shorter way: "I take the smaller of two uniform numbers." Is he right?

<details>
<summary>Solution</summary>

The distribution function is $F(x)=2x-x^2=1-(1-x)^2$. Setting it equal to $u$ gives

```math
x=1-\sqrt{1-u} .
```

For $u=0.75$ this is $0.5$: three quarters of the numbers lie in the lower half.

The friend is right. The smaller of two numbers is above $x$ if both are, with probability $(1-x)^2$. So its distribution function is $1-(1-x)^2$, the same as above. Two quite different recipes can produce the same distribution. His needs two uniform numbers for one result, and ours needs a root.

</details>

## 6. The smallest of twenty p-values

If a null hypothesis is true, the p-value of a (continuous) test is uniform between 0 and 1. Somebody makes 20 independent tests in which every null hypothesis is true, and reports only the smallest p-value. Which value should we expect? How probable is it to be below $0.05$? For which limit would this probability be $0.05$?

<details>
<summary>Solution</summary>

The smallest of 20 uniform numbers has the mean $\frac1{21}=0.048$, by the same argument as in problem 4. So a "significant" result is what one should expect, not an exception. It is below $0.05$ with probability $1-0.95^{20}=0.64$.

For the limit $c$ we need $1-(1-c)^{20}=0.05$, so $c=1-0.95^{1/20}=0.00256$, practically $0.05/20$. This is the correction for [multiple comparisons](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md). Being uniform means exactly this: small p-values are neither rarer nor more frequent than others when nothing is going on.

</details>

## 7. First digits

A number between 1 and 10 is drawn in two ways: (a) uniformly, (b) as $10^U$ with $U$ uniform between 0 and 1. How probable is it in both cases that the first digit is a 1? Many lists of real numbers that extend over several powers of ten, such as the populations of towns, begin with a 1 in about 30% of all cases. Which model fits, and why might that be?

<details>
<summary>Solution</summary>

(a) The numbers from 1 to 2 are one of nine equal pieces: $\frac19=0.11$. (b) $10^U<2$ means $U<\log_{10}2=0.301$.

The second model fits. It is uniform for the logarithm: growing from 1,000 to 2,000 is as large a step as growing from 5,000 to 10,000. A town that grows by the same percentage each year spends a long time with a 1 in front, and rushes through the 9. A change of the unit, from miles to kilometers for example, only moves the logarithm and leaves the picture as it was. Under model (a) it would change. This regularity is known as *Benford's law*. It does not hold for body heights, telephone numbers or prices ending in .99.

</details>
