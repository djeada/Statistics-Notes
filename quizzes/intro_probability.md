# Introduction to Probability Quiz

Notes: [Introduction to Probability](../notes/probability/introduction_to_probability.md), [Axioms of Probability](../notes/probability/axioms_of_probability.md), [Conditional Probability](../notes/probability/conditional_probability.md), [Total Probability](../notes/probability/total_probability.md), [Bayes' Theorem](../notes/probability/bayes_theorem.md), [Probability Trees](../notes/probability/probability_tree.md), [Geometric Probability](../notes/probability/geometric_probability.md)

Questions about counting, the axioms, conditional probability, independence, Bayes' theorem and probability as area. All situations and numbers are made up.

#### Q. What is the probability of getting exactly **two heads** when flipping three fair coins?

* [ ] 1/8
* [ ] 1/4
* [x] 3/8
* [ ] 1/2

> **Explanation:** There are $2^3 = 8$ equally likely outcomes and $\binom{3}{2} = 3$ of them (HHT, HTH, THH) contain exactly two heads, so the probability is $3/8$.

#### Q. Two fair dice are thrown. Someone argues that the totals 11 and 12 are equally likely, because each can be made in one way only: 5+6 and 6+6. What is right?

* [x] A total of 11 is twice as likely, because it belongs to two of the 36 pairs
* [ ] The argument holds, and both totals have probability 1/36
* [ ] The argument holds, and both totals have probability 1/11
* [ ] A total of 12 is less likely, because sixes come up less often than fives

> **Explanation:** The outcomes that deserve equal probabilities are the 36 ordered pairs. The total 11 comes from (5,6) and (6,5), so it has probability $2/36$, while 12 comes from (6,6) alone and has $1/36$. Listing possibilities does not make them equally likely.

#### Q. A club has 10 members. How many ways are there to choose three of them for a team in which all have the **same role**?

* [ ] 30
* [x] 120
* [ ] 720
* [ ] 1,000

> **Explanation:** In order, there are $10 \cdot 9 \cdot 8 = 720$ choices. The same three people appear in $3! = 6$ of these orders, and for equal roles the order means nothing, so there are $720/6 = 120$ teams. With three different posts (chair, cashier, secretary) the answer would be 720.

#### Q. A fair coin is tossed more and more often. What typically happens to the distance between the **number** of heads and half the number of tosses, and to the distance between the **share** of heads and 1/2?

* [x] The first distance grows, the second one shrinks
* [ ] Both distances shrink towards zero
* [ ] The first distance shrinks, the second one grows
* [ ] Both distances stay at about the same size

> **Explanation:** The typical deviation of the number is $\sqrt{n}/2$: about 5 heads after 100 tosses and 50 after 10,000. Divided by $n$ this is 0.05 and 0.005. The share settles because we divide by $n$, and not because tails make up for earlier heads.

#### Q. Which statement is a **consequence derived from** Kolmogorov's axioms rather than one of the axioms themselves?

* [x] $P(A^c) = 1 - P(A)$ for every event $A$
* [ ] $P(A) \ge 0$ for every event $A$
* [ ] $P(S) = 1$ for the whole sample space $S$
* [ ] $P(A \cup B) = P(A) + P(B)$ for disjoint $A$ and $B$

> **Explanation:** The axioms are non-negativity, total probability 1 and additivity for disjoint events. The complement rule follows from them because $A$ and $A^c$ are disjoint and together make up $S$.

#### Q. Four forecasters each state $P(A)$, $P(B)$ and $P(A \cap B)$. Whose three numbers **contradict** the axioms?

* [ ] 0.5, 0.4 and 0
* [ ] 0.5, 0.4 and 0.4
* [x] 0.8, 0.7 and 0.4
* [ ] 0.8, 0.7 and 0.6

> **Explanation:** The union must not exceed 1. For the third forecaster it would be $0.8 + 0.7 - 0.4 = 1.1$. With these two events the overlap must be at least $0.8 + 0.7 - 1 = 0.5$ and at most 0.7. An overlap of 0 is fine for 0.5 and 0.4 (disjoint events), and so is 0.4 (B is part of A).

#### Q. A machine has 10 parts, and each fails this year with probability 0.02. **Nothing is known** about how the failures are connected. What is the largest value that the probability of at least one failure can have?

* [ ] 0.02
* [ ] 0.183
* [x] 0.20
* [ ] 1

> **Explanation:** A union is never more probable than the sum of its parts, here $10 \cdot 0.02 = 0.20$, and this is reached if no two parts ever fail in the same year. Independent failures give $1 - 0.98^{10} = 0.183$. If all parts fail together, it is only 0.02.

#### Q. A point $X$ is chosen uniformly between 0 and 1. What is true of the event that $X$ is exactly 0.5?

* [x] It has probability 0, although it can happen
* [ ] It has probability 0 and is therefore impossible
* [ ] It has a small positive probability
* [ ] It has no probability, since there is nothing to count

> **Explanation:** Every single point has length 0 and so probability 0, and still the draw will hit some point. Probability 0 is not the same as impossible. Positive probabilities belong to intervals, for example 0.1 to the interval from 0.45 to 0.55.

#### Q. You know that $P(A \mid B) = 0.8$ and nothing else about these events. Which statement is **certain**?

* [x] $P(A^c \mid B) = 0.2$
* [ ] $P(A \mid B^c) = 0.2$
* [ ] $P(B \mid A) = 0.8$
* [ ] $P(A \cap B) = 0.8$

> **Explanation:** Given $B$, the usual rules hold for the event on the left of the bar, so $A$ and its complement share the probability 1. On the right of the bar there is no such rule: $P(A \mid B^c)$ can be anything. $P(B \mid A)$ compares the overlap with another whole, and $P(A \cap B)$ would be 0.8 only if $P(B)$ were 1.

#### Q. Two cards are dealt from a full deck of 52. The first one stays face down and **nobody has seen it**. What is the probability that the second card is a heart?

* [ ] 12/51
* [ ] 13/51
* [ ] It depends on the first card, so it has no value yet
* [x] 1/4

> **Explanation:** Averaging over the unseen first card gives $\frac{1}{4} \cdot \frac{12}{51} + \frac{3}{4} \cdot \frac{13}{51} = \frac{1}{4}$, the same as for the first card. The values 12/51 and 13/51 are right as soon as we learn whether the first card is a heart.

#### Q. Which statement is true for two **independent** events A and B with positive probabilities?

* [ ] The probability of their intersection is zero
* [ ] Knowing that B occurred changes the probability of A
* [x] The probability of their intersection is the product of their probabilities
* [ ] The probability of their union is the sum of their probabilities

> **Explanation:** Independence means $P(A \cap B) = P(A)P(B)$. A zero intersection describes mutually exclusive events, which are in fact dependent when both have positive probability: if one happens, the other cannot.

#### Q. $P(A) = 0.3$, $P(B) = 0.5$ and $P(A \cap B) = 0.15$. Are A and B independent?

* [x] Yes, because $P(A \cap B) = P(A)P(B)$
* [ ] No, because $P(A \cap B)$ is not zero
* [ ] No, because $P(A) + P(B)$ is less than 1
* [ ] It cannot be decided without $P(A \cup B)$

> **Explanation:** $P(A)P(B) = 0.3 \times 0.5 = 0.15$, which equals $P(A \cap B)$, so the defining condition for independence holds. A non-zero intersection only rules out that the events are mutually exclusive.

#### Q. A and B are **independent** with $P(A) = 0.3$ and $P(B) = 0.6$. What is $P(A \cup B)$?

* [ ] 0.9
* [x] 0.72
* [ ] 0.18
* [ ] 0.82

> **Explanation:** $P(A \cup B) = P(A) + P(B) - P(A)P(B) = 0.3 + 0.6 - 0.18 = 0.72$. Simply adding (0.9) counts the overlap twice and is right only for mutually exclusive events.

#### Q. Three smoke detectors work independently, and each notices a fire with probability 0.8. What is the probability that **at least one** of them does?

* [ ] 0.512
* [ ] 0.8
* [ ] 0.96
* [x] 0.992

> **Explanation:** The opposite is easier: all three miss the fire with probability $0.2^3 = 0.008$, so at least one notices it with probability $1 - 0.008 = 0.992$. The value 0.512 is the probability that all three notice it, and 0.96 belongs to two detectors. If all three run on the same power line, their failures are not independent and the calculation is too optimistic.

#### Q. One of two coins is fair, the other has heads on **both** sides. You pick one at random and toss it, and it shows heads. What is the probability that the next toss of the same coin shows heads?

* [ ] 1/2
* [ ] 2/3
* [ ] 3/4
* [x] 5/6

> **Explanation:** Heads has probability $\frac{1}{2}(\frac{1}{2} + 1) = \frac{3}{4}$, and two heads have $\frac{1}{2}(\frac{1}{4} + 1) = \frac{5}{8}$. The ratio is $\frac{5}{6}$. The first toss does not influence the second, but it tells us something about the coin: it is now the two-headed one with probability $\frac{2}{3}$.

#### Q. Machine M1 makes 60% of a factory's parts with a 2% defect rate; machine M2 makes the other 40% with a 5% defect rate. What is the probability that a randomly chosen part is **defective**?

* [ ] 0.035
* [x] 0.032
* [ ] 0.070
* [ ] 0.020

> **Explanation:** By the law of total probability, $P(D) = 0.6 \times 0.02 + 0.4 \times 0.05 = 0.012 + 0.020 = 0.032$. The plain average of the two rates (0.035) ignores that the machines make different shares.

#### Q. In a factory, M1 makes 60% of parts (2% defective) and M2 makes 40% (5% defective). Given that a part is defective, what is the probability it came from **M2**?

* [ ] 0.40
* [ ] 0.05
* [x] 0.625
* [ ] 0.375

> **Explanation:** Of 1,000 parts, 12 defective ones come from M1 and 20 from M2, so the probability is $20/32 = 0.625$. The prior share 0.40 rises because M2 has the higher defect rate.

#### Q. Clinic A has a lower death rate than clinic B among mild cases, and also among severe cases. Over all patients together, its death rate is **higher** than that of B. How is that possible?

* [ ] It is not possible, so one of the rates must be wrong
* [x] Clinic A treats a larger share of severe cases
* [ ] Clinic A has fewer patients, so its rates are less precise
* [ ] The cases of clinic A are not independent of each other

> **Explanation:** The overall rate is a weighted average, and the weights are the shares of mild and severe cases. A clinic that gets most of the severe cases can lose more patients overall and still be better in each group (Simpson's paradox). A fair comparison gives both clinics the same mixture of patients.

#### Q. A disease affects 1% of a population. A test detects it 99% of the time and gives a false positive 5% of the time. Approximately what is the probability that a person who tests positive **has the disease**?

* [ ] 0.99
* [ ] 0.95
* [ ] 0.50
* [x] 0.17

> **Explanation:** $P(D \mid +) = \frac{0.01 \times 0.99}{0.01 \times 0.99 + 0.99 \times 0.05} = \frac{0.0099}{0.0594} \approx 0.17$. Because the disease is rare, false positives outnumber true positives five to one.

#### Q. A test is positive for 90% of the sick people and also for 90% of the healthy ones. What does a **positive result** tell you?

* [ ] You are sick with probability 0.9
* [ ] You are sick with probability 0.5
* [ ] You are probably healthy, since most people are
* [x] Nothing, you are as likely to be sick as before

> **Explanation:** The likelihood ratio is $0.9/0.9 = 1$, and multiplying the prior odds by 1 changes nothing. A result is evidence only if it is more common in one group than in the other, however often it appears among the sick.

#### Q. The odds of a fault are 1 : 99 before testing. A positive result has likelihood ratio 20. Two tests, **conditionally independent** given the state of the machine, are both positive. What is the probability of a fault?

* [ ] 0.17
* [ ] 0.29
* [x] 0.80
* [ ] 0.95

> **Explanation:** Independent evidence multiplies the odds: $1 \cdot 20 \cdot 20 : 99 = 400 : 99$, which is the probability $400/499 = 0.80$. After one positive test it is $20/119 = 0.17$. Adding the ratios instead of multiplying them gives 0.29. If the second test repeats the mistakes of the first, the result is closer to 0.17 again.

#### Q. A bag holds 5 white and 3 black marbles. Two are taken out **without putting the first one back**. What is the probability that both have the same colour?

* [ ] 0.357
* [x] 0.464
* [ ] 0.500
* [ ] 0.531

> **Explanation:** Multiply along each path of the tree and add the two paths: $\frac{5}{8} \cdot \frac{4}{7} + \frac{3}{8} \cdot \frac{2}{7} = \frac{26}{56} \approx 0.464$. The first path alone gives 0.357. The value 0.531 belongs to the experiment in which the first marble is put back.

#### Q. You throw a die again and again. A six wins the game, an odd number loses it, and after a 2 or a 4 you throw again. What is the probability of **winning**?

* [ ] 1/6
* [x] 1/4
* [ ] 1/3
* [ ] 1/2

> **Explanation:** Let $w$ be the probability of winning. The first throw gives $w = \frac{1}{6} + \frac{2}{6} w$, so $\frac{4}{6} w = \frac{1}{6}$ and $w = \frac{1}{4}$. The throws that change nothing drop out, and one of the four faces that end the game is the winning one.

#### Q. A dart lands uniformly on a round board. What is the probability that it is closer to the **centre** than to the edge?

* [ ] 1/2
* [ ] 1/3
* [x] 1/4
* [ ] $1/\pi$

> **Explanation:** The favourable points form a disk with half the radius, and that has a quarter of the area. The answer 1/2 would be right if the distance from the centre were uniform, which is another way of choosing a point "at random".

#### Q. In a game with **five** doors, one hides a car. You pick a door. The host, who knows where the car is, opens three of the other doors, all without a car, and offers you the last one. What is the probability of winning if you switch?

* [ ] 1/5
* [ ] 1/2
* [ ] 3/5
* [x] 4/5

> **Explanation:** Your first choice is right with probability $1/5$, and the host can always open three empty doors, so this stays true. In the other cases, with probability $4/5$, the car is behind the door he left closed. The answer 1/2 would be right if he had opened three doors blindly and happened to find no car.
