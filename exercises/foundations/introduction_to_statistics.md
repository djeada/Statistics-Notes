# Introduction to Statistics: Exercises

These problems belong to the note [Introduction to Statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/introduction_to_statistics.md). The [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/foundations/introduction_to_statistics.ipynb) lets you repeat its surveys on the computer.

## 1. The running club's table

A running club keeps a table with these columns: bib number, shirt size (S, M, L, XL), number of races so far, time over 5 km in seconds, finishing place, postcode. What type is each variable? And which of these sentences make sense?

(a) "The mean shirt size is 2.3." (b) "At least half of the members wear L or XL." (c) "The runner in place 4 was twice as slow as the runner in place 2." (d) "Anna needed 10% less time than Ben." (e) "The mean bib number of the women is lower than that of the men."

<details>
<summary>Solution</summary>

Bib number and postcode are nominal: names made of digits. Shirt size and finishing place are ordinal. The number of races is numerical and discrete, the time numerical and continuous, although it is recorded in whole seconds.

(b) and (d) make sense. An order is enough for (b), and times have a real zero, so that ratios mean something. (a) pretends that the step from S to M is as large as the step from L to XL. (c) treats places like times. The runner in place 4 may have arrived one second after the runner in place 2. (e) says something only if the numbers were given out in some order, for example by date of registration.

</details>

## 2. Which way does it lean?

Each of these numbers is biased. Say why, and whether it is probably too high or too low.

(a) A bank reports the mean return over ten years of all its funds that exist today. (b) A radio station asks listeners to call in and say whether the new parking fee is a scandal. (c) A tailor measures a table of 150 cm with a cloth tape that has stretched by 2%. (d) A doctor asks patients how many glasses of wine they drink in a week.

<details>
<summary>Solution</summary>

(a) Too high. Poor funds are closed or merged into others, so the survivors look better than the typical fund that a customer could have bought ten years ago (survivorship bias).

(b) The share of angry people is too high. Those who do not mind the fee do not bother to call.

(c) Too low. On a stretched tape the marks lie further apart, so fewer of them fit along the table. It reads $150/1.02=147.1$ cm (measurement bias), and repeating the measurement does not help.

(d) Probably too low, because people like to please their doctor. This is measurement bias too.

</details>

## 3. Two tables, two answers

In a random sample of 200 adults, those who exercise have a lower resting pulse:

| | exercise: number | mean pulse | no exercise: number | mean pulse |
|---|--:|--:|--:|--:|
| under 50 | 80 | 64 | 20 | 66 |
| 50 and over | 20 | 72 | 80 | 74 |

Compare the mean pulse of all who exercise with that of all who do not, and then within each age group. Why do the answers differ? Is the second one the effect of exercise? (The data are invented.)

<details>
<summary>Solution</summary>

Together, those who exercise have a mean of $(80\cdot64+20\cdot72)/100=65.6$, the others $(20\cdot66+80\cdot74)/100=72.4$. The difference is 6.8 beats per minute. Within each age group it is only 2.

Age is a confounder. The older people have a higher pulse, and most of them do not exercise. So the first comparison is mostly one between young and old, and 4.8 of the 6.8 beats come from that.

The second comparison is fairer, but still no proof. Somebody with a weak heart may avoid exercise for that very reason. The sample was drawn at random, which lets us speak about all adults. Exercise was not assigned at random, so we cannot speak about causes.

</details>

## 4. The silent six hundred

A town asks 1,000 randomly chosen inhabitants whether it should build a swimming pool. Only 400 answer, and 260 of them say yes. The council reports "65% in favour".

(a) What can be said about the 1,000 people without assuming anything about the silent ones? (b) The town now picks 60 of the 600 silent people at random and visits them until all have answered. 21 say yes. What is the estimate now?

<details>
<summary>Solution</summary>

(a) If all 600 silent people are against the pool, 26% of the 1,000 are in favour. If all are for it, it is $860/1000$ or 86%. The data allow everything in between, and the 65% assumes that the silent people think like the others.

(b) Among the 60 visited people the share is $21/60=0.35$. They are a random sample of the silent group, so they may speak for it:

```math
\frac{260+0.35\cdot600}{1000}=\frac{260+210}{1000}=0.47 .
```

This is an estimate of the parameter $p$, the share of supporters in the whole town. The majority is gone. People who want a pool had a reason to answer. Sixty visits did what another 10,000 letters could not have done. The 47% has a sampling error of its own, mainly because 60 people stand for 600.

</details>

## 5. Every twentieth name

A school has 1,000 pupils in 50 classes of 20. In the register the classes follow one another, and in each class the class speaker comes first. To estimate the share of speakers, somebody picks a random start between 1 and 20 and then takes every 20th name. What results are possible, and with which probabilities? Is the method biased? Is it good?

<details>
<summary>Solution</summary>

With start 1 (probability $1/20$) the sample consists of the 50 speakers, and the estimate is 1. With any other start it contains no speaker, and the estimate is 0. The average over all starts is

```math
\frac1{20}\cdot1+\frac{19}{20}\cdot0=0.05 .
```

This is the true share, $50/1000$. So the method is unbiased, and it is useless, because no single result is anywhere near the truth. The interval of 20 fits exactly the rhythm of the list. Shuffling the register first would cure it. For a question that has nothing to do with the position in the class, such as the way to school, the same sample would be fine.

</details>

## 6. Twelve plots by the river

An agronomist wants to test a fertilizer. She has 12 plots and draws 6 of them by lot. Four of the plots lie near the river, where everything grows better.

(a) How many assignments are possible? (b) What is the probability that all four river plots get the same treatment? (c) How can she rule that out and still draw lots, and how many assignments are left?

<details>
<summary>Solution</summary>

(a) $\binom{12}{6}=924$, all equally likely.

(b) If all four river plots are fertilized, the other two fertilized plots come from the remaining eight: $\binom82=28$ ways. There are just as many ways to have no river plot fertilized. The probability is $56/924=0.061$, about one in sixteen. In that case the fertilizer and the river could not be told apart.

(c) She can draw lots separately: 2 of the 4 river plots and 4 of the 8 dry ones. That leaves $\binom42\binom84=6\cdot70=420$ assignments, and in each of them the river helps both groups equally. What she knows about the plots she need not leave to luck.

</details>

## 7. Waiting for the bus

A bus is supposed to come every 10 minutes. In fact the gaps alternate between 5 and 15 minutes. The company says: "The mean gap is 10 minutes, so you wait 5 minutes on average." You arrive at a random moment. How long do you wait on average? Express the result by the mean $\mu$ and the variance $\sigma^2$ of the gaps.

<details>
<summary>Solution</summary>

A long gap catches more passengers. In every 20 minutes, 15 belong to the long gap, so you arrive in it with probability $3/4$. Within a gap you wait half of it on average:

```math
\frac34\cdot7.5+\frac14\cdot2.5=6.25\ \text{minutes}.
```

In general, a gap of length $x$ is met with a probability proportional to $x$. That is the gym door of the note, and there the mean was $\mu+\sigma^2/\mu$. You wait half of it:

```math
\frac12\left(\mu+\frac{\sigma^2}{\mu}\right)=\frac12\left(10+\frac{25}{10}\right)=6.25 .
```

The company is right only if $\sigma^2=0$, when all gaps are equal. If $\sigma^2>\mu^2$, you even wait longer on average than the mean gap. The company averages over gaps, the passengers over minutes.

</details>
