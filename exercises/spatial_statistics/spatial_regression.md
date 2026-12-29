# Spatial Regression: Exercises

These problems belong to the note [Spatial Regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_regression.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_regression.ipynb).

## 1. What is a street worth?

The errors of two thermometers in the same street have the correlation 0.8, those in different streets are independent. All errors have the variance 1. Which variance has the mean of $m$ thermometers in one street? How many independent thermometers is a street worth at most? You have ten thermometers for the mean of the town. What do you do with them?

<details>
<summary>Solution</summary>

The mean of $m$ errors with equal correlation has the variance

```math
\frac{1+(m-1)\cdot0.8}{m}=0.8+\frac{0.2}{m} .
```

One thermometer has 1, two have 0.9, ten have 0.82, and no number of them gets below 0.8. A street full of thermometers is worth at most $1/0.8=1.25$ independent ones. The second thermometer already brings half of all that the street can ever give.

Two thermometers in two streets have the variance 0.5, less than any crowd in one street. Put the ten into ten different streets, and the variance is 0.1. (To estimate the correlation itself, one needs some pairs in the same street.)

</details>

## 2. The coefficient that shrank

A regression of the house price on the income of the district gives the coefficient 8. After the mean price of the neighbours has been added, with $\hat\rho=0.75$, the coefficient of income is 2. The author writes: "Three quarters of the effect of income were an illusion." Is that so?

<details>
<summary>Solution</summary>

In the lag model 2 is only the first step: what income does to the price of a district while the prices of the neighbours are held fixed. But they do not stay fixed, because their buyers also look around. If income rises by one unit everywhere, prices rise by

```math
\frac{2}{1-0.75}=8 .
```

That is the coefficient of the first model, so nothing has become an illusion. The second model only tells how the 8 come about, partly through the neighbours, provided that prices really act on each other. In a lag model report the direct and the total effect, not the bare coefficient.

</details>

## 3. Where to plant the trees?

Three districts A, B, C lie in a row. The temperature follows a lag model with $\rho=0.5$, rows of $W$ that add up to 1, and $\beta=-1.2$ °C per 10 points of green. The town has the money for 10 points in *one* district. Calculate the cooling of all three for each choice. Where does the money do the most?

<details>
<summary>Solution</summary>

Let $a,b,c$ be the changes. A and C have only B as a neighbour, and B has both with the weight one half. For trees in A,

```math
a=0.5b-1.2,\qquad b=0.25a+0.25c,\qquad c=0.5b .
```

Inserting the first and the last into the second gives $b=0.25b-0.3$, so $b=-0.4$, $a=-1.4$ and $c=-0.2$. The sum is $-2.0$. Trees in C give the mirror image.

For trees in B, $b=0.25a+0.25c-1.2$ and $a=c=0.5b$. Hence $b=-1.6$ and $a=c=-0.8$, with the sum $-3.2$.

The middle wins clearly. The mean over the three choices is $-2.4=\beta/(1-\rho)$, the total effect, and it hides that the place matters. One caution: B owes its strength to the row-standardised weights. As the *only* neighbour of A and C it fills their whole mean. The advice is as good as this assumption about the air.

</details>

## 4. Lamps and burglaries

In 200 districts the number of burglaries rises with the number of street lamps, by 1 for each unit of lamps. The residuals show a strong spatial pattern. A colleague fits an error model, gets 1 again, and recommends removing lamps. Suppose the truth is $-2$ for lamps and $+6$ for the density of buildings, and that density rises by 0.5 per unit of lamps. Explain the 1. Why did the error model not help?

<details>
<summary>Solution</summary>

The short regression charges the lamps with what comes along with them:

```math
-2+6\cdot0.5=+1 .
```

Lamps prevent burglaries, but they stand where the buildings are, and there the burglars are too.

The error model assumes that the errors are correlated *with each other* and not with the predictor. Here the error contains the density, and this is correlated with the lamps. Weighting the districts differently does not remove it. It has only given a wrong number a more respectable standard error.

The pattern in the residuals was the hint. Look at the map, ask what the districts with high residuals have in common, and measure it.

</details>

## 5. Sixty percent?

"The error model gives $\hat\lambda=0.6$. So 60% of the temperature of a district is determined by the temperature of its neighbours, and a new park next door will cool us too." Find two mistakes. What is the correlation of the errors of two districts that are each other's only neighbour?

<details>
<summary>Solution</summary>

First, $\lambda$ acts on the errors, that is, on what the predictors leave unexplained. It says nothing about the temperature as a whole. And it is no share: for the two districts the correlation is $2\lambda/(1+\lambda^2)=1.2/1.36=0.88$.

Second, in the error model the mean of a district is $x_i^T\beta$ and contains only its *own* predictors. A park next door changes nothing here. It would in a lag model, or if the neighbours' green area $Wx$ were in the equation. The data may support one of these, but then it has to be fitted.

</details>

## 6. Four plots in a row

Two kinds of wheat are to be compared on four plots in a row, two plots each. The errors have the variance 1, and those of plots $k$ steps apart have the correlation $0.6^k$. Compare the layouts AABB, ABAB and ABBA by the variance of the difference of the two means. What happens if the soil also gets better steadily, by $g$ per plot?

<details>
<summary>Solution</summary>

The difference has the coefficients $\pm\frac12$. Its variance is $\frac14$ times the sum of the four variances, plus twice the correlations of equal plots, minus twice those of unequal ones. The six pairs have the correlations 0.6 (three times), 0.36 (twice) and 0.216 (once).

| layout | equal pairs | unequal pairs | variance | error from the soil |
|---|---:|---:|---:|---:|
| AABB | 1.2 | 1.536 | 0.832 | $2g$ |
| ABAB | 0.72 | 2.016 | 0.352 | $g$ |
| ABBA | 0.816 | 1.92 | 0.448 | 0 |

For ABAB this is $(4+1.44-4.032)/4=0.352$. With independent errors all three would have the variance 1.

It pays to put *different* kinds next to each other, because neighbours share their errors and the difference removes what is shared. ABBA is slightly less precise than ABAB, but each kind has the mean position 2.5, so a steady gradient cancels exactly. If a gradient is likely, take ABBA.

</details>

## 7. Why not simply least squares?

Two districts are each other's only neighbour. Both errors are 3, and $\varepsilon_1,\varepsilon_2$ are independent and normal with the known variance 1. Which $\lambda$ minimises $\varepsilon_1^2+\varepsilon_2^2$? Which one maximises the likelihood? Explain the difference.

<details>
<summary>Solution</summary>

We have $\varepsilon_1=\varepsilon_2=3-3\lambda$. The sum of squares $18(1-\lambda)^2$ is zero at $\lambda=1$. Least squares always chooses this value if the two errors are equal, for 3 and 3 as well as for 0.1 and 0.1.

The determinant of $I-\lambda W$ is $1-\lambda^2$. Up to a constant,

```math
\ln L=\ln(1-\lambda^2)-9(1-\lambda)^2 .
```

The derivative is zero if $\lambda=9(1-\lambda)^2(1+\lambda)$. Trying values gives $\lambda=0.78$.

At $\lambda=1$ the transformation maps all pairs $(u,u)$ to zero. It would make any such data look perfect, so a perfect look is no merit. The logarithm of the determinant goes to $-\infty$ there and charges for this. It measures how much the transformation has squeezed the space, and only what is small *beyond* that counts as a good fit.

</details>
