# Poisson Distribution: Exercises

These problems belong to the note [Poisson Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/discrete/poisson_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/poisson_distribution.ipynb).

## 1. Misprints

A manuscript has 4 misprints per page on average. Assume a Poisson distribution. How probable are exactly 2 misprints on a page, at most 1, and at least 3? How probable is half a page without any? What could spoil the model?

<details>
<summary>Solution</summary>

```math
P(X=2)=e^{-4}\frac{4^2}2=0.147,\qquad P(X\leq1)=e^{-4}(1+4)=0.092,
```

and $P(X\geq3)=1-0.092-0.147=0.762$. For half a page the mean is 2, and $e^{-2}=0.135$.

The model needs a constant rate and independent errors. Pages with formulas or foreign names contain more misprints, and a word that is misspelled once is misspelled everywhere. Both make the variance larger than the mean.

</details>

## 2. Raisins

A baker mixes 300 raisins into the dough for 100 rolls. How many rolls will have no raisin at all? He promises: "A raisin in every roll." How many raisins per roll does he need so that a single roll is empty with a probability of only 1%? And so that *all* 100 rolls have a raisin with a probability of 95%?

<details>
<summary>Solution</summary>

Each raisin falls into a given roll with probability $\frac1{100}$, and there are 300 of them, so the number per roll is nearly Poisson with mean 3. An empty roll has the probability $e^{-3}=0.050$. About 5 of 100 customers will complain.

For 1% we need $e^{-\lambda}=0.01$, so $\lambda=4.6$ raisins per roll.

For all 100 rolls, treat them as independent, which is nearly right. The number of empty rolls is then roughly Poisson with the mean $100e^{-\lambda}$, and it is 0 with probability $e^{-100e^{-\lambda}}$. Setting this to $0.95$ gives $100e^{-\lambda}=0.0513$ and $\lambda=7.6$. Chance spreads things so unevenly that 760 raisins are needed for 100 rolls to be safe.

</details>

## 3. How many in stock?

A shop sells 5 pieces of an article per week on average, and the demand is Poisson. It can order once a week. How many pieces should be in stock on Monday so that the article runs out in less than 5% of all weeks? A second shop with the same demand joins, and both use one common store. How many are needed now?

<details>
<summary>Solution</summary>

The demand must exceed the stock with probability below $0.05$. For $\lambda=5$, more than 8 has the probability $0.068$ and more than 9 has $0.032$. So 9 pieces are needed.

Together the demand is Poisson with mean 10. More than 14 has the probability $0.083$ and more than 15 has $0.049$. So 15 pieces are enough, and not 18.

The reserve above the mean falls from $4+4$ to 5. A good week in one shop balances a bad one in the other, and the standard deviation grows only from $\sqrt5=2.2$ to $\sqrt{10}=3.2$. This works only if the demands are independent. If the first warm weekend empties both shops at once, the common store is empty too.

</details>

## 4. Is it Poisson?

In six equal intervals 2, 5, 3, 7, 4 and 3 events were counted. Estimate $\lambda$ and compare the variance with the mean. Does this prove that the events follow a Poisson distribution?

<details>
<summary>Solution</summary>

The mean is $24/6=4$. The squared deviations 4, 1, 1, 9, 0 and 1 add up to 16, so $s^2=16/5=3.2$. The ratio of variance and mean is $0.8$, close to 1.

The test of the note divides the sum of squares by the mean, $16/4=4$. In a chi-square distribution with 5 degrees of freedom, 4 or more has the probability $0.55$. Nothing speaks against the Poisson distribution, but this is no proof. With six counts the ratio must exceed $11.07/5=2.2$ before the test at the 5% level notices anything. A process whose true variance is one and a half times its mean would usually pass.

</details>

## 5. The most probable number

Show that the Poisson probabilities rise as long as $k<\lambda$ and then fall. What is the most probable value for $\lambda=3$, for $\lambda=3.7$ and for $\lambda=0.4$?

<details>
<summary>Solution</summary>

Divide neighbouring probabilities. Almost everything cancels:

```math
\frac{P(X=k)}{P(X=k-1)}=\frac{\lambda^k}{k!}\cdot\frac{(k-1)!}{\lambda^{k-1}}=\frac\lambda k .
```

The ratio is larger than 1 for $k<\lambda$ and smaller for $k>\lambda$. So the highest bar stands at the last whole number that is not above $\lambda$. For $\lambda=3.7$ it is 3, and for $0.4$ it is 0. For $\lambda=3$ the ratio is exactly 1 at $k=3$, so 2 and 3 are equally probable, with $0.224$ each.

</details>

## 6. Only the files with a claim

An insurer keeps a file for every customer with at least one claim in a year. The files show $1.3$ claims on average. A trainee concludes that a customer has $1.3$ claims per year. Assume that the claims of each customer are Poisson with the same $\lambda$. What is the mean over the files, and which $\lambda$ belongs to $1.3$? Which share of the customers has no file?

<details>
<summary>Solution</summary>

The customers without a claim are missing. The total number of claims stays the same, but it is divided among the share $1-e^{-\lambda}$ of customers who have a file:

```math
E[X\mid X\geq1]=\frac{\lambda}{1-e^{-\lambda}} .
```

This is never below 1, however small $\lambda$ is. Setting it equal to $1.3$ has no solution in closed form. Trying values, $\lambda=0.5$ gives $1.27$ and $\lambda=0.6$ gives $1.33$, and a computer finds $\lambda=0.55$. So a customer has $0.55$ claims per year, less than half of what the trainee thought, and $e^{-0.55}=58$% of the customers have no file.

The same happens whenever a list contains only cases in which something occurred: hospital stays per patient, purchases per buyer, children per mother.

</details>
