# Quizzes on Probability

Each card asks one question about probability. Try to answer it in your own words, with a small example, before you open it.

## Counting

<details>
<summary>When may you calculate a probability as "favourable outcomes divided by possible outcomes"?</summary>

Only if all the outcomes you list are equally likely. For two dice the 36 ordered pairs are, so a total of 11, made by (5,6) and (6,5), has probability $2/36$. The eleven totals from 2 to 12 are not equally likely, although they are a complete list too.

</details>

<details>
<summary>Why does the number of combinations have k! in the denominator?</summary>

Choosing $k$ of $n$ things one after another can be done in $n(n-1)\cdots(n-k+1)$ ways, and this counts each group once for every order of its $k$ members. Dividing by $k!$ leaves the groups. For 2 of 4 chairs there are $4 \cdot 3 = 12$ ordered choices and $12/2 = 6$ pairs.

</details>

## Axioms

<details>
<summary>What are the three axioms of probability?</summary>

No probability is negative, the whole sample space has probability 1, and the probabilities of events that cannot happen together add up, even for an endless list of events. Everything else follows, for example $P(A^c) = 1 - P(A)$.

</details>

<details>
<summary>Rain has probability 0.7 on Saturday and 0.6 on Sunday. What can you say about rain on both days?</summary>

It has a probability between $0.7 + 0.6 - 1 = 0.3$ and $0.6$. With less overlap the probability of rain on at least one day, $P(A) + P(B) - P(A \cap B)$, would exceed 1. The axioms alone cannot tell more.

</details>

<details>
<summary>How can you bound the probability that at least one of many things goes wrong?</summary>

It is at most the sum of the single probabilities, whatever the connection between the events. If each of 20 parts fails with probability at most 0.001, some part fails with probability at most 0.02. This bound is the reason why the Bonferroni correction works.

</details>

## Conditional Probability

<details>
<summary>What is conditional probability?</summary>

It is the probability of $A$ among the cases in which $B$ happens:

$P(A \mid B) = \dfrac{P(A \cap B)}{P(B)}$

A total of 8 with two dice has probability $5/36$. If the first die shows 3, only one of six pairs gives 8, and the probability is $1/6$.

</details>

<details>
<summary>How do you calculate the probability that two dependent events both occur?</summary>

Multiply the probability of the first by the probability of the second given the first, $P(A \cap B) = P(A)P(B \mid A)$. Two aces drawn without putting the first one back have probability $\frac{4}{52} \cdot \frac{3}{51} = \frac{1}{221}$.

</details>

<details>
<summary>Why are P(A given B) and P(B given A) different numbers?</summary>

Both have $P(A \cap B)$ in the numerator, but they compare it with different wholes. If the first of two dice shows 3, the total is 8 with probability $1/6$. If the total is 8, the first die shows 3 with probability $1/5$.

</details>

<details>
<summary>In the Monty Hall game, why does it matter that the host knows where the car is?</summary>

A host who knows must open the one empty door if you picked wrongly, which happens in two of three games, and so switching wins with probability $2/3$. If he opens a door blindly and it happens to be empty, the probability is $1/2$. The condition is everything you observed, including how it came about.

</details>

## Joint Probability

<details>
<summary>What is joint probability?</summary>

It is the probability that several events happen together, written $P(A \cap B)$. It is never larger than the smaller one of $P(A)$ and $P(B)$, because "A and B" is a part of each.

</details>

<details>
<summary>When is the joint probability simply the product of the single probabilities?</summary>

Exactly when the events are independent, as for two sixes with two dice, $\frac{1}{6} \cdot \frac{1}{6} = \frac{1}{36}$. If two pumps fail with probability 0.01 each, both fail with probability 0.0001 only if nothing connects them. A shared power line can make it many times more.

</details>

## Marginal Probability

<details>
<summary>What is marginal probability?</summary>

