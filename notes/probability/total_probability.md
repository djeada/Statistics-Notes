# The Law of Total Probability

Anna cycles to work. On dry days she is late with probability 5%, on rainy days with 20%, and on snowy days with 50%. How often is she late?

The three numbers do not answer the question. In a place where it snows all year, it would be 50%. We also need to know how common each kind of day is. Say that in her town 60% of the days are dry, 30% rainy and 10% snowy (all these numbers are made up). In 100 days there are then about 60 dry ones with 3 delays, 30 rainy ones with 6 delays, and 10 snowy ones with 5 delays. That makes 14 delays, or 14%.

This small calculation is the whole law. When a probability is hard to find directly, split the world into cases, answer the question in each case, and average, giving each case the weight it has.

![A square of width 1 divided into columns for dry, rainy and snowy days with widths 0.6, 0.3 and 0.1, filled up to 5%, 20% and 50%. A dashed line at 14% marks the average height](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/total_probability_anna.svg)

In the picture every column is as wide as its case is probable, and it is filled up to the probability of being late. A probability is then an area. If we level the colored columns off like sand, they come to rest at the height of the dashed line, 14%.

## The law and its proof

The cases must form a *partition*. Exactly one of the events $B_1,B_2,\ldots,B_n$ happens, whatever the outcome. In other words, no two of them can happen together, and together they cover everything. Then for every event $A$

$$
P(A)=P(A\mid B_1)P(B_1)+P(A\mid B_2)P(B_2)+\cdots+P(A\mid B_n)P(B_n) .
$$

For the proof, cut $A$ along the borders of the cases. The pieces $A\cap B_1,\ldots,A\cap B_n$ are disjoint, and together they are $A$, since every outcome lies in one of the cases. So [additivity](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/axioms_of_probability.md) gives $P(A)=P(A\cap B_1)+\cdots+P(A\cap B_n)$. By the [multiplication rule](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/conditional_probability.md), each piece is $P(A\cap B_i)=P(A\mid B_i)P(B_i)$. That is all. Cases with probability 0 can be left out, and an endless list of cases is allowed too, because additivity holds for lists.

With Anna's numbers:

$$
P(\text{late})=0.05\cdot0.6+0.20\cdot0.3+0.50\cdot0.1=0.03+0.06+0.05=0.14 .
$$

Both conditions matter. If "rain" and "snow" were not exclusive, days with both would be counted twice. If foggy days had been forgotten, the weights would not add up to 1 and the result would be too small. A look at the sum of the weights finds most of these mistakes.

The same argument works for averages. If Anna's mean delay is 2 minutes on dry days, 5 in the rain and 20 in the snow, then over all days it is $2\cdot0.6+5\cdot0.3+20\cdot0.1=4.7$ minutes.

## The weights decide

The result is a weighted average of the rates, so it always lies between the smallest and the largest of them. Where it lies depends on the weights. The plain average of 5%, 20% and 50% is 25%, and it would be right only if all three kinds of weather were equally common.

Ben lives in another town and is less careful. He is late on 6% of the dry, 25% of the rainy and 60% of the snowy days. In any weather Anna does better. But his town has 90% dry, 8% rainy and 2% snowy days:

$$
0.06\cdot0.90+0.25\cdot0.08+0.60\cdot0.02=0.054+0.020+0.012=0.086 .
$$

