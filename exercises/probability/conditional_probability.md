# Conditional Probability: Exercises

These problems belong to the note [Conditional Probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/conditional_probability.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/conditional_probability.ipynb).

## 1. Who cycles?

In a firm with 120 women and 80 men, 30 women and 32 men come by bicycle. Somebody is picked at random. Find the probability of a bicycle, given a woman and given a man, and the probability of a woman, given a bicycle. Are "woman" and "bicycle" independent? If not, how many of the women would have to cycle for that?

<details>
<summary>Solution</summary>

```math
P(\text{bicycle}\mid\text{woman})=\frac{30}{120}=0.25,\quad
P(\text{bicycle}\mid\text{man})=\frac{32}{80}=0.40,\quad
P(\text{woman}\mid\text{bicycle})=\frac{30}{62}=0.484 .
```

Men cycle more, and still almost half of the cyclists are women, because there are more women in the firm.

Altogether 62 of 200 cycle, which is $0.31$. Among the women it is $0.25$, so the events are dependent. For independence both groups need the same share: 40% of 120, which is 48 women.

</details>

## 2. The gambler's rule of three

A gambler of the 17th century knew that betting on at least one six in 4 throws of a die was profitable. A double six with two dice is six times as rare, so he took six times as many throws and bet on at least one double six in 24. He lost. What are the two probabilities, and how many throws should he have asked for?

<details>
<summary>Solution</summary>

Go through the opposite. The throws are independent, so

```math
1-\left(\frac56\right)^4=0.518,\qquad 1-\left(\frac{35}{36}\right)^{24}=0.491 .
```

The first bet wins slightly more often than not, the second slightly less. The *expected number* of successes is the same in both games, $4/6=24/36=2/3$. But the probability of at least one success is not proportional to the number of throws, since some games have several successes and others none. With 25 throws he would have had $0.506$.

Both probabilities are so close to one half that it takes thousands of games to tell on which side they lie. Calculating is quicker.

</details>

## 3. Do helmets cause injuries?

A newspaper writes: "60% of the skiers with a head injury wore a helmet. Helmets give a false sense of safety." In fact 80% of all skiers there wear one. What follows? (The numbers are invented.)

<details>
<summary>Solution</summary>

The newspaper gives $P(\text{helmet}\mid\text{injured})=0.6$. The question is about $P(\text{injured}\mid\text{helmet})$. Let $q$ be the unknown share of injured skiers. Then

```math
P(\text{injured}\mid\text{helmet})=\frac{0.6\thinspace q}{0.8}=0.75\thinspace q,\qquad
P(\text{injured}\mid\text{no helmet})=\frac{0.4\thinspace q}{0.2}=2\thinspace q .
```

The ratio does not depend on $q$: skiers with a helmet were injured $0.75/2=0.375$ times as often as those without. If everybody wore a helmet, 100% of the injured would have worn one, and nobody would conclude anything from that.

Whether the helmet is the *cause* is another question. Careful people may both wear helmets and ski slowly.

</details>

## 4. Short codes

A firm gives each project a code of two random letters. There are 30 projects. How probable is it that two of them have the same code? Derive a rule of thumb: with $N$ equally likely codes, about how many projects make a collision as likely as not?

<details>
<summary>Solution</summary>

There are $26^2=676$ codes. As with birthdays, let the projects come one by one:

```math
P(\text{all different})=\frac{675}{676}\cdot\frac{674}{676}\cdots\frac{647}{676}=0.520 .
```

So a collision has probability $0.48$, although 95% of the codes are unused.

For the rule, use $1-x\approx e^{-x}$ for small $x$. The product becomes $e^{-(1+2+\cdots+(n-1))/N}\approx e^{-n^2/(2N)}$. This is $\frac12$ for $n^2=2N\ln2$, so

```math
n\approx1.18\sqrt N .
```

For $N=676$ this gives 30.6, and the exact answer is 31. For $N=365$ it gives 22.5, and the exact answer is 23. The square root is what surprises people. To be safe with $n$ random codes, one needs far more than $n^2$ of them.

</details>

## 5. The admission effect

Among the applicants of a college, 20% are strong in mathematics and 20% in sports, and the two are independent. The college admits everybody who is strong in at least one of them, and nobody else. How probable is it that an admitted student is strong in sports? And if we know that the student is strong in mathematics? Or is not?

<details>
<summary>Solution</summary>

A share of $1-0.8^2=0.36$ is admitted. All who are strong in sports are among them, so

```math
P(\text{sports}\mid\text{admitted})=\frac{0.20}{0.36}=0.556 .
```

Given strength in mathematics, admission is certain and tells nothing more. Sports then has its old probability $0.20$. An admitted student who is *not* strong in mathematics must be strong in sports, with probability 1.

On the campus, mathematicians seem to be bad at sports: 20% against 100%. No talent hinders the other. The selection has removed all those who have neither, and what remains looks like a trade-off. The same happens when only noticeable cases are collected, such as patients in a hospital or restaurants that are still open.

</details>

## 6. Independent of the opposite

The note uses that the complements of independent events are independent. Prove it for two events: if $A$ and $B$ are independent, then so are $A$ and $B^c$, and also $A^c$ and $B^c$. Can an event be independent of itself?

<details>
<summary>Solution</summary>

$A$ consists of the disjoint parts $A\cap B$ and $A\cap B^c$. Hence

```math
P(A\cap B^c)=P(A)-P(A\cap B)=P(A)-P(A)P(B)=P(A)\bigl(1-P(B)\bigr)=P(A)P(B^c) .
```

That is the first claim. For the second, apply the same step again: we have just shown that $B^c$ and $A$ are independent, so $B^c$ and $A^c$ are too.

If $A$ is independent of itself, then $P(A)=P(A\cap A)=P(A)^2$, so $P(A)$ is 0 or 1. That makes sense. Only an event whose result is known in advance tells us nothing about itself.

</details>

## 7. Born on a Tuesday

A family has two children. Sexes and weekdays of birth are independent and equally likely. We ask: "Is at least one of them a boy born on a Tuesday?" The answer is yes. How probable is it that both are boys? Why is the result neither $1/3$ nor $1/2$?

<details>
<summary>Solution</summary>

Each child has $2\cdot7=14$ equally likely types, and the family has $14\cdot14=196$. How many contain a "Tuesday boy"? The first child can be one (14 families), the second can be one (14), and one family was counted twice: 27. With two boys there are $7+7-1=13$. So

```math
P(\text{two boys}\mid\text{yes})=\frac{13}{27}=0.481 .
```

Without the Tuesday, the answer to "at least one boy?" gives $1/3$. The weekday makes the difference, because a family with two boys has almost twice as many chances to answer yes. If the condition has probability $1/k$ for a boy, the same count gives $(2k-1)/(4k-1)$. For $k=1$ this is $1/3$. For large $k$, when the description fits hardly anyone twice, it approaches $1/2$, as if we had pointed at one particular child.

It matters that we asked. If the father mentions by himself that he has a boy born on a Tuesday, we need to know what else he might have said.

</details>
