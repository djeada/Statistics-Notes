# Axioms of Probability: Exercises

These problems belong to the note [Axioms of Probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/axioms_of_probability.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/axioms_of_probability.ipynb).

## 1. Can this be a model?

An experiment has the outcomes $a$, $b$ and $c$. Which of these assignments are possible? Which can be repaired by multiplying all numbers by the same factor?

(i) 0.5, 0.3, 0.3. (ii) 0.4, 0.6, 0. (iii) 0.7, $-0.1$, 0.4.

<details>
<summary>Solution</summary>

(i) The sum is 1.1, so it breaks the second axiom. Dividing by 1.1 repairs it and gives $5/11$, $3/11$ and $3/11$. The ratios stay as they were, only the total was wrong.

(ii) is possible. An outcome may have probability 0.

(iii) adds up to 1 but has a negative number, which the first axiom forbids. No factor helps: a positive one leaves the sign, and a negative one spoils the other two.

</details>

## 2. Dogs and cats

In a village, 50% of the households have a dog, 40% have a cat, and 20% have both. How probable is it that a random household has (a) a dog or a cat, (b) neither, (c) only a dog, (d) exactly one kind of animal? Give a formula for (d) with $P(A)$, $P(B)$ and $P(A\cap B)$.

<details>
<summary>Solution</summary>

(a) $0.5+0.4-0.2=0.7$. (b) $1-0.7=0.3$. (c) The dog owners consist of those with and those without a cat, so $0.5-0.2=0.3$. (d) Only a cat is $0.4-0.2=0.2$, and together with (c) this makes $0.5$.

In general, $P(A)+P(B)$ counts the overlap twice. For "at least one" we take it away once. For "exactly one" it must disappear altogether:

```math
P(\text{exactly one})=P(A)+P(B)-2P(A\cap B)=0.5+0.4-0.4=0.5 .
```

</details>

## 3. Coffee, tea and cocoa

A canteen asks 100 guests what they drink. 50 name coffee, 40 tea, 30 cocoa, 20 coffee and tea, 10 coffee and cocoa, 15 tea and cocoa, and 5 all three. How many drink none of these, and how many exactly one? Later the canteen corrects the last number to 12. What do you say?

<details>
<summary>Solution</summary>

Inclusion-exclusion gives $50+40+30-20-10-15+5=80$ guests who drink at least one, so 20 drink none.

Only coffee: $50-20-10+5=25$. The 5 were taken away twice, once with each pair, so they are added back once. Only tea: $40-20-15+5=10$. Only cocoa: $30-10-15+5=10$. Exactly one is $25+10+10=45$.

The correction is impossible. Everybody who drinks all three also drinks coffee and cocoa, and that number is only 10. The smaller event cannot have more members than the larger one.

</details>

## 4. Drawing names

Five friends write their names on slips and each draws one. Everybody buys a present for the person on the slip. If somebody draws the own name, all slips go back and the draw is repeated. (a) How probable is it that a draw succeeds? (b) How many draws are needed on average? (c) How probable is it that exactly one friend draws the own name?

<details>
<summary>Solution</summary>

(a) This is the opposite of "at least one own hat" in the note, so for five

```math
P(\text{nobody})=\frac1{2!}-\frac1{3!}+\frac1{4!}-\frac1{5!}=\frac{60-20+5-1}{120}=\frac{44}{120}=0.367 .
```

(b) If each draw succeeds with probability $44/120$, about 44 of 120 draws succeed, which is one in $120/44=2.73$. So they need 2.73 draws on average, and with 500 friends it would be practically the same.

(c) Choose the friend with the own name, 5 ways. The other four must all draw another name. For four people the same sum is $\frac12-\frac16+\frac1{24}=\frac9{24}$, so 9 of the 24 orders. That gives $5\cdot9/120=0.375$. Exactly one is slightly more probable than none.

</details>

## 5. Three alarm systems

Two events $A$ and $B$ "disagree" if exactly one of them happens. Alarm systems A and B disagree on 4% of all nights, B and C on 3%. How often do A and C disagree at most, and how often at least? Prove your answer from the rules in the note.

<details>
<summary>Solution</summary>

Suppose A and C disagree in some night. Then B, which is either on or off, cannot agree with both. So B disagrees with A or with C. As events:

```math
\lbrace A,C\text{ disagree}\rbrace\subseteq\lbrace A,B\text{ disagree}\rbrace\cup\lbrace B,C\text{ disagree}\rbrace .
```

The larger event is at least as probable, and a union has at most the sum of the probabilities. So A and C disagree on at most $4+3=7$% of the nights.

For the lower limit, exchange the roles: $P(A,B)\leq P(A,C)+P(C,B)$, writing $P(A,B)$ for the probability of a disagreement. That gives $P(A,C)\geq0.04-0.03=0.01$.

This is the triangle inequality. The probability of a disagreement behaves like a distance between events: the way from A to C is never longer than the detour over B.

</details>

## 6. Two bookmakers

A match ends with a win, a draw or a loss. For a bet of 1 euro on the right result the bookmakers pay back:

| | win | draw | loss |
|---|--:|--:|--:|
| Bookmaker 1 | 2.50 | 3.40 | 3.10 |
| Bookmaker 2 | 2.30 | 3.70 | 3.30 |

A payment of 2.50 means that a ticket worth 1 euro costs $1/2.50=0.40$ euros. Which "probabilities" do the bookmakers use? Can you win for certain?

<details>
<summary>Solution</summary>

Bookmaker 1 sells the three tickets for $0.400+0.294+0.323=1.017$ euros, Bookmaker 2 for $0.435+0.270+0.303=1.008$. One of the three always pays exactly 1 euro. The sums above 1 break the second axiom on purpose, for the surplus is the profit of the house. So neither of them can be beaten alone.

But take the best price for each result: a win at 2.50, a draw at 3.70, a loss at 3.30. The tickets cost

```math
\frac1{2.50}+\frac1{3.70}+\frac1{3.30}=0.400+0.270+0.303=0.973 .
```

That is less than 1. With 100 euros, bet 41.10 on a win, 27.77 on a draw and 31.13 on a loss. Every result pays 102.74 euros. Together the two bookmakers are like the friend in the note who contradicts himself. In practice such gaps are small and close quickly, and one must get both bets placed.

</details>

## 7. A random whole number after all

There is no uniform choice from all positive whole numbers. Which of these are possible, with a suitable constant $c$? (a) $P(n)=c/2^n$, (b) $P(n)=c/n$, (c) $P(n)=c/(n(n+1))$. For (a), how probable is an even number? For (c), how probable is a number above 100?

<details>
<summary>Solution</summary>

(a) $\frac12+\frac14+\frac18+\cdots=1$, so $c=1$. The even numbers have $\frac14+\frac1{16}+\frac1{64}+\cdots=\frac{1/4}{1-1/4}=\frac13$. The third axiom allows this endless sum. Of the even numbers, 2 alone has three quarters.

(b) The sum $1+\frac12+\frac13+\frac14+\cdots$ grows without limit: $\frac13+\frac14>\frac12$, the next four terms are again more than $\frac12$, and so on. Whatever $c>0$ is, the total exceeds 1. No such model exists, although the single probabilities tend to 0.

(c) Write $\frac1{n(n+1)}=\frac1n-\frac1{n+1}$. In the sum everything cancels except the first term, so the total is 1 and $c=1$. In the same way the numbers from 101 on add up to $1/101$, almost 1%. Compare (a), where the same event has probability $2^{-100}$. How fast the probabilities fall decides how often we meet huge numbers.

</details>
