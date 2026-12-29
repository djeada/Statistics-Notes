# Introduction to Probability

Three dice are thrown, and players bet on the sum. A sum of 9 can be made in six ways: 1+2+6, 1+3+5, 1+4+4, 2+2+5, 2+3+4 and 3+3+3. A sum of 10 can also be made in six ways: 1+3+6, 1+4+5, 2+2+6, 2+3+5, 2+4+4 and 3+3+4. So the two sums should come up equally often. Yet players who had watched very many games insisted that 10 comes up a little more often than 9. The puzzle was put to Galileo, who solved it in a short paper in the early 1600s.

The players were right, and the argument with the six ways was wrong. Finding the mistake takes the two ideas on which this note is built. First, say exactly what can happen. Second, ask which of these possibilities deserve the same probability.

## What can happen

Something uncertain is going to be observed: a throw of dice, the weather tomorrow, the lifetime of a lamp. We call it an *experiment*, even if it happens only once. The set of all its possible results is the *sample space* $S$, and each single result is an *outcome*. An *event* is any set of outcomes, in other words anything one could bet on.

For one die the sample space is

```math
S=\{1,2,3,4,5,6\},\qquad \text{even}=\{2,4,6\},\qquad \text{at least 5}=\{5,6\},\qquad \text{prime}=\{2,3,5\}.
```

Events are combined like sets. The union $A\cup B$ happens when at least one of the two happens, the intersection $A\cap B$ when both do, and the complement $A^c$ when $A$ does not. "Even and prime" is the single outcome 2.

The sample space does not come with the experiment. We choose it, and the choice is already part of the model. A few examples show what has to be decided.

- The number of accidents at a crossing in one month: $S$ is 0, 1, 2 and so on without end. The largest number seen so far is not a limit on what may come.
- The lifetime of a lamp: all positive real numbers. If we write down whole hours, we round. If we switch off after 10,000 hours, we learn of the surviving lamps only that their lifetime is longer. Rounding and stopping early (*censoring*) are different things and need different treatment.
- The second in which a radioactive sample first decays: D, ND, NND, NNND, ..., where N stands for a second without a decay. There are infinitely many outcomes, but they can be numbered.
- Two dice: the pairs (1,1), (1,2), ..., (6,6), where the first number belongs to the first die. That makes $6\cdot6=36$ outcomes. We could also record only the sum, and then there are eleven outcomes, from 2 to 12.

The last example is the one to look at closely.

## Probabilities of outcomes and events

When the outcomes can be listed, a probability model gives each outcome $s$ a number $P(s)\geq0$, such that all these numbers add up to 1. The probability of an event is the sum over its outcomes:

$$
P(A)=\sum_{s\in A}P(s) .
$$

If the $N$ outcomes all have the same probability, each has $1/N$, and the sum turns into counting:

$$
P(A)=\frac{\text{number of outcomes in }A}{\text{number of outcomes in }S} .
$$

This is the oldest formula of the subject, and the condition in front of it is easily forgotten. Listing outcomes does not make them equally likely. For two fair dice the 36 pairs are equally likely, because neither die prefers a face and neither knows about the other. The eleven sums are not, since they collect different numbers of pairs.

![Left: the 36 pairs of two dice with their sums, equal sums on diagonals. Right: the probabilities of the sums, rising from 1/36 for 2 to 6/36 for 7 and falling back to 1/36 for 12](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/introduction_to_probability_dice_grid.svg)

Only one pair gives 12, but six pairs give 7. Someone who works with the eleven sums and gives each $1/11$ makes no error of arithmetic. The numbers just describe a pair of dice that does not exist.

The same recipe handles a card drawn from a well shuffled deck of 52. There are 13 hearts, so $P(\text{heart})=13/52=1/4$. There are 12 face cards (jack, queen, king in four suits), so $P(\text{face card})=12/52=3/13$. And the probability of a card below 5? With 2, 3 and 4 in four suits it is $12/52=3/13$. In a game where the ace counts as 1 it is $16/52=4/13$. The event has to be fixed before the counting starts.

Often a number is attached to each outcome: the sum of the dice, the money won. Such a rule is called a *random variable*, written $X$. Its *expected value* is the average of its values, weighted with their probabilities:

$$
E(X)=\sum_{s\in S}X(s)P(s) .
$$

For the sum of two dice this is $(1\cdot2+2\cdot3+3\cdot4+\cdots+1\cdot12)/36=252/36=7$. Random variables have [their own notes](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/introduction_to_distributions.md).