It is the probability of one event or variable alone, whatever the other ones do. From a joint distribution one gets it by adding over the other variable, $P(X = x) = \sum_y P(X = x, Y = y)$. In a table these sums stand in the margins, hence the name.

</details>

<details>
<summary>Do the marginal probabilities determine the joint distribution?</summary>

No. Two coins that are each fair may be tossed independently, and then two heads have probability $1/4$. They may also be glued together, and then it is $1/2$, with the same marginals. Only together with independence do the marginals fix everything.

</details>

## Independence

<details>
<summary>What does it mean for two events to be independent?</summary>

Learning that one happened does not change the probability of the other. The definition is $P(A \cap B) = P(A)P(B)$. With two dice, "the total is 7" is independent of "the first die shows 3", but "the total is 8" is not.

</details>

<details>
<summary>Can two events with positive probability be both disjoint and independent?</summary>

No. Disjoint events cannot happen together, so $P(A \cap B) = 0$, while independence would require the positive number $P(A)P(B)$. If one of two disjoint events happens, we know that the other does not.

</details>

<details>
<summary>How do you find the probability of at least one success in several independent trials?</summary>

Go through the opposite: no success at all in $n$ trials has probability $(1-p)^n$. For at least one six in 4 throws of a die this gives $1 - (5/6)^4 \approx 0.518$. Adding $4 \cdot \frac{1}{6}$ counts the throws with several sixes more than once.

</details>

<details>
<summary>What is conditional independence?</summary>

$A$ and $B$ are independent once $C$ is known, $P(A \cap B \mid C) = P(A \mid C)P(B \mid C)$. Two tosses of a known coin are independent. If we do not know whether we hold a fair or a bent coin, a head makes the next head more likely, because it tells us something about the coin.

</details>

## Law of Total Probability

<details>
<summary>What is the Law of Total Probability?</summary>

If exactly one of the cases $B_1, \dots, B_n$ always happens, the probability of $A$ is the average over the cases, weighted with how common they are:

$P(A) = P(A \mid B_1)P(B_1) + \cdots + P(A \mid B_n)P(B_n)$

If machine 1 makes 60% of the parts with 2% defects and machine 2 makes 40% with 5%, then $0.6 \cdot 0.02 + 0.4 \cdot 0.05 = 0.032$ of all parts are defective.

</details>

<details>
<summary>How can Ben be late less often than Anna, although he is worse in every kind of weather?</summary>

The totals are weighted averages, and the weights differ: Ben's town has more dry days. This reversal is called Simpson's paradox. To compare the people and not the towns, calculate both totals with the same weather.

</details>

## Bayes' Theorem

<details>
<summary>What is Bayes' Theorem?</summary>

It turns a conditional probability around, from how probable the evidence $B$ is under $A$ to how probable $A$ is given the evidence:

$P(A \mid B) = \dfrac{P(B \mid A) P(A)}{P(B)}$

$P(A)$ is called the prior, $P(B \mid A)$ the likelihood and $P(A \mid B)$ the posterior.

</details>

<details>
<summary>A test finds 95% of the sick and wrongly reports 5% of the healthy. 2% of the people are sick. What does a positive result mean?</summary>

Of 1,000 people 20 are sick, and 19 of them test positive. So do 49 of the 980 healthy ones. A positive person is therefore sick with probability $19/68 \approx 0.28$. The healthy people are so many that their few errors outnumber the sick.

</details>

<details>
<summary>What is the odds form of Bayes' Theorem?</summary>

The odds after the evidence are the odds before, times the likelihood ratio. A result that is positive for 95% of the sick and 5% of the healthy has the ratio $0.95/0.05 = 19$ and turns odds of $1:49$ into $19:49$. Evidence is strong if it is much more common under one explanation than under the other.

</details>

<details>
<summary>When are two positive tests worth less than Bayes' Theorem seems to say?</summary>

When the second test tends to repeat the errors of the first. Multiplying both likelihood ratios requires that the results are independent among the sick and also among the healthy. A second test of another type, with other reasons to fail, is worth more.

</details>
