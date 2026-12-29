# Multiple Linear Regression: Exercises

These problems belong to the note [Multiple Linear Regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/regression/multiple_regression.ipynb).

## 1. Four beds of tomatoes

Four beds get either no fertilizer or fertilizer ($x_1=0$ or 1) and either little or much water ($x_2=0$ or 1). The harvest in kilograms (invented) is

| | little water | much water |
|---|--:|--:|
| no fertilizer | 3 | 5 |
| fertilizer | 6 | 10 |

Fit $\hat y=b_0+b_1x_1+b_2x_2$, and calculate the residuals and $R^2$. Why can the coefficients be found here with two subtractions? What do the residuals reveal?

<details>
<summary>Solution</summary>

In this design $x_1$ and $x_2$ are uncorrelated, $S_{12}=0$. So each coefficient is the same as in a simple regression, a difference of two means:

```math
b_1=\frac{6+10}2-\frac{3+5}2=4,\qquad b_2=\frac{5+10}2-\frac{3+6}2=3 .
```

The intercept is $6-4\cdot0.5-3\cdot0.5=2.5$. The model predicts 2.5, 5.5, 6.5 and 9.5, and the residuals are $0.5,-0.5,-0.5,0.5$. With $\mathrm{SSE}=1$ and $\mathrm{SST}=9+1+0+16=26$ we get $R^2=0.96$.

The residuals have a pattern. Water adds 2 kg without fertilizer and 4 kg with it, so the two help each other, and the model without an interaction cannot show this. Four beds cannot tell whether the pattern is real, because an interaction term would always make the fit perfect.

</details>

## 2. Do fire engines cause damage?

In a town the damage of a fire rises with the number of fire engines that were sent: 5,000 euros more per engine. Suppose that at equal size of the fire each engine *reduces* the damage by 5,000 euros, that a fire that is larger by one unit causes 20,000 euros more damage, and that each additional engine goes with a fire that is larger by 0.5 units on average. Show that the figures fit together. What would you tell the mayor, who wants to send fewer engines?

<details>
<summary>Solution</summary>

In thousands of euros, the simple slope is the slope at equal size plus the detour through the size:

```math
-5+20\cdot0.5=+5 .
```

Both parts of the detour are positive. Large fires cause more damage, and more engines are sent to them. Together they outweigh the benefit of the engines and reverse the sign.

The mayor reads the slope as "one more engine causes 5,000 euros of damage". But the engines did not come at random. Somebody saw a large fire and sent many. For fires of equal size each engine is worth 5,000 euros. If the size of a fire is measured badly, only a part of the detour is removed, and the engines still look worse than they are.

</details>

## 3. A sixth predictor

A model with 5 predictors and 20 observations has $R^2=0.60$. Calculate the adjusted $R^2$ and the overall $F$. A sixth predictor raises $R^2$ to 0.61. Does it earn its place?

<details>
<summary>Solution</summary>

Dividing by the degrees of freedom, $20-5-1=14$ for the residuals and 19 for the total,

```math
R^2_{\text{adj}}=1-0.40\cdot\frac{19}{14}=0.46,\qquad F=\frac{0.60/5}{0.40/14}=4.2,
```

and the p-value from $F(5,14)$ is 0.015. The predictors as a group are useful.

With the sixth the adjusted value is $1-0.39\cdot\frac{19}{13}=0.43$. It falls. The F test for this one predictor gives

```math
F=\frac{0.61-0.60}{0.39/13}=0.33,
```

or $|t|=0.58$, with the p-value 0.57.

If the predictor was included to improve the predictions, leave it out. If it is a known confounder of the variable you are interested in, leave it *in*. Its place is then justified by knowledge of the subject and not by its p-value.

</details>

## 4. The coefficient that depends on the zero

A model for the growth of a plant is $\hat y=2+3x_1+x_2+0.5x_1x_2$, with the fertilizer $x_1$ and the water $x_2$. What does one more unit of fertilizer bring at $x_2=0$ and at $x_2=4$? A colleague measures the water as the deviation from its mean 4, $w=x_2-4$. What is his equation? He finds another coefficient for the fertilizer and another p-value. Who is right?