When the outcomes fill an interval, such as the lifetime of the lamp, sums over single outcomes no longer work. Each exact lifetime has probability 0, and yet some lifetime will be observed. Probability 0 therefore does not mean impossible. In such models probabilities belong to intervals and areas, which is the subject of [geometric probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/geometric_probability.md).

## Counting without listing

For three dice there are $6\cdot6\cdot6=216$ ordered results. Nobody wants to list them. All we need is one principle and what follows from it.

**Multiply.** If a first choice can be made in $a$ ways and, whatever it was, a second one in $b$ ways, then there are $a\cdot b$ ways to make both. Picture a table with $a$ rows and $b$ columns.

**Orders.** Three books can be put on a shelf in $3\cdot2\cdot1=6$ orders: three choices for the first place, two for the second, one for the last. In general $n$ different things have

$$
n!=n\cdot(n-1)\cdots2\cdot1
$$

orders, called *permutations*.

**Ordered choices.** Two people sit down at a table with four chairs. The first has 4 choices and the second 3, which makes 12. For $k$ out of $n$ the product stops after $k$ factors:

$$
n(n-1)\cdots(n-k+1)=\frac{n!}{(n-k)!} .
$$

**Choices without order.** Now we only ask *which* two of the four chairs are taken. Every pair of chairs was counted twice above, once for each way to seat the two people on it. So there are $12/2=6$ pairs. In general each set of $k$ things appears in all its $k!$ orders, and we divide by that:

$$
\binom nk=\frac{n!}{k!\thinspace(n-k)!} .
$$

These are the *combinations*. A poker hand is one of $\binom{52}{5}=2{,}598{,}960$ sets of five cards.

**Orders with repetition.** How many orders do the faces 1, 4, 4 have? Paint one of the 4s red, and there are $3!=6$. Without the paint, each order appears twice, so three remain: 144, 414, 441. With three equal faces all six collapse into one. The rule is to divide by $m!$ for every group of $m$ equal things.

That last rule solves the puzzle.

![Bars for the sums 9 and 10, divided into their six combinations. Combinations with three different faces are six units wide, with a pair three units, and 3+3+3 one unit. The bar for 9 is 25 units long, the bar for 10 is 27](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/introduction_to_probability_nine_and_ten.svg)

Both sums have three combinations of different faces, worth 6 orders each. For 10, the other three contain a pair and are worth 3 orders each. For 9 only two of them do, and the third is 3+3+3, which can happen in just one way:

$$
P(9)=\frac{6+6+6+3+3+1}{216}=\frac{25}{216}\approx0.116,\qquad
P(10)=\frac{6+6+6+3+3+3}{216}=\frac{27}{216}=0.125 .
$$

A computer can afford to list everything:

```python
from collections import Counter
from itertools import product

sums = Counter(sum(roll) for roll in product(range(1, 7), repeat=3))
print(sums[9], sums[10], sum(sums.values()))
```

```text
25 27 216
```

## Who decides what is equally likely?

The six combinations of the players were a perfectly good sample space. Their mistake was to give all six the same probability. But why are the 216 ordered results the ones that are equal, and not something else? Pure thought cannot settle it. We assume that each die is symmetric and that the dice do not influence each other, and we check with real dice.

That this is a question about the world shows in a problem that looks the same. Put three balls into three cells. If the balls carry the labels a, b, c and each is thrown independently into a random cell, there are $3^3=27$ equally likely placements. If the balls look alike, we can only see how many are in each cell, and there are 10 patterns:

| Pattern | How many such patterns | Placements behind each | Probability of each, balls thrown one by one | Probability of each, patterns equally likely |
|---|--:|--:|--:|--:|
| all three in one cell | 3 | 1 | 1/27 | 1/10 |
| two in one cell, one in another | 6 | 3 | 3/27 | 1/10 |
| one in each cell | 1 | 6 | 6/27 | 1/10 |

The probability that some cell holds at least two balls is $1-6/27=7/9$ in the first model and $9/10$ in the second. The probability that the first cell is not empty is $1-(2/3)^3=19/27$ in the first and $6/10$ in the second. Marbles follow the first model, whether or not we can tell them apart. Wiping off the labels does not change how marbles fall. But photons spread over states of the same energy follow the second one, which physicists call Bose-Einstein statistics. No amount of counting could have told us that.

## What does the number mean?

We say that the probability of a 10 is $0.125$. What does this claim about the world?

The first answer is the **long run**. If the three dice are thrown again and again under the same conditions, the share of 10s approaches $0.125$. We simulated this.

