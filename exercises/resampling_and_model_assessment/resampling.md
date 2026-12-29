# Resampling: Exercises

These problems belong to the note [Resampling](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/resampling.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/resampling_and_model_assessment/resampling.ipynb).

## 1. Three matches

A team scored 0, 0 and 3 goals in its last three matches (invented). List the possible means of a bootstrap resample with their probabilities, and calculate the bootstrap standard error of the mean. Compare it with $s/\sqrt n$. What does the bootstrap say about the median?

<details>
<summary>Solution</summary>

Each of the three draws gives the 3 with probability $\frac13$. Of the 27 equally likely resamples, 8 contain no 3, 12 contain one, 6 contain two and 1 contains three. The means are 0, 1, 2 and 3 with these frequencies.

The variance of the three numbers with the divisor 3 is $(1+1+4)/3=2$, so the bootstrap standard error is $\sqrt{2/3}=0.82$. The usual formula has $s^2=6/2=3$ and gives $\sqrt{3/3}=1$. The bootstrap value is smaller by the factor $\sqrt{(n-1)/n}=\sqrt{2/3}$, which matters for three observations and hardly for fifty.

The median of a resample is 3 if at least two draws are 3. This happens in 7 of 27 cases (26%), otherwise it is 0. No resample has the median 1 or 2, although these are perfectly possible results for a team. The bootstrap knows only the values it has seen.

</details>

## 2. A correlation above one

A sample has the correlation 0.90. The 2.5% and 97.5% quantiles of the resampled correlations are 0.60 and 0.97. Give the percentile interval and the basic interval. What is wrong with one of them? Repeat the basic interval on the scale $z=\frac12\ln\frac{1+r}{1-r}$, where the three numbers are 0.693 (for 0.60), 1.472 (for 0.90) and 2.092 (for 0.97).

<details>
<summary>Solution</summary>

The percentile interval is 0.60 to 0.97. The basic interval is $2\cdot0.90-0.97=0.83$ to $2\cdot0.90-0.60=1.20$. No correlation is larger than 1. The basic interval assumes that the error has the same distribution wherever the true value lies, but near 1 there is little room upwards.

On the $z$ scale the limits are $2\cdot1.472-2.092=0.852$ and $2\cdot1.472-0.693=2.251$. Transformed back with $r=\frac{e^{2z}-1}{e^{2z}+1}$ they are 0.69 and 0.98.

The percentile interval is the same on both scales, since quantiles move along with the transformation. The basic interval depends on the scale, so whoever uses it has to choose one on which the scatter is about equal everywhere.

</details>

## 3. Seven tomato plants

Three of seven tomato plants were chosen by lot and got a fertilizer. They bore 12, 15 and 17 fruits, the other four 9, 10, 11 and 13. Carry out the permutation test for the difference of the means by hand, two-sided. What would the one-sided p-value be, and when may it be used?

<details>
<summary>Solution</summary>

There are $\binom73=35$ ways to choose three plants. The sum of all fruits is 87, so the sum of the three decides about the difference, and a larger sum means a larger difference. The actual sum is 44 and the difference $14.67-10.75=3.92$.

A sum of 44 or more arises only from 17, 15, 12 and from 17, 15, 13. In the other direction we need a difference of $-3.92$ or less. The three smallest, 9, 10, 11, give $10-14.25=-4.25$, and the next choice, with the sum 32, gives $-3.08$, which is not enough. So 3 of 35 divisions are as extreme, and $p=0.086$.

Here the two sides are not mirror images, because the groups differ in size. Therefore one has to count both and not double one. The one-sided value is $2/35=0.057$. It is allowed only if a harmful fertilizer was of no interest *before* the plants were counted.

</details>

## 4. Before and after

Six people train their memory. Their test results change by $3,5,2,4,6$ and $-1$ points. A student puts the six results before and the six after into one bag and shuffles all twelve. What is wrong? Do the right test by hand.

<details>
<summary>Solution</summary>

The bag ignores that the results come in pairs. People differ much more from each other than each one changes, and shuffling all twelve adds these differences to the noise.

If the training has no effect and nothing else has changed, only the labels "before" and "after" within a person are exchangeable. Swapping them changes the sign of the difference. There are $2^6=64$ patterns of signs. The actual sum is 19. A sum of at least 19 arises when all signs are positive (21) or only the 1 is negative (19), and the same holds with all signs reversed. So $p=4/64=0.06$. If the last person had also improved, it would have been $2/64=0.03$.

Even a small p-value would not prove that the *training* works. No lot decided who was tested when, and people do better at a test they know already.

</details>

## 5. No defects

A factory checks 20 devices and finds no defect. A program calculates a bootstrap interval with 100,000 resamples for the share of defects: from 0% to 0%. "So we are 95% certain that there are no defects." What went wrong, and which upper limit is justified?

<details>
<summary>Solution</summary>

Every resample of twenty good devices consists of good devices. The stand-in population contains no defect, so the bootstrap cannot imagine one.

The exact calculation is short. If the share of defects is $p$, twenty good devices occur with probability $(1-p)^{20}$. This falls below 5% when $p$ is above $1-0.05^{1/20}=0.139$. So with 95% confidence we can only say that the share is at most about 14%.

There is a handy approximation: after $n$ checks without a defect the limit is about $3/n$, here 15%, because $\ln0.05\approx-3$. To support "less than 1%" one needs about 300 devices without a defect.

</details>

## 6. What goes into the hat?

What would you resample in each case? (a) The mean mark of the pupils of a country, from 20 schools drawn at random with 25 pupils each. (b) The mean difference between the left and the right shoe size of 40 people. (c) The mean waiting time in an office, from 500 customers who came one after the other on one day. (d) The difference between the mean yields of 10 fields with and 15 without irrigation.

<details>
<summary>Solution</summary>

(a) Schools, each with its 25 pupils. Drawing from the 500 pupils would give a standard error that is far too small if schools differ.

(b) People, that is, the 40 differences. Drawing left and right shoes separately would tear the pairs apart and make the result look much less certain than it is.

(c) Blocks of customers who follow each other. When one waits long, so does the next. And all 500 belong to one day, so no resampling can tell how other days differ.

(d) Ten from the ten and fifteen from the fifteen, separately, since the sizes of the groups were fixed. Mixing the two groups is right for a permutation test, where the hypothesis says that they do not differ. The bootstrap has to keep the difference, because it wants to know how accurate it is.

</details>

## 7. Litres per hundred kilometres

A car used 8, 12 and 22 litres on trips of 100, 200 and 300 km. Estimate its consumption per 100 km and find the standard error with the jackknife. Why is the mean of the three consumptions, 8, 6 and 7.33, a different number?

<details>
<summary>Solution</summary>

All together it used 42 litres on 600 km, which is 7 litres per 100 km. Without the first trip we get $34/5=6.80$, without the second $30/4=7.50$ and without the third $20/3=6.67$. Their average is 6.99, and

```math
SE_{jack}=\sqrt{\tfrac23\left(0.19^2+0.51^2+0.32^2\right)}=0.52 .
```

For a ratio of two sums there is no exact formula like $s/\sqrt n$, and the jackknife needed just three divisions.

The mean of the three consumptions is 7.11. It gives every *trip* the same weight, while 7 gives every *kilometre* the same weight. For the cost of a year the second is right. If you ask what to expect of a randomly chosen trip, take the first.

</details>
