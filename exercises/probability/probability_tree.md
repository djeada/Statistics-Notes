# Probability Trees: Exercises

These problems belong to the note [Probability Trees](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/probability_tree.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/probability_tree.ipynb).

## 1. Two throws

A player scores her first free throw with probability $0.7$. After a hit she scores the second with probability $0.8$, after a miss with $0.5$. Draw the tree. How probable are two hits, exactly one, and at least one? How probable is a hit in the second throw? She has scored the second. How probable is it that she scored the first?

<details>
<summary>Solution</summary>

The four paths have the probabilities

| path | product | |
|---|---|--:|
| hit, hit | $0.7\cdot0.8$ | 0.56 |
| hit, miss | $0.7\cdot0.2$ | 0.14 |
| miss, hit | $0.3\cdot0.5$ | 0.15 |
| miss, miss | $0.3\cdot0.5$ | 0.15 |

and add up to 1. Two hits have $0.56$, exactly one $0.14+0.15=0.29$, at least one $1-0.15=0.85$.

The second throw is a hit on the first and the third path, $0.56+0.15=0.71$. Of this, $0.56$ belongs to a first hit, so the last answer is $0.56/0.71=0.79$. It is more than the $0.7$ from before, because hits come together here.

</details>

## 2. The broken tree

A tree begins with rain ($0.3$) and no rain ($0.7$). After rain come umbrella ($0.9$) and no umbrella ($0.1$), after no rain come umbrella ($0.2$) and no umbrella ($0.7$). A student reads off: "Umbrella has probability $0.9+0.2=1.1$, so I must have made a mistake." There are two. Find them.

<details>
<summary>Solution</summary>

The first is in the tree. The branches after "no rain" add up to $0.9$. One of them is wrong, and the tree does not tell us which. If the $0.2$ is right, the other must be $0.8$.

The second is in the reading. The numbers $0.9$ and $0.2$ are conditional probabilities at different nodes, and only ends of paths may be added:

```math
P(\text{umbrella})=0.3\cdot0.9+0.7\cdot0.2=0.27+0.14=0.41 .
```

Note that the sum over *umbrella* branches does not have to be 1. Only the branches that leave the same node do.

</details>

## 3. Turn the forecast around

It rains on 20% of the days. The forecast announces rain on 80% of the rainy days and on 10% of the dry days. Draw the tree that starts with the forecast. You cycle to work without a coat whenever no rain is announced. How often do you get wet on such days? How often do you carry a coat for nothing?

<details>
<summary>Solution</summary>

The paths have the probabilities $0.2\cdot0.8=0.16$ (rain, announced), $0.2\cdot0.2=0.04$ (rain, not announced), $0.8\cdot0.1=0.08$ (dry, announced) and $0.8\cdot0.9=0.72$ (dry, not announced).

The new tree starts with "announced", $0.16+0.08=0.24$, and "not announced", $0.76$. After "announced" come rain with $0.16/0.24=\frac23$ and dry with $\frac13$. After "not announced" come rain with $0.04/0.76=0.053$ and dry with $0.947$.

So without an announcement you get wet on about one day in 19, and one coat in three is carried for nothing. The forecaster is asked "how often do you see the rain coming?" and answers 80%. The cyclist needs the second tree.

</details>

## 4. Nerves

In the note, player A wins each set with probability $0.6$, and two sets win the match. Now the players have nerves: after winning a set A wins the next one with probability $0.7$, after losing one only with $0.5$. How probable is it that A wins the match, and how often is there a third set? Compare with $0.648$ and $0.48$ in the note.

<details>
<summary>Solution</summary>

A wins on the paths AA, ABA and BAA:

```math
0.6\cdot0.7+0.6\cdot0.3\cdot0.5+0.4\cdot0.5\cdot0.7=0.42+0.09+0.14=0.65 .
```

A third set is played after AB and BA, with probability $0.6\cdot0.3+0.4\cdot0.5=0.18+0.20=0.38$.

The chance of winning is almost unchanged, since A gains after a won set about what is lost after a lost one. But the match is shorter: fewer matches reach a third set, because success brings success. Somebody who looks only at the winners would never notice the nerves. The number of three-set matches gives them away.

</details>

## 5. Father and champion

A girl gets a prize if she wins two chess games *in a row* out of three. She plays alternately against her father and the club champion, and may choose the order father, champion, father or champion, father, champion. She beats her father with probability $0.8$ and the champion with $0.4$. Which order is better? (This is an old puzzle, and the answer surprises almost everybody.)

<details>
<summary>Solution</summary>

She needs the middle game and at least one of the outer ones. For the order F, C, F:

```math
0.4\cdot\bigl(1-0.2\cdot0.2\bigr)=0.4\cdot0.96=0.384 ,
```

and for C, F, C:

```math
0.8\cdot\bigl(1-0.6\cdot0.6\bigr)=0.8\cdot0.64=0.512 .
```

Two games against the champion are better. In a tree, all paths that win the prize pass through a won middle game, so the weaker opponent should sit there. For the outer games she has two chances and needs only one.

This holds for all numbers. With $f$ and $c$ the two chances are $c(2f-f^2)=cf(2-f)$ and $f(2c-c^2)=cf(2-c)$, and the second is larger whenever $c<f$.

</details>

## 6. One test for ten people

A disease is present in 2% of the people, independently. A laboratory mixes the samples of 10 people and tests the mixture. If it is negative, all ten are healthy and one test was enough. If it is positive, each sample is tested by itself. How many tests are needed on average? Which group size is best, and when is mixing useless? (Assume a test without errors.)

<details>
<summary>Solution</summary>

The tree has two ends of different length. The mixture is negative with probability $0.98^{10}=0.817$, and one test suffices. Otherwise 11 tests are needed. The average is

```math
0.817\cdot1+0.183\cdot11=2.83
```

tests for ten people. For groups of $n$ the same calculation gives $1+n(1-0.98^n)$ tests, or $\frac1n+1-0.98^n$ per person. That is $0.283$ for $n=10$, $0.275$ for $n=7$, $0.274$ for $n=8$ and $0.277$ for $n=9$. Eight is best, but anything near it will do, and it saves almost three quarters of the tests.

With healthy probability $q$, mixing helps if $\frac1n+1-q^n<1$, that is, if $q>n^{-1/n}$. The right side is smallest for $n=3$, where it is $0.693$. So if more than about 31% of the people are ill, no group size saves anything. Mixing pays when most results are boring.

</details>

## 7. A fair coin from a bent one

You have only a bent coin that shows heads with probability $0.6$, and you do not know this number. How can you still make a fair decision between two people? Try two tosses at a time. How many tosses does your method take on average?

<details>
<summary>Solution</summary>

Toss twice. The paths HT and TH have the same product, $0.6\cdot0.4=0.4\cdot0.6=0.24$, whatever the coin is like. So HT decides for the first person, TH for the second, and after HH or TT you start again.

This happens with probability $0.36+0.16=0.52$, and the tree returns to its beginning, like the game at deuce in the note. The probability of the first person is $w=0.24+0.52\thinspace w$, so $w=0.24/0.48=\frac12$. For the number of tosses, $m=2+0.52\thinspace m$ gives $m=2/0.48=4.17$.

The method needs no knowledge of the coin, only that the tosses are independent and the coin stays the same. It was proposed by John von Neumann. The more bent the coin is, the longer it takes: with $0.9$ for heads, $2/0.18=11.1$ tosses on average.

</details>
