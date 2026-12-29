# The Law of Total Probability: Exercises

These problems belong to the note [The Law of Total Probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/total_probability.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/total_probability.ipynb).

## 1. Three machines

Three machines make 50%, 30% and 20% of the parts in a factory. Of their parts 2%, 3% and 5% are defective. (a) What share of all parts is defective? (b) Next month the machines are as good as before, but 4% of all parts are defective. Is that possible? And 6%?

<details>
<summary>Solution</summary>

(a) Weigh each rate with the share of the machine:

```math
0.02\cdot0.5+0.03\cdot0.3+0.05\cdot0.2=0.010+0.009+0.010=0.029 .
```

(b) The result is an average of 2%, 3% and 5%. With other weights it can be anything between 2% and 5%. If the third machine makes 70% of the parts and each of the others 15%, the total is $0.003+0.0045+0.035=0.0425$. So 4% may simply mean that more work was given to the third machine. A total of 6% is not possible without a change in at least one machine. Before you look for a fault, look at the weights.

</details>

## 2. Two groups that overlap

A student wants to know how many people use a certain app. She finds: 20% of those under 30, who are half of the population, and 10% of those over 25, who are 60% of it. She calculates $0.20\cdot0.5+0.10\cdot0.6=0.16$. What is wrong? What can really be said about the share?

<details>
<summary>Solution</summary>

The weights add up to 1.1, so the groups cannot be a partition. People between 25 and 30 belong to both. Everybody is in at least one group, so the overlap is $0.5+0.6-1=0.1$ of the population.

The two products are shares of the whole population: 10% are users under 30, and 6% are users over 25. Users in the overlap were counted twice. If their share is $q$, the truth is $0.16-q$. Now $q$ is at most $0.06$, because all these people are also users over 25. So between 10% and 16% use the app. To say more, she needs the rate for three groups that do not overlap: up to 25, between 25 and 30, and from 30 on.

</details>

## 3. Good and bad drivers

Of an insurer's drivers, 20% are careless and have an accident in a year with probability $0.3$. The others have one with probability $0.1$. Nobody has more than one a year, and for a given driver the years are independent.

(a) How many accidents are expected among 1,000 drivers? (b) An accident costs 5,000 euros. What price covers the costs? (c) A driver had an accident this year. How probable is one next year? (d) A competitor offers careful drivers a price of 600 euros. What happens?

<details>
<summary>Solution</summary>

(a) $0.3\cdot0.2+0.1\cdot0.8=0.14$, so 140 accidents.

(b) $0.14\cdot5000=700$ euros per driver.

(c) Split by the type of the driver. Accidents in both years have probability $0.3^2\cdot0.2+0.1^2\cdot0.8=0.018+0.008=0.026$. Given one this year, that is $0.026/0.14=0.186$. The accident did not make the driver worse. It is a hint that he belongs to the careless ones, like the white ball in the note that tells us something about the urn.

(d) A careful driver costs $0.1\cdot5000=500$ euros, so the competitor earns money at 600. All careful drivers who can show that they are careful will leave. The weights of the first insurer change from 20 and 80 to 100 and 0, and the price of 700 no longer covers costs of $0.3\cdot5000=1500$ per driver. The rates have not moved, only the mixture.

</details>

## 4. The rain forgets

If it rains on one day, it rains on the next with probability $0.6$. After a dry day the probability is $0.2$. For Monday the forecast is 30%. Find the probability of rain on Tuesday and on Wednesday. What happens in the long run, and how fast?

<details>
<summary>Solution</summary>

If $p$ is the probability of one day, the law gives for the next day

```math
0.6\thinspace p+0.2\thinspace(1-p)=0.2+0.4\thinspace p .
```

From $0.30$ we get $0.32$ on Tuesday and $0.2+0.4\cdot0.32=0.328$ on Wednesday.

A value that stays the same must satisfy $p=0.2+0.4\thinspace p$, so $p=\frac13$. Subtract this equation from the rule: the distance from $\frac13$ is multiplied by $0.4$ each day. On Monday it is $0.0333$, on Tuesday $0.0133$, on Wednesday $0.0053$. Even if it rains on Monday for certain, the distance after five days is only $\frac23\cdot0.4^5=0.007$. In this model the weather of today says almost nothing about next week, and a forecast of $\frac13$ is all that is left.

</details>

## 5. Waiting for a pattern

A fair coin is tossed until the pattern HH appears for the first time. How many tosses does it take on average? How many until HT? Guess first.

<details>
<summary>Solution</summary>

Split by the next toss. For HH let $m$ be the average from the start, and $a$ the average number still needed when the last toss was H. Each toss costs one:

```math
m=1+\frac12a+\frac12m,\qquad a=1+\frac12\cdot0+\frac12m .
```

Put the second into the first: $m=\frac32+\frac34m$, so $m=6$.

For HT the first equation is the same, but after an H another H does no harm. We still have an H and wait for the T. So $a=1+\frac12\cdot0+\frac12a$, which gives $a=2$, and then $m=1+1+\frac12m$ leads to $m=4$.

In any two given tosses, both patterns have probability $\frac14$. The difference is what a failure costs. Missing HH throws us back to the start, and missing HT does not. In a long series the HHs come in clusters (HHH contains two), and to keep the same frequency the gaps between the clusters must be longer.

</details>

## 6. The last passenger

A plane has $n$ seats and $n$ passengers with a seat each. The first has lost his boarding pass and sits down at random. Every later passenger takes the own seat if it is free, and otherwise a random free one. How probable is it that the last passenger gets the own seat? Begin with $n=2$ and $n=3$.

<details>
<summary>Solution</summary>

For $n=2$ the first passenger picks one of two seats, and the answer is $\frac12$.

For $n=3$ split by the choice of the first. With probability $\frac13$ it is his own seat, and everybody sits right. With $\frac13$ it is the last one's seat, and all is lost. With $\frac13$ it is the second one's seat. Then the second chooses between the seat of the first and that of the last, and we have the case $n=2$ again. So

```math
\frac13\cdot1+\frac13\cdot0+\frac13\cdot\frac12=\frac12 .
```

In general, if the first takes the seat of passenger $k$, all before $k$ sit right, and passenger $k$ now plays the role of the first in a smaller plane with $n-k+1$ seats. If the answer is $\frac12$ for all smaller planes, then for $n$ it is $\frac1n\cdot1+\frac1n\cdot0+\frac{n-2}n\cdot\frac12=\frac12$.

The short reason: whoever has to choose at random treats the first one's seat and the last one's seat alike. As soon as one of these two is taken, everything is decided, and each is equally likely to go first.

</details>
