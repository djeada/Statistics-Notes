# Conditional Probability

Somebody throws two dice behind a screen. How probable is a total of 8? Five of the [36 equally likely pairs](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/introduction_to_probability.md) give 8, so the answer is $5/36\approx0.139$. Now we are told that the first die shows a 3. Only six pairs are left, and one of them, (3,5), has the total 8. The probability has gone up to $1/6\approx0.167$.

Ask the same about a total of 7. Before the hint it has probability $6/36$. After it, one of six pairs is left, (3,4), and the probability is $1/6$. The hint was worth nothing.

![Two grids of the 36 pairs with the row "first die 3" framed. One of the five pairs with sum 8 lies in the row, and one of the six pairs with sum 7](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/conditional_probability_restrict.svg)

This note is about what information does to probabilities: how to calculate the change, when there is none, and how easily one conditions on the wrong thing.

## Throwing away what did not happen

Learning that $B$ has happened removes all outcomes outside $B$. What remains keeps its proportions, but it no longer adds up to 1. So we divide by its total, $P(B)$. The probability of $A$ given $B$ is therefore

$$
P(A\mid B)=\frac{P(A\cap B)}{P(B)}\qquad\text{for }P(B)>0 .
$$

For the dice, "first die 3 and total 8" is one pair, with probability $1/36$, and "first die 3" has probability $6/36$. The ratio is $1/6$, as we counted.

Within $B$, everything works as before. $P(\cdot\mid B)$ is never negative, gives $B$ itself the probability 1 and adds up over disjoint events, so all rules derived from the [axioms](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/axioms_of_probability.md) remain true. For example, $P(A^c\mid B)=1-P(A\mid B)$. There is no such rule for the other side of the bar: $P(A\mid B)$ and $P(A\mid B^c)$ do not have to add up to 1.

