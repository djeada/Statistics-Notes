# Probability Trees

A bag holds six red and four green marbles. You take out two without looking. Would you bet that they have different colors?

The difficulty is that the second draw depends on the first. If a red marble has gone, five of the remaining nine are red. If a green one has gone, six are. A drawing keeps these cases apart.

![A tree. The first marble is red with probability 6/10 or green with 4/10. After red the second is red with 5/9 or green with 4/9, after green red with 6/9 or green with 3/9. The four paths have probabilities 30, 24, 24 and 12 out of 90](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/probability_tree_marbles.svg)

The tree starts at the left with nothing drawn. At each *node* the branches show what can happen next, with its probability. Every complete path from the left to the right is one possible course of events. Two of the four paths lead to different colors, and together they have the probability $48/90=8/15\approx0.533$. The bet is slightly in your favor.

## The three rules

**The branches that leave a node add up to 1.** They are all that can happen there: $\frac6{10}+\frac4{10}=1$, and $\frac59+\frac49=1$.

**Along a path, multiply.** Red first and green second has the probability $\frac6{10}\cdot\frac49=\frac{24}{90}$. To see why, imagine that the experiment is repeated 90 times. In about 54 cases, six tenths of 90, the first marble is red. In four ninths of these 54, which is 24, the second one is green.

**Between complete paths, add.** The paths exclude each other, so "different colors" has $\frac{24}{90}+\frac{24}{90}$.

The second rule is nothing but the [multiplication rule](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/conditional_probability.md). A number on a branch is a conditional probability, given everything that lies to the left of it. For three stages the product along a path is

$$
P(A\cap B\cap C)=P(A)\thinspace P(B\mid A)\thinspace P(C\mid A\cap B),
$$

which is always true. The stages do not have to be independent. If they are, this shows in the tree: the same numbers appear at all nodes of a stage. Toss a coin and then throw a die, and there are six branches with $1/6$ both after heads and after tails. All twelve paths have $\frac12\cdot\frac16=\frac1{12}$, and the tree tells us nothing that a table would not.

There is a check that costs nothing. All paths together must give 1, here $30+24+24+12=90$ out of 90.

## Reading the tree

The four numbers on the right answer every question about the two draws. We only have to collect the right paths.

*Is the second marble green?* That holds for RG and GG, with probability $\frac{24+12}{90}=\frac{36}{90}=0.4$. This is the [law of total probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/total_probability.md), and the result is the same as for the first marble.

*The second marble is green. What was the first?* Now only RG and GG are left, with weights 24 and 12. The first was red with probability $\frac{24}{24+12}=\frac23$. This is Bayes' theorem. We went backward through the tree without needing a formula.

A program can grow the same tree. It walks down each branch and carries the product along:

```python
from fractions import Fraction


def paths(red, green, draws, path="", p=Fraction(1)):
    if draws == 0:
        yield path, p
        return
    total = red + green
    if red:
        yield from paths(red - 1, green, draws - 1, path + "R", p * Fraction(red, total))
    if green:
        yield from paths(red, green - 1, draws - 1, path + "G", p * Fraction(green, total))


tree = dict(paths(6, 4, 2))
print({path: str(p) for path, p in tree.items()})
print(tree["RG"] + tree["GR"], sum(tree.values()))
```

```text
{'RR': '1/3', 'RG': '4/15', 'GR': '4/15', 'GG': '2/15'}
8/15 1
```

Most mistakes with trees are one of these three.

- The probability of the whole path is written on the last branch. On the branch from "red" to "green" belongs $4/9$, not $24/90$. The first rule reveals it, because the branches of the node no longer add up to 1.
- The second stage gets the numbers of the first, $\frac4{10}$ instead of $\frac49$. That is a different experiment, in which the first marble is put back.
- A node and one of its descendants are added, for example "first red" with $\frac{54}{90}$ and "red then green" with $\frac{24}{90}$. The second is part of the first. Only ends of paths may be added.

## Branches of different length

In tables of equally likely outcomes, all outcomes have the same form. A tree is more flexible, because what comes next may depend on what has happened. It may even be that nothing comes next.

Two players play a match. Whoever wins two sets first has won, so a third set is played only if it stands one to one. Player A wins each set with probability $0.6$, independently of the others. How likely is it that A wins the match?

![A tree with six paths. AA and BB end after two sets with 0.36 and 0.16; ABA and BAA have 0.144 each, ABB and BAB have 0.096 each](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/probability_tree_match.svg)

Three paths belong to A:

$$
P(A\text{ wins})=0.6\cdot0.6+0.6\cdot0.4\cdot0.6+0.4\cdot0.6\cdot0.6=0.360+0.144+0.144=0.648 .
$$

There are six paths, but they are not equally likely. Three out of six would be wrong. The longer format helps the better player a little, from $0.6$ for a single set to $0.648$ for the match. With three winning sets it would be $0.683$, with ten $0.814$.

The tree also tells how long the match lasts. A third set is needed with probability $0.144+0.096+0.144+0.096=0.48$. The assumption behind all this is that nobody gets tired or discouraged. If the loser of a set plays worse in the next one, the tree still works. It just needs other numbers after a lost set.