<details>
<summary>Solution</summary>

At a given amount of water the slope for fertilizer is $3+0.5x_2$, so 3 at $x_2=0$ and 5 at $x_2=4$.

Replace $x_2$ by $w+4$:

```math
\hat y=2+3x_1+(w+4)+0.5x_1(w+4)=6+5x_1+w+0.5x_1w .
```

Both are right, because both equations give the same prediction for every plant. The "coefficient of the fertilizer" is its effect where the *other* variable is zero. For the first equation this means plants without water, for the second plants with average water.

So do not report or test the coefficient of $x_1$ without saying where the zero of $x_2$ lies.

</details>

## 5. Pages and sheets

A printer calculates the price of a book from the number of pages $x_1$ and the number of sheets $x_2$. All his books are printed on both sides, so $x_1=2x_2$, and the price is exactly $40+5x_1$ cents. Show that $\hat y=40+1000x_1-1990x_2$ fits just as well. Which predictions do $40+5x_1$, $40+10x_2$ and this equation make for a book of 100 pages printed on one side?

<details>
<summary>Solution</summary>

With $x_1=2x_2$ we have $1000x_1-1990x_2=1000x_1-995x_1=5x_1$. In general all pairs with $b_1+b_2/2=5$ give the same prices for all books in the data. The least squares problem has infinitely many solutions, and the data do not choose between them.

The unusual book has 100 pages on 100 sheets. The three equations predict 540, 1,040 and $-98{,}960$ cents. For a book that breaks the rule the choice is all that matters.

With real, slightly noisy data the columns would not be exactly proportional. Then the program reports a unique solution without any warning, perhaps one with coefficients like 1,000 and $-1{,}990$, and enormous standard errors are the only sign of trouble.

</details>

## 6. What collinearity leaves alone

Let two predictors be scaled so that $S_{11}=S_{22}=1$ and $S_{12}=r$. Then the variances of $b_1$ and $b_2$ are $\sigma^2/(1-r^2)$, and their covariance is $-r\sigma^2/(1-r^2)$. Calculate the VIF for $r=0.5$, 0.95 and 0.99. How precisely are the sum and the difference of the two coefficients known for $r=0.95$?

<details>
<summary>Solution</summary>

| $r$ | VIF $=1/(1-r^2)$ | Standard error multiplied by |
|--:|--:|--:|
| 0.5 | 1.33 | 1.15 |
| 0.95 | 10.3 | 3.2 |
| 0.99 | 50.3 | 7.1 |

A correlation of 0.5 is harmless. For $r=0.95$ one needs about ten times as many observations for the same precision as with uncorrelated predictors.

For the sum and the difference, add the variances and twice the covariance with its sign:

```math
\mathrm{Var}(b_1+b_2)=\frac{2\sigma^2-2r\sigma^2}{1-r^2}=\frac{2\sigma^2}{1+r},\qquad\mathrm{Var}(b_1-b_2)=\frac{2\sigma^2}{1-r} .
```

For $r=0.95$ these are $1.03\sigma^2$ and $40\sigma^2$, against $2\sigma^2$ each for $r=0$. The sum is known even *better* than with uncorrelated predictors, and the difference hardly at all.

</details>

## 7. Good food in bad places

In a city the quality of the food and the location of a restaurant are independent when it opens, and half of all restaurants are good in each respect. Those that have neither good food nor a good location soon close. A guide examines the restaurants that exist and finds: "In good locations the food is worse." Calculate the shares. What would happen in a regression of the food on the location with "still open" as a further predictor?

<details>
<summary>Solution</summary>

Of four equally frequent kinds of restaurants three survive: good food in a good location, bad food in a good location, and good food in a bad location. So among the survivors the food is good in half of the good locations and in *all* bad ones. The guide has observed correctly.

But the location does not spoil the food. Those with bad food in a bad location are missing from the picture. A relation between two independent causes has been created by looking only at cases with the same consequence.

"Still open" is a consequence of both, like the weeks until the flat is let in the note. A regression with this predictor compares open restaurants with open ones and produces the same false relation. Without it, but with the closed restaurants in the data, the slope would be about zero.

</details>