The order matters. Given a 3 on the first die, the total is 8 with probability $1/6$. Given the total 8, the first die shows 3 with probability $1/5$, because there are five such pairs. The overlap is the same in both cases, but it is compared with different wholes. How to turn one into the other is the subject of [Bayes' theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/bayes_theorem.md).

The bar says nothing about time or cause either. The total is known only after the first die has fallen, and still we can ask about the first die given the total.

## Multiplying step by step

Read the definition from right to left:

$$
P(A\cap B)=P(B)\thinspace P(A\mid B) .
$$

This is the *multiplication rule*, and it is the way to calculate when things happen in stages. Two cards are drawn from a deck. The first is a diamond with probability $13/52$. If it was, 12 diamonds are left among 51 cards. So both are diamonds with probability

$$
\frac{13}{52}\cdot\frac{12}{51}=\frac1{17}\approx0.059 .
$$

An ace followed by a king has probability $\frac4{52}\cdot\frac4{51}\approx0.0060$. Here the second factor is $4/51$ and not $3/51$, since the ace took no king away.

For more stages, each new factor is conditional on everything before it:

$$
P(A\cap B\cap C)=P(A)\thinspace P(B\mid A)\thinspace P(C\mid A\cap B) .
$$

**Birthdays.** There are 23 people in a room. What is the probability that two of them share a birthday? The question for the opposite is easier. Let them enter one by one, and suppose that so far all birthdays are different. The second person must avoid 1 day, the third 2 days, the 23rd must avoid 22 days. With 365 equally likely days,

$$
P(\text{all different})=\frac{364}{365}\cdot\frac{363}{365}\cdots\frac{343}{365}\approx0.493 .
$$

So with probability $0.507$ at least two people share a birthday.

| People | 2 | 3 | 4 | 10 | 23 | 30 | 50 |
|---|--:|--:|--:|--:|--:|--:|--:|
| Shared birthday | 0.3% | 0.8% | 1.6% | 11.7% | 50.7% | 70.6% | 97.0% |

![The probability of any shared birthday rises steeply and passes one half at 23 people, while the probability that somebody shares my birthday reaches only 19% at 80 people](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/conditional_probability_birthday.svg)

Most people expect a much larger group, probably because they think of their own birthday. That is a different question. One of the 22 others shares *my* birthday with probability $1-(364/365)^{22}\approx0.059$, and it takes 253 others to make it more likely than not. But 23 people form $23\cdot22/2=253$ pairs, and each pair is a chance.

The calculation assumes that all days are equally likely and that the birthdays have nothing to do with each other. Real birthdays are not spread evenly, which makes coincidences a little *more* likely. A meeting of twins is another matter.

## Independence

For the total 7, the hint changed nothing: $P(A\mid B)=P(A)$. Put this into the multiplication rule, and we get the definition of independence. Two events are *independent* if

$$
P(A\cap B)=P(A)\thinspace P(B) .
$$

In this form it is symmetric, and it needs no positive probability. If $B$ tells us nothing about $A$, then $A$ tells us nothing about $B$.

Sometimes we know from the mechanism that events are independent: two dice do not influence each other. Otherwise it has to be calculated, and the eye is a poor judge. Total 7 and "first die 3" are independent, since $\frac6{36}\cdot\frac16=\frac1{36}$. Total 8 and "first die 3" are not, since $\frac5{36}\cdot\frac16$ is less than $\frac1{36}$. A total of 7 can be completed from every first throw, but a total of 8 cannot, because a 1 spoils it. Whoever hears that the first die is not a 1 has learned something about 8.

*Disjoint* is something else than independent. If two events with positive probability cannot happen together, then one of them rules out the other, and that is as dependent as events can be. Whether events overlap does not settle the matter. A king and a heart overlap in one card and are independent, because $\frac1{52}=\frac4{52}\cdot\frac{13}{52}$. A 4 and an even number on one die overlap too, but given "even" the probability of a 4 rises from $1/6$ to $1/3$.

**At least once.** With independence, "at least one" becomes easy through its opposite. The complements of independent events are independent as well, so three throws are all without a six with probability $(5/6)^3=125/216$, and

$$
P(\text{at least one six})=1-\left(\frac56\right)^3=\frac{91}{216}\approx0.421 .
$$

Adding $\frac16+\frac16+\frac16=\frac12$ would count the throws with several sixes more than once.

**Three events.** Toss two fair coins. Let $A$ be "the first shows heads", $B$ "the second shows heads" and $C$ "both show the same". Each has probability $1/2$, and each two of them happen together exactly for two heads, with probability $1/4$. So every pair is independent. Yet $A$ and $B$ together make $C$ certain. For three or more events, *mutual* independence requires the product rule for every subset, here also $P(A\cap B\cap C)=1/8$. In fact it is $1/4$. The formula for "at least once" needs mutual independence. Pairs are not enough.

## Independent once you know

A box contains two coins that look alike. One is fair, the other is bent and shows heads with probability $9/10$. We take one at random and toss it twice. Are the tosses independent?

Given the coin, yes. A coin has no memory. But we do not know which one we hold. Averaging over the two cases,

$$
P(\text{heads})=\frac{0.5+0.9}2=0.7,\qquad
P(\text{two heads})=\frac{0.5^2+0.9^2}2=0.53 ,
$$

while independence would require $0.7^2=0.49$. After one head, the next toss shows heads with probability $0.53/0.7\approx0.757$ instead of $0.7$. The first toss does not influence the second. It tells us something about the coin, and the coin tells us something about the second toss.

Events $A$ and $B$ are *conditionally independent given* $C$ if $P(A\cap B\mid C)=P(A\mid C)\thinspace P(B\mid C)$. The coins show that this does not imply independence. A hidden common cause makes things go together that have no effect on each other.

The reverse happens as well. Two dice are independent. But given that the total is 7, each die determines the other completely. Selecting cases can create a connection where none existed. If a college admits applicants who are strong in mathematics or in sports, the strong mathematicians among its students will be weaker in sports on average, even if the two talents are unrelated in the population. The course lesson on [sampling bias](https://github.com/djeada/Statistics-Notes/blob/main/course/05-sampling-bias-and-simpson-s-paradox/theory.md) has more of this kind.

## Monty Hall, or what exactly did we learn?

In a game show there is a car behind one of three doors and a goat behind each of the others. We pick door 1. The host opens door 3 and shows a goat. "Would you like to switch to door 2?" Two doors are left, so it seems to make no difference.

It depends on how the host came to open door 3. Take the usual rules, which should always be stated: the car is behind each door with probability $1/3$. The host knows where it is. He always opens one of the two other doors, always one with a goat, and always offers the switch. If both have goats, he picks one at random.

- Car behind 1 (probability $1/3$): he opens door 2 or 3, each with probability $1/2$. "Car behind 1 and he opens 3" has probability $1/6$.
- Car behind 2 (probability $1/3$): he must open door 3. The probability of this case is $1/3$.
- Car behind 3: he must open door 2, which has not happened.

What we saw, "he opens door 3", has probability $\frac16+\frac13=\frac12$. Hence

$$
P(\text{car behind 2}\mid\text{he opens 3})=\frac{1/3}{1/2}=\frac23 .
$$

Switching doubles the chance of winning.

![Two squares divided by the position of the car and the door that is opened. With a host who knows, the area for the car behind door 2 is twice that for door 1. With a blind host both are equal](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/conditional_probability_doors.svg)

Now let the host open door 2 or 3 blindly, and *by luck* there is a goat (right panel). The same goat, the same door, but the two remaining cases have equal areas, and switching wins with probability $1/2$. The difference lies in the case "car behind 2". A host who knows is forced to door 3 and does so always. The blind host does it only half of the time.

A few lines of Python go through all cases:

```python
from fractions import Fraction


def switching_wins(host_knows):
    left = {1: Fraction(0), 2: Fraction(0)}
    for car in (1, 2, 3):
        choices = [d for d in (2, 3) if not (host_knows and d == car)]
        for opened in choices:
            if opened == 3 and car != 3:  # this is what we saw
                left[car] += Fraction(1, 3) / len(choices)
    return left[2] / sum(left.values())


print(switching_wins(host_knows=True), switching_wins(host_knows=False))
```

```text
2/3 1/2
```

The intuitive answer $1/2$ is the right answer to another question. It is $P(\text{car behind 2}\mid\text{no car behind 3})$. But we learned more than "no car behind 3". We learned that this host, with his rules, showed us this door. The condition must be the whole observation, including the way it reached us. If the host offers the switch only to people who have picked the car, switching always loses.

## Where the formula ends

The definition divides by $P(B)$. If $B$ has probability 0, it says nothing. That is no exotic case: "the temperature is exactly 20 degrees" has probability 0 in every continuous model, and we want to condition on it all the time. There one works with densities, which are ratios in very small intervals. The note on [joint distributions](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/joint_distributions.md) introduces them.

And a conditional probability describes, it does not explain. If $P(\text{wet street}\mid\text{open umbrellas})$ is high, closing the umbrellas will not dry the street.

## Questions

**1.** A family has two children, and boys and girls are equally likely and independent. What is the probability that both are boys (a) if you ask "is at least one of them a boy?" and the answer is yes, (b) if you meet one of the children, picked at random, in the street, and it is a boy?

<details>
<summary>Answer</summary>

The four families BB, BG, GB, GG are equally likely. In (a), three of them answer yes and one is BB, so the probability is $1/3$. In (b), a family BB always shows you a boy, while BG and GB do so only half of the time. That gives $\frac{1/4}{1/4+1/8+1/8}=\frac12$. In both cases you know that there is at least one boy, but you learned it in different ways, as with the two hosts.

</details>

**2.** A number is drawn at random from 1 to 100. Are "divisible by 3" and "divisible by 7" independent? What about numbers from 1 to 105?

<details>
<summary>Answer</summary>

Up to 100 there are 33 multiples of 3, 14 of 7 and 4 of both. The product $0.33\cdot0.14=0.0462$ differs from $0.04$, so they are dependent, if only slightly. Up to 105 there are 35, 15 and 5, and $\frac{35}{105}\cdot\frac{15}{105}=\frac5{105}$. They are independent. This is a property of the numbers, and no intuition about "influence" would have found it.

</details>

**3.** Three dice are thrown, and we hear that there is at least one six. What is the probability that the first die shows a six? And that all three do?

<details>
<summary>Answer</summary>

"First die six" is part of "at least one six", so the overlap is the event itself: $\frac{1/6}{91/216}=\frac{36}{91}\approx0.396$. In the same way, three sixes have probability $\frac{1/216}{91/216}=\frac1{91}$. Without the hint it would be $1/6$ and $1/216$.

</details>

**4.** A plant has two pumps, each of which fails in a given year with probability 0.01. The manual says that both fail with probability 0.0001. When is this wrong, and by how much?

<details>
<summary>Answer</summary>

The number assumes independence. In general the probability is $0.01\cdot P(\text{second fails}\mid\text{first fails})$. Pumps of the same age, in the same flood, on the same power line fail together. If the conditional probability is only $0.1$, both fail with probability $0.001$, ten times as often as the manual says.

</details>

**5.** Clouds make rain more likely, $P(\text{rain}\mid\text{clouds})>P(\text{rain})$. Does it follow that rain makes clouds more likely?

<details>
<summary>Answer</summary>

Yes, in the sense of probability. Both statements say that $P(\text{rain}\cap\text{clouds})>P(\text{rain})\thinspace P(\text{clouds})$. The first divides this by $P(\text{clouds})$, the second by $P(\text{rain})$. Association has no direction. Causes do, but they are not in the formula.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/probability/conditional_probability.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/conditional_probability.ipynb).
