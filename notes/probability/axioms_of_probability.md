# Axioms of Probability

A friend who likes to talk about the weather makes three statements about the coming weekend. Rain on Saturday: 70%. Rain on Sunday: 60%. Rain on both days: 20%. Each number sounds sensible, and we have no way to check any of them. Still, something can be said without looking at the sky. No weekend can fit these numbers. The three statements contradict each other.

To see why, we need rules that probabilities must obey whatever they are about: dice, weather or illness. In 1933 Andrey Kolmogorov built the whole theory on three of them, called axioms. All other rules follow, and this note derives the ones that are used every day. At the end we return to the friend and win money from him, whatever the weather.

## Three rules

Let $S$ be the [sample space](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/introduction_to_probability.md), the set of everything that can happen. Events are subsets of $S$. A probability $P$ assigns a number to each event, such that

1. $P(A)\geq0$ for every event $A$,
2. $P(S)=1$,
3. if no two of the events $A_1,A_2,A_3,\ldots$ can happen together, then

$$
P(A_1\cup A_2\cup A_3\cup\cdots)=P(A_1)+P(A_2)+P(A_3)+\cdots
$$

Events that cannot happen together are called *disjoint* or *mutually exclusive*. The third rule is *countable additivity*: it holds for a list of events, and the list may be endless.

It helps to think of paint. One liter is spread over the sample space, and $P(A)$ is the amount that lies on $A$. An amount is never negative, all of it together is one liter, and what lies on separate pieces can be added.

The rules do not say how the paint is distributed. A fair die with $1/6$ on each face obeys them, and so does a loaded die with $1/10$ on the faces 1 to 5 and $1/2$ on the 6. Which die we have is a question for experiments. The axioms only sort out what no die could do.

## The first consequences

**The impossible event has probability 0.** Take the endless list $S,\varnothing,\varnothing,\ldots$ These events are disjoint, since the empty set shares nothing with anything, and their union is $S$. So $P(S)=P(S)+P(\varnothing)+P(\varnothing)+\cdots$, which can only be true if $P(\varnothing)=0$.

That settles a small technical point as well. The third axiom speaks of endless lists. If we have only two disjoint events $A$ and $B$, we fill up the list with empty sets, which add nothing, and get

$$
P(A\cup B)=P(A)+P(B)\qquad\text{if }A\cap B=\varnothing .
$$

A die shows 5 or 6 with probability $1/6+1/6=1/3$.

**The complement.** $A$ and "not $A$" are disjoint and together make up $S$. Hence $P(A)+P(A^c)=1$, or

$$
P(A^c)=1-P(A) .
$$

It stays dry on Saturday with probability 30%. Since $P(A^c)$ is not negative, we also learn that no probability exceeds 1. That was not among the axioms.

**Larger events are at least as probable.** If $A$ is part of $B$, then $B$ consists of $A$ and the rest $B\setminus A$, and these are disjoint. So $P(B)=P(A)+P(B\setminus A)\geq P(A)$.

**The union.** Now let $A$ and $B$ overlap. Cut $A\cup B$ into two disjoint pieces: all of $A$, and the part of $B$ outside $A$. The event $B$ itself consists of that same part and the overlap, so $P(B\setminus A)=P(B)-P(A\cap B)$. Therefore

$$
P(A\cup B)=P(A)+P(B)-P(A\cap B) .
$$

In words: adding $P(A)$ and $P(B)$ counts the overlap twice, so we take it away once. For a card that is a heart or a queen this gives $13/52+4/52-1/52=16/52=4/13$, because the queen of hearts is both.

With this formula we can catch the friend. The probability of rain on at least one of the two days would be

$$
P(\text{Sat}\cup\text{Sun})=0.7+0.6-0.2=1.1 .
$$

## How much must two events overlap?

What could the friend have said for "both days"? The union has at most probability 1, so $0.7+0.6-P(A\cap B)\leq1$, and the overlap is at least $0.3$. It is also part of each event, so it is at most $0.6$. In general

$$
P(A)+P(B)-1\leq P(A\cap B)\leq\min\bigl(P(A),P(B)\bigr),
$$

and of course the overlap is never negative either.

![Four strips of length 1 with a bar of length 0.7 for Saturday and one of length 0.6 for Sunday. With an overlap of 0.2 the Sunday bar sticks out of the strip; with overlaps of 0.3, 0.4 and 0.6 it fits](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/axioms_of_probability_weekend.svg)

The picture shows the reason. A bar of length 0.7 and one of length 0.6 do not fit side by side into a strip of length 1. They must overlap by at least 0.3. Anything from 30% to 60% can be true. The axioms cannot tell which, for that one has to know something about the weather. Let us suppose the friend meant 40%. Then it rains on at least one day with probability $0.9$, and the weekend stays dry with probability $0.1$.