![Left: in one simulated run of 100,000 throws the shares of 9s and 10s wander at first and then settle at 0.116 and 0.125. Right: in six runs the number of 10s minus the expected number wanders away from zero, up to about 200](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/introduction_to_probability_long_run.svg)

On the left, the two shares are still in the wrong order after 200 throws, with 30 nines against 21 tens. From about throw 650 on, the 10s stay in front. This run was a lucky one. The exact calculation says that after 1,000 throws the 10s lead with probability 0.71 only, and after 10,000 throws with probability 0.97. The gamblers must have been patient observers.

The right panel corrects a common misreading. The *number* of 10s does not approach its expected value. After 100,000 throws, deviations of about 100 are normal, while after 1,000 throws 10 was normal. The share settles only because we divide by $n$, and 100 out of 100,000 is less than 10 out of 1,000. Dice have no memory and never make up for a bad streak. Why the typical deviation grows like $\sqrt n$ is explained in the [note on the standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md).

The second answer is the **degree of belief**. "It will rain tomorrow with probability 70%" speaks about a single day that will never be repeated. Here the number says how strongly you expect the event, given what you know. It can be made concrete by a bet: 70% means that you find 70 cents a fair price for a ticket that pays one dollar if it rains. Two people with different knowledge may name different numbers, and neither has to be wrong. A forecaster can still be tested, by collecting all the days on which she said 70% and looking whether it rained on about 70% of them.

The two readings lead to two schools of statistics, which are compared in [Bayesian vs. frequentist](https://github.com/djeada/Statistics-Notes/blob/main/notes/extensions/bayesian_vs_frequentist.md). They do not disagree on how to calculate. Shares obey certain rules by their nature: they are never negative, and the shares of two events that exclude each other add up. That beliefs should obey the same rules is less obvious, and the note on the [axioms of probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/axioms_of_probability.md) shows what happens to someone whose beliefs do not.

## Where counting ends

Counting needs finitely many outcomes and a reason why they are equally likely. A bent coin gives no such reason, and neither do birth months, which differ in length and in the number of births. Then the probabilities must come from data or from a model of the mechanism. The formula with the sum over the outcomes still holds, only the shortcut with $1/N$ is gone.

## Questions

**1.** Two dice are thrown. What is the probability that the larger of the two numbers is 4?

<details>
<summary>Answer</summary>

Both numbers must be at most 4, which leaves $4\cdot4=16$ pairs. In $3\cdot3=9$ of them both are at most 3. So 7 pairs have 4 as their maximum, and the probability is $7/36\approx0.194$. In the grid these pairs form an L-shaped strip.

</details>

**2.** How many different words, sensible or not, can be made by rearranging the letters of STATISTICS?

<details>
<summary>Answer</summary>

There are 10 letters: S and T three times each, I twice, A and C once. Dividing the $10!$ orders by the orders within each group gives

```math
\frac{10!}{3!\thinspace3!\thinspace2!}=\frac{3{,}628{,}800}{72}=50{,}400 .
```

</details>

**3.** What is the probability that a poker hand of five cards contains exactly two aces?

<details>
<summary>Answer</summary>

All $\binom{52}{5}$ hands are equally likely. Choose two of the four aces and three of the 48 other cards:

```math
\frac{\binom42\binom{48}3}{\binom{52}5}=\frac{6\cdot17{,}296}{2{,}598{,}960}\approx0.040 .
```

The order of dealing may be ignored here, because every hand can be dealt in the same number of orders, namely $5!$. For the dice this was not so: there, 3+3+3 has fewer orders than 2+3+4.

</details>

**4.** A fair coin has shown heads ten times in a row. A friend says: "By the law of large numbers, tails must now come up more often." How does the share of heads get back to one half if the coin does not help?

<details>
<summary>Answer</summary>

The ten heads are not balanced, they are diluted. In the next 1,000 tosses we expect 500 heads, whatever happened before. The expected share of heads among all 1,010 tosses is then $510/1010\approx0.505$, and after a million further tosses the first ten no longer matter. The lead of ten heads over tails is expected to stay for ever, but it hardly counts any more.

</details>

**5.** A bag contains one red and two blue marbles. Two are taken out together. Someone lists the outcomes "red and blue" and "two blue" and gives each the probability 1/2. What is right?

<details>
<summary>Answer</summary>

Number the blue marbles. The pairs are red-blue1, red-blue2 and blue1-blue2, and by symmetry each has probability 1/3. So "red and blue" has probability 2/3. The numbers on the marbles do not have to exist. Imagining them helps to find outcomes that are equally likely.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/probability/introduction_to_probability.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/introduction_to_probability.ipynb).