![The same kind of picture for Ben. The dry column takes up nine tenths of the width, and the average height is only 8.6%, below Anna's 14%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/total_probability_ben.svg)

Ben is late less often than Anna, although he is worse in every kind of weather. Such a reversal is known as *Simpson's paradox*. Nothing is wrong with the arithmetic. The two totals mix a difference between the people with a difference between the towns. To compare the people, give them the same weather. In Ben's town Anna would be late with probability $0.05\cdot0.90+0.20\cdot0.08+0.50\cdot0.02=0.071$, less than Ben's $0.086$. This is called *standardization*, and the course lesson on [Simpson's paradox](https://github.com/djeada/Statistics-Notes/blob/main/course/05-sampling-bias-and-simpson-s-paradox/theory.md) treats it with real questions in mind.

Notice what that last step assumed: that Anna's rates come along when she moves. Perhaps her 20% in the rain has to do with one flooded road in her town. The law is a theorem, but it is only as good as the rates and weights we put in, and both must belong to the situation we ask about.

## Splitting by what happens first

In many problems the natural cases are the results of the first step.

A bag holds 3 red, 4 blue and 5 green balls. Two are drawn without putting the first one back. How probable is it that the *second* is red? Split by the first ball. If it was red, 2 of the remaining 11 are red, otherwise 3 of 11:

$$
P(\text{second red})=\frac2{11}\cdot\frac3{12}+\frac3{11}\cdot\frac4{12}+\frac3{11}\cdot\frac5{12}=\frac{33}{132}=\frac14 .
$$

That is the same as for the first ball, $3/12$, and it has to be. If the balls are laid out in random order, no ball prefers any place, so the second place gets a red ball as often as the first. Still, the two draws are not independent. After a red ball the next one is red with probability $2/11\approx0.18$ instead of $0.25$. As long as we have not looked at the first ball, both cases are still mixed.

**Craps.** Here is a game where the split does real work. Two dice are thrown. On a sum of 7 or 11 the player wins at once, on 2, 3 or 12 he loses at once. Any other sum becomes his "point". He then throws until either the point comes again, and he wins, or a 7 comes, and he loses. What is the probability of winning?

There is no limit to how long a game can last, but the first throw divides it into manageable cases. Suppose the point is 4. Let $w$ be the probability of winning from here. The next throw is a 4 with probability $3/36$, and he wins. It is a 7 with probability $6/36$, and he loses. In all other cases, with probability $27/36$, nothing has changed, and he is exactly where he was. So the law, applied to the next throw, reads

$$
w=\frac3{36}\cdot1+\frac6{36}\cdot0+\frac{27}{36}\cdot w .
$$

The unknown is on both sides. Solving for it gives $w=\frac3{36}/\frac9{36}=\frac13$. The throws that change nothing drop out, and only the ratio of 4s to 7s matters. In the same way the point 5 has $w=\frac4{4+6}=\frac25$ and the point 6 has $w=\frac5{5+6}=\frac5{11}$. The points 8, 9 and 10 repeat these values.

| First throw | Probability | Wins with | Product |
|---|--:|--:|--:|
| 7 or 11 | 8/36 | 1 | 0.2222 |
| 2, 3 or 12 | 4/36 | 0 | 0 |
| 6 or 8 | 10/36 | 5/11 | 0.1263 |
| 5 or 9 | 8/36 | 2/5 | 0.0889 |
| 4 or 10 | 6/36 | 1/3 | 0.0556 |

![Columns for the eleven sums of the first throw, as wide as they are probable and as high as the chance of winning. The average height is 0.493](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/total_probability_craps.svg)

The rounded products add up to 0.4930. A few lines give the exact sum:

```python
from fractions import Fraction

p = {s: Fraction(6 - abs(s - 7), 36) for s in range(2, 13)}


def wins(first):
    if first in (7, 11):
        return 1
    if first in (2, 3, 12):
        return 0
    return p[first] / (p[first] + p[7])


total = sum(p[s] * wins(s) for s in p)
print(total, round(float(total), 4))
```

```text
244/495 0.4929
```

The player wins with probability 0.4929. For each dollar he bets he loses $1-2\cdot0.4929\approx0.014$ dollars on average. That is a small tax, but nobody escapes it by patience.

## Many cases

There are 11 urns with 10 balls each. Urn 0 has no white ball, urn 1 has one, and so on up to urn 10 with ten. We pick an urn at random and draw a ball. Each urn has the weight $1/11$, so

$$
P(\text{white})=\frac1{11}\left(\frac0{10}+\frac1{10}+\cdots+\frac{10}{10}\right)=\frac12 .
$$

With $n+1$ urns the result is the same. Pair urn $i$ with urn $n-i$: their shares of white add up to 1, so every pair has the average one half. (Had we thrown all balls together and drawn one of them, each urn would have the weight of its number of balls. With urns of equal size this makes no difference. Otherwise it does.)

Now put the ball back and draw again *from the same urn*. In urn $i$ both balls are white with probability $(i/10)^2$, and the average of these squares is $0.35$, not $0.5^2=0.25$. After one white ball the next is white with probability $0.35/0.5=0.7$. The first ball has told us something about the urn.

The more urns there are, the closer this comes to a continuum of cases, and the sum turns into an integral. If an unknown share $x$ is equally likely to be anywhere between 0 and 1, then

$$
P(\text{two whites})=\int_0^1x^2\thinspace dx=\frac13 ,
$$

and after one white ball the next is white with probability $\frac13/\frac12=\frac23$. Here a density takes the place of the weights. That idea leads to the [beta distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/continuous/beta_distribution.md).

## Backward

Anna came late today. Did it snow? Snowy days make up only 10% of all days, but they are responsible for $0.05$ of the $0.14$, which is 36% of the delays. This step from the effect back to the case is [Bayes' theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md), and the law of total probability provides its denominator. If the cases follow each other in several stages, a [probability tree](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/probability_tree.md) keeps them in order.

## Questions

**1.** Two players take turns throwing one die. The first to get a six wins. How likely is it that the player who begins wins?

<details>
<summary>Answer</summary>

Let $w$ be this probability. With probability $1/6$ the starter wins at once. Otherwise the other player is in the position of a starter and wins with probability $w$, so ours wins with $1-w$. The law gives $w=\frac16+\frac56(1-w)$, hence $\frac{11}6w=1$ and $w=\frac6{11}\approx0.545$.

</details>

**2.** How many throws of a die are needed on average until the first six?

<details>
<summary>Answer</summary>

Split by the first throw. Let $m$ be the average. One throw is always needed. With probability $5/6$ it was no six, and we start again: $m=1+\frac56m$, so $m=6$. (This takes for granted that the average is finite, which it is.)

</details>

**3.** People do not like to admit that they have cheated on an exam. So each of them secretly tosses a coin. With heads they answer truthfully, with tails they say "yes" in any case. 62% say yes. How many have cheated?

<details>
<summary>Answer</summary>

Let $p$ be the share of cheaters. The law says $0.62=\frac12p+\frac12\cdot1$, so $p=0.24$. Nobody has given himself away, because a "yes" may always come from the coin. The price is less precision: an error of 1 point in the 62% becomes an error of 2 points in $p$.

</details>

**4.** In a survey, 60% of those over 50 and 30% of the younger ones support a plan. Among the respondents 70% are over 50, but in the population only 40% are. What support does the raw survey show, and what is a better estimate?

<details>
<summary>Answer</summary>

Raw: $0.6\cdot0.7+0.3\cdot0.3=0.51$. With the weights of the population: $0.6\cdot0.4+0.3\cdot0.6=0.42$. The majority disappears. The correction assumes that within each age group the respondents think like those who did not answer.

</details>

**5.** A hospital reports complications after 9%, 10% and 12% of the operations in its three departments, and 8% overall. What do you say?

<details>
<summary>Answer</summary>

One of the numbers is wrong. An average with weights that add up to 1 cannot lie below the smallest value, whatever the weights are. Perhaps there is a fourth department.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/probability/total_probability.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/total_probability.ipynb).