Two disjoint events are the case with overlap 0. That is something else than *independent* events, for which knowing one tells nothing about the other. Disjoint events tell a great deal about each other: if one happens, the other does not. Independence belongs to [conditional probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/conditional_probability.md).

## Many overlapping events

For three events, adding the single probabilities counts every double overlap twice and the triple overlap three times. Subtracting the double overlaps repairs the first mistake but removes the triple overlap entirely, so it has to come back:

$$
P(A\cup B\cup C)=P(A)+P(B)+P(C)-P(A\cap B)-P(A\cap C)-P(B\cap C)+P(A\cap B\cap C) .
$$

This continues for any number of events: add the single ones, subtract the pairs, add the triples, subtract the groups of four, and so on. The rule is called *inclusion-exclusion*. Why does it come out right? Cut the union into disjoint pieces, according to which of the events happen. Take a piece on which exactly $m$ of them happen. It is counted $m$ times among the single events, $\binom m2$ times among the pairs, $\binom m3$ times among the triples. In total

$$
\binom m1-\binom m2+\binom m3-\cdots=1-(1-1)^m=1,
$$

because the binomial formula gives $(1-1)^m=1-\binom m1+\binom m2-\cdots$. Each piece is counted exactly once, which is what the third axiom asks for.

Here is what the rule can do. Eight guests leave a party in the dark, and each takes a hat at random. What is the probability that at least one of them gets their own? Let $A_i$ be the event that guest $i$ does. For a given group of $k$ guests, all of them get their own hats in $(8-k)!$ of the $8!$ orders, since only the other hats can still be mixed. There are $\binom8k$ such groups. So the sum over all groups of size $k$ is

$$
\binom8k\frac{(8-k)!}{8!}=\frac1{k!},
$$

and inclusion-exclusion gives

$$
P(\text{at least one})=1-\frac1{2!}+\frac1{3!}-\frac1{4!}+\cdots-\frac1{8!}\approx0.6321 .
$$

![The partial sums for eight hats jump from 1 to 0.5 to 0.667 to 0.625 and then stay near 0.632](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/axioms_of_probability_hats.svg)

The sums are alternately too large and too small. (That holds in general when one stops early, and it can be used to bound a probability.) After a few terms hardly anything changes, so the number of guests is almost irrelevant. With 3 guests the probability is $2/3$, with 5 it is $19/30\approx0.633$, and for ever more guests it approaches $1-1/e\approx0.632$, where $e\approx2.718$ is Euler's number. A computer confirms the small cases by trying all orders:

```python
from itertools import permutations

for n in (3, 5, 8):
    orders = list(permutations(range(n)))
    hits = sum(any(guest == hat for guest, hat in enumerate(o)) for o in orders)
    print(n, hits, len(orders), round(hits / len(orders), 4))
```

```text
3 4 6 0.6667
5 76 120 0.6333
8 25487 40320 0.6321
```

Often the overlaps are unknown. Stopping after the first step still gives something useful:

$$
P(A_1\cup A_2\cup\cdots\cup A_n)\leq P(A_1)+P(A_2)+\cdots+P(A_n) .
$$

If a machine has 20 parts and each fails this year with probability at most 0.1%, then something fails with probability at most 2%, no matter how the failures are connected. The same inequality protects a researcher who makes [many tests at once](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md).

## What "for ever" means

Throw a die until the first six. Will it come? Let $A_n$ be the event that there is a six among the first $n$ throws. Of the $6^n$ equally likely results, $5^n$ have no six, so

$$
P(A_n)=1-\left(\frac56\right)^n .
$$

That is $0.518$ for 4 throws, $0.838$ for 10 and $0.990$ for 25. "A six comes at some time" is the union of all these events. We would like to say that its probability is the limit of the $P(A_n)$, which is 1. But this is a statement about infinitely many throws, and it needs a proof.

![Bars for the probability of a six within n throws. Each bar consists of the previous bar and a smaller new piece, and the heights approach 1](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/axioms_of_probability_growing.svg)

The events grow: $A_1\subseteq A_2\subseteq A_3\subseteq\cdots$ Look only at what is new in each step. Let $B_1=A_1$ and $B_n=A_n\setminus A_{n-1}$. In the example, $B_n$ says that the first six comes with throw $n$. These new pieces (blue in the figure) are disjoint. The first $n$ of them make up $A_n$, and all of them together make up the union. So by the third axiom

$$
P\Bigl(\bigcup_nA_n\Bigr)=P(B_1)+P(B_2)+P(B_3)+\cdots .
$$

An endless sum is by definition the limit of its partial sums, and the $n$-th partial sum is $P(A_n)$. Hence, for growing events,

$$
P\Bigl(\bigcup_nA_n\Bigr)=\lim_{n\to\infty}P(A_n) .
$$