## The order is ours to choose

A tree looks like a story in time, but it is only a way to split a probability into factors, and one can split in any order. Take the [test for a disease](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md) that 2% of the people have. It is positive for 95% of the ill and for 5% of the healthy.

![Two trees with the same four path probabilities. On the left the first stage is ill or healthy, on the right it is the test result, and the second-stage probabilities are different](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/probability_tree_flipped.svg)

The left tree is drawn from the numbers we are given. The right one asks for the test result first. Both have the same four paths with the same probabilities, only in a different order. To get the right tree from the left one, begin at the ends. Positive results have $0.019+0.049=0.068$, which goes on the first branch. The branch from "+" to "ill" must turn $0.068$ into $0.019$, so it carries $0.019/0.068=0.279$. Bayes' theorem is the recipe for turning a tree around.

Which order is better? The one for which the numbers are known. Usually that is the order in which things cause each other.

## When the tree gets too big

Ten tosses of a coin give a tree with $2^{10}=1{,}024$ paths. Nobody draws that. Two tricks help.

The first is to join nodes from which everything goes on in the same way. If only the number of heads matters, then after two tosses "heads, tails" and "tails, heads" can share one node. After ten tosses there are only 11 nodes instead of 1,024. Counting how many paths lead to each of them gives the [binomial distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/binomial_distribution.md).

The second helps even when the tree is infinite. In tennis, at deuce, a player has to win two points in a row to win the game. After one point each it is deuce again. Suppose A wins each point with probability $0.6$. The tree never ends, but it returns to where it was.

![Five boxes: deuce, advantage for A or B, and a win for A or B. From an advantage the arrows lead either to the win or back to deuce](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/probability_tree_deuce.svg)

Let $d$ be the probability that A wins, starting from deuce. Either A wins two points in a row, with probability $0.6\cdot0.6=0.36$. Or each wins one, with probability $0.6\cdot0.4+0.4\cdot0.6=0.48$, and then it is deuce again and the probability is once more $d$. So

$$
d=0.36+0.48\thinspace d,\qquad d=\frac{0.36}{0.52}\approx0.692 .
$$

The endless game is no obstacle. After $k$ returns to deuce it still goes on with probability $0.48^k$, which tends to 0.

What we have now is no longer a tree but a map of states with probabilities on the arrows. Such maps are called *Markov chains*. A tree is the right tool when there are few stages and the history matters. When only the present state matters, the map is.

## Questions

**1.** Three marbles are taken from the bag with six red and four green ones. How probable are exactly two red marbles? Do all paths with two red ones have the same probability?

<details>
<summary>Answer</summary>

The paths are RRG, RGR and GRR. Their products are $\frac{6\cdot5\cdot4}{10\cdot9\cdot8}$, $\frac{6\cdot4\cdot5}{10\cdot9\cdot8}$ and $\frac{4\cdot6\cdot5}{10\cdot9\cdot8}$. The factors change places, but each product is $\frac{120}{720}=\frac16$. Together that is $\frac12$. This is why one can also count combinations: $\binom62\binom41/\binom{10}3=60/120$.

</details>

**2.** Player A has won the match of the text. How probable is it that A lost the first set?

<details>
<summary>Answer</summary>

Of the three winning paths only BAA begins with a lost set: $0.144/0.648=\frac29\approx0.222$. Before the match, the probability of losing the first set was $0.4$.

</details>

**3.** A basketball player gets a free throw, and a second one only if the first is successful. She scores with probability $0.7$ each time. How many points does she make on average?

<details>
<summary>Answer</summary>

The tree has three ends: a miss (0 points, probability $0.3$), a hit and a miss (1 point, $0.7\cdot0.3=0.21$), and two hits (2 points, $0.49$). The average is $0.21+2\cdot0.49=1.19$. It is the most probable result that she makes both, but in three of ten cases she gets nothing.

</details>

**4.** How many points are played on average from deuce until the end of the game, if A wins each point with probability $0.6$?

<details>
<summary>Answer</summary>

Let $m$ be the average. Two points are always played. With probability $0.48$ we are then back at deuce and need $m$ more on average. So $m=2+0.48\thinspace m$ and $m=2/0.52\approx3.85$.

</details>

**5.** In Monty Hall's game we pick door 1, and the host, who knows where the car is, opens one of the others with a goat. Draw the tree with the stages "car" and "opened door". Which path probabilities does it have?

<details>
<summary>Answer</summary>

The car is behind each door with probability $\frac13$. After "car behind 1" there are two branches with $\frac12$ each, so two paths with $\frac16$. After "car behind 2" the host must open 3, and after "car behind 3" he must open 2. These nodes have a single branch with the number 1, and their paths have $\frac13$ each. The sum is $\frac16+\frac16+\frac13+\frac13=1$. If door 3 is opened, the paths with $\frac16$ (car behind 1) and $\frac13$ (car behind 2) are left, so switching wins with probability $\frac23$. The common mistake is to treat the four paths as equally likely.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/probability/probability_tree.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/probability_tree.ipynb).
