# Geometric Distribution: Exercises

These problems belong to the note [Geometric Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/geometric_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/geometric_distribution.ipynb). As in the note, $X$ counts the attempts up to and including the first success.

## 1. The busy line

A telephone line is free with probability $0.2$ whenever you call, independently of earlier calls. How probable is it that you get through with the fourth call? That you need more than five? You have failed three times. How probable is it that you need more than five *further* calls? How many calls are needed on average, and with which standard deviation?

<details>
<summary>Solution</summary>

$P(X=4)=0.8^3\cdot0.2=0.102$, and $P(X>5)=0.8^5=0.328$.

The three failures change nothing, so the third answer is $0.328$ again. The mean is $1/0.2=5$ calls, and the standard deviation is $\sqrt{0.8}/0.2=4.5$ calls.

In reality a busy line often stays busy for some minutes. If you call again at once, the attempts are not independent, and long waits are more frequent than the formula says.

</details>

## 2. The number that is due

In a lottery 6 of 49 numbers are drawn each time. The number 13 has not appeared in the last 40 draws. A newspaper writes: "This is so improbable that 13 must come soon." How improbable is it, and what is wrong?

<details>
<summary>Solution</summary>

A given number appears in a draw with probability $\frac6{49}$. It is missing 40 times in a row with probability $(43/49)^{40}=0.0054$, one in 185.

But the newspaper looked at all 49 numbers and picked the one with the longest absence. On average $49\cdot0.0054=0.26$ of the numbers have been missing for 40 draws or more. So a number like that is found at about one in four moments.

And even a really rare past says nothing about the future. In the next draw 13 has the probability $\frac6{49}$, as always, and the average wait for it is still $49/6=8.2$ draws.

</details>

## 3. Try again, three times at most

A program sends a request that succeeds with probability $0.8$. It tries at most three times. How often does it fail altogether, and how many attempts does it make on average? Later it turns out that in 5% of all cases the server is down, and then every attempt fails. In the other cases an attempt succeeds with $0.8$. What is the probability of failure now, and what would ten attempts achieve?

<details>
<summary>Solution</summary>

All three fail with probability $0.2^3=0.008$. The second attempt is made with probability $0.2$ and the third with $0.04$, so the average is $1+0.2+0.04=1.24$ attempts.

With the server problem the probability of failure is $0.05+0.95\cdot0.008=0.058$, seven times as large. Ten attempts bring it to practically $0.05$ and no lower. Repeating helps against bad luck. It does not help against a cause that stays. After three failures one should suspect the cause: given three failures, the server is down with probability $0.05/0.0576=0.87$.

</details>

## 4. When to stop

You throw a die as often as you like. Each throw costs 1 euro. When you stop, you receive the last number in euros. Suppose you stop as soon as a throw shows at least $k$. Which $k$ is best, and what is the game worth?

<details>
<summary>Solution</summary>

At least $k$ comes with probability $(7-k)/6$, so $6/(7-k)$ throws are needed on average. The last number is equally likely to be any of $k,\ldots,6$, with the mean $(k+6)/2$.

| $k$ | throws | last number | profit |
|--:|--:|--:|--:|
| 1 | 1.0 | 3.5 | 2.5 |
| 2 | 1.2 | 4.0 | 2.8 |
| 3 | 1.5 | 4.5 | 3.0 |
| 4 | 2.0 | 5.0 | 3.0 |
| 5 | 3.0 | 5.5 | 2.5 |
| 6 | 6.0 | 6.0 | 0.0 |

The value is 3 euros, with $k=3$ or $k=4$. That both are equal has a reason. Going on after a 3 costs 1 euro for the throw and brings the whole game again. A new game is worth 3 euros after its cost, exactly the 3 that you hold. Waiting for the 6 eats up everything it wins. Earlier throws do not matter for the decision, since the die does not remember them and the money is gone.

</details>

## 5. Two at a time

Anna and Ben each throw a die, once per round, until they get their first six. How many rounds does it take on average until the *first* of them has a six? Until both have one?

<details>
<summary>Solution</summary>

In a round at least one six appears with probability $1-(5/6)^2=\frac{11}{36}$. So the first six needs $36/11=3.27$ rounds on average. It is not quite the half of 6, because sometimes both succeed in the same round, and one success is wasted.

For the second question note that the smaller and the larger of two numbers add up to their sum: $\min+\max=X+Y$. Averages may be added, so the later one needs $6+6-3.27=8.73$ rounds. For a third player one can go on in this way. Waiting for the last of many players takes long, though each of them needs only 6 rounds on average.

</details>

## 6. A fair game with two coins

Two players toss in turn, and the first head wins. The player who begins has an advantage if both use the same coin. The second player has a fair coin. Which probability of heads should the coin of the first player have to make the game fair? What if the second player's coin always shows heads?

<details>
<summary>Solution</summary>

Let the coins have the probabilities $a$ and $b$. In each double round the first wins with probability $a$, the second with $(1-a)b$, and otherwise everything starts again. Only the ratio of the two matters, so the game is fair if

```math
a=(1-a)b,\qquad a=\frac b{1+b} .
```

For $b=\frac12$ this is $a=\frac13$. The first player's one third against the second's $\frac23\cdot\frac12=\frac13$ in each double round.

For $b=1$ it is $a=\frac12$. The game is then over after one double round at the latest, and the whole decision lies in the first toss.

</details>