This is the *continuity* of probability. Taking complements gives the version for shrinking events: the probability of their intersection is the limit of their probabilities.

So a six comes at some time with probability 1, and "never a six" has probability 0. It is not empty, though. The sequence 1, 1, 1, ... is one of its outcomes. Probability 0 does not mean impossible, and probability 1 does not mean that there are no exceptions.

## What goes wrong without the rules

**Without additivity one loses money.** The friend stands by his 70%, 60% and 20%. He is ready to buy or sell tickets at these prices. A Saturday ticket costs 70 cents and pays one dollar if it rains on Saturday, and likewise for the others. We sell him a Saturday ticket and a Sunday ticket, and we buy a ticket for "both days" from him. That brings us $0.70+0.60-0.20=1.10$ dollars. Now let the weekend come.

| Weekend | We pay for Saturday and Sunday | We receive for "both" | Our profit |
|---|--:|--:|--:|
| dry | 0 | 0 | 1.10 |
| rain on one day | 1 | 0 | 0.10 |
| rain on both days | 2 | 1 | 0.10 |

We win in every case, without knowing anything about the weather. Had he asked 40 cents for the last ticket, we would have received only 90 cents and lost 10 whenever it rained. This is no accident. A theorem that goes back to Bruno de Finetti in the 1930s says that prices for finitely many events are safe from such a sure loss exactly when they obey the axioms. It is a good reason to let degrees of belief follow the same rules as frequencies.

**Without the endless list one gets absurd limits.** Could we demand the third axiom for finitely many events only? Then there could be a "random positive whole number" without any preference, for which each number has the same probability. With the full axiom there is none. If each number had the probability $c>0$, the sum would be infinite, and with $c=0$ it would be 0. It should be 1.

That may look like a loss, but such a number would behave strangely. Every single number has probability 0. So "at most $n$" has probability 0 for every $n$, although these events grow to an event with probability 1. Continuity fails. Now draw two such numbers, neither influencing the other. Whatever the first one is, the second is larger with probability 1, since only finitely many numbers are not. With equal right, the first is larger than the second. We gladly give up the uniform choice from all whole numbers.

**More than a list is too much.** A point chosen uniformly between 0 and 1 hits any given point with probability 0, and yet it lies somewhere. This is no contradiction. The points of an interval cannot be written as a list, not even an endless one, so the third axiom does not say that their probabilities may be added. For the same reason one cannot give a probability to every conceivable subset of the interval. Textbooks therefore fix a collection of admissible events, a *sigma-algebra*. All intervals belong to it, and everything that can be built from them by complements and countable unions. In practice one never meets another set.

## Questions

**1.** A number from 1 to 1,000 is drawn at random. What is the probability that it is divisible by 2, by 3 or by 5?

<details>
<summary>Answer</summary>

There are 500 multiples of 2, 333 of 3 and 200 of 5. The overlaps are the multiples of 6 (166), of 10 (100) and of 15 (66), and those of 30 (33). So $500+333+200-166-100-66+33=734$, and the probability is $0.734$.

</details>

**2.** In a famous experiment, Amos Tversky and Daniel Kahneman described a woman named Linda, who as a student was concerned with questions of discrimination. Most people judged "Linda is a bank teller and active in the feminist movement" as more probable than "Linda is a bank teller". Which rule does this break?

<details>
<summary>Answer</summary>

Larger events are at least as probable. Every woman who is a bank teller and a feminist is a bank teller, so the first event is part of the second. Additional details make a story more convincing, but never more probable.

</details>

**3.** Someone sells and buys tickets at 50 cents for "team A wins" and at 40 cents for "team A does not win". Each pays one dollar. What do you do?

<details>
<summary>Answer</summary>

Buy both. They cost 90 cents and exactly one of them pays, so the profit is 10 cents in every case. The prices violate the complement rule. If they added up to more than one dollar, you would sell both.

</details>

**4.** Three safety devices work with probability 0.9 each. Nothing is known about how their failures are connected. What can be said about the probability that all three work?

<details>
<summary>Answer</summary>

At least one fails with probability at most $0.1+0.1+0.1=0.3$, so all three work with probability at least $0.7$. This is reached if no two of them ever fail together. The upper limit is $0.9$, when they always fail together. If the failures were independent, it would be $0.9^3=0.729$.

</details>

**5.** Each of the events $A_1,A_2,A_3,\ldots$ has probability 1. What is the probability that all of them happen?

<details>
<summary>Answer</summary>

It is 1. The complements all have probability 0. Their union has at most the sum of these probabilities, which is 0. By continuity this remains true for an endless list. For more events than a list can hold this is false. If $X$ is uniform on the interval from 0 to 1, then for each fixed $x$ the event $X\neq x$ has probability 1, but it is impossible that all of them happen.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/probability/axioms_of_probability.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/axioms_of_probability.ipynb).
