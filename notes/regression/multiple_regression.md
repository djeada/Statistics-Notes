# Multiple Linear Regression

In the note on [simple regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md) we compared eight made-up flats and found that a square metre costs 9 euros a month. Now we also learn how far each flat is from the centre of the town:

| Size $x_1$ (m²) | 30 | 40 | 45 | 50 | 60 | 65 | 70 | 80 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Distance $x_2$ (km) | 1 | 4 | 2 | 5 | 4 | 3 | 5 | 8 |
| Rent $y$ (euros per month) | 570 | 625 | 685 | 645 | 815 | 935 | 930 | 955 |

Fit a line for the rent against the distance alone, and something odd comes out: each kilometre away from the centre *raises* the rent by 43 euros. Do people pay to live far out?

Of course not. The table shows what happens. The flats further out are larger. The simple regression gives the distance the credit for the square metres. And the regression on size alone has made the same kind of mistake in the other direction: the large flats lie far out, where rents are lower, and so space looked cheaper than it is.

*Multiple regression* takes several predictors at once and asks for each of them: what difference does it make among cases that are alike in the others?

## Compare like with like

Before any theory, look at the table again. Two flats lie at 4 km. The one with 60 m² costs 190 euros more than the one with 40, which is 9.50 euros per square metre. Two flats lie at 5 km. Here 20 m² more cost 285 euros, or 14.25 per square metre. On average that makes 11.9 euros per square metre at equal distance. This is much more than the 9 euros of the simple line.

Such direct comparisons are honest, but they use only four of the eight flats. With a third variable we would hardly find two flats that agree in everything. A model lets all flats take part:

$$
Y_i=\beta_0+\beta_1x_{i1}+\beta_2x_{i2}+\varepsilon_i .
$$

As before, $\beta_0+\beta_1x_1+\beta_2x_2$ is the mean rent of all flats with size $x_1$ and distance $x_2$, and $\varepsilon_i$ is the error with mean 0 and variance $\sigma^2$. The coefficient $\beta_1$ is the difference in mean rent between flats that differ by one square metre and have the *same distance*. The model claims that this difference is the same at every distance. That is an assumption, and we come back to it.

## The coefficients by hand

Least squares again makes $\mathrm{SSE}=\sum(y_i-b_0-b_1x_{i1}-b_2x_{i2})^2$ as small as possible. As in simple regression, the solution passes through the point of means, here 55 m², 4 km and 770 euros. So we measure everything from the means and need only $b_1$ and $b_2$. Setting both derivatives to zero gives the *normal equations*

$$
S_{11}b_1+S_{12}b_2=S_{1y},\qquad S_{12}b_1+S_{22}b_2=S_{2y},
$$

where $S_{12}=\sum(x_{i1}-\bar x_1)(x_{i2}-\bar x_2)$ and so on. The sums are

| $S_{11}$ | $S_{12}$ | $S_{22}$ | $S_{1y}$ | $S_{2y}$ |
|--:|--:|--:|--:|--:|
| 1950 | 195 | 32 | 17,550 | 1380 |

and the equations $1950b_1+195b_2=17{,}550$ and $195b_1+32b_2=1380$ have the solution

$$
b_1=\frac{17{,}550\cdot32-195\cdot1380}{1950\cdot32-195^2}=\frac{292{,}500}{24{,}375}=12,\qquad
b_2=\frac{1950\cdot1380-195\cdot17{,}550}{24{,}375}=-30 .
$$

With $b_0=770-12\cdot55+30\cdot4=230$ the fitted model is

$$
\hat y=230+12x_1-30x_2 .
$$

At equal distance a square metre costs 12 euros, and at equal size a kilometre lowers the rent by 30. The sign of the distance has turned round.

![Left: rent against size with the distance written into each point; three parallel lines for 2, 5 and 8 km are steeper than the single dashed line. Right: rent against size after removing what distance predicts](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/multiple_regression_flats.svg)

In the left panel each orange line shows the model for one distance. They have the slope 12. The small flats lie near the upper line and the largest near the lowest, so the dashed line through all of them is flatter.

## What "holding the others fixed" means

Nobody has held anything fixed. We observed eight flats. How can the calculation know what happens at constant distance?

It uses the part of the size that the distance does *not* predict. Regress size on distance. The slope is $195/32=6.1$ m² per kilometre, and each flat has a residual: it is larger or smaller than expected for its distance. Regress the rent on the distance and take the residuals, too: the flat is dearer or cheaper than expected for its distance. The right panel plots one against the other. The slope of this simple regression is exactly 12.

To see why, solve the second normal equation for $b_2$ and insert it into the first:

$$
b_1=\frac{S_{1y}-S_{12}S_{2y}/S_{22}}{S_{11}-S_{12}^2/S_{22}}=\frac{9140.6}{761.7}=12 .
$$

The denominator is the sum of squares of the residuals of size, and the numerator is their product with the residuals of rent. The general statement, for any number of predictors, is called the Frisch-Waugh-Lovell theorem.

It also shows the price of the adjustment. The sizes vary by $S_{11}=1950$, but only $761.7$ of it, 39 percent, is left after removing what the distance predicts. The coefficient rests on this remainder. If nothing is left, there is nothing to compare.

## Confounding

The first normal equation, divided by $S_{11}$, connects the two results for size:

$$
\frac{S_{1y}}{S_{11}}=b_1+b_2\frac{S_{12}}{S_{11}},\qquad\text{in numbers}\qquad9=12-30\cdot0.1 .
$$

On the left is the slope of the simple regression. On the right, 0.1 is the slope of distance on size: a flat with 10 m² more is on average 1 km further out. So the simple slope is the slope at equal distance plus a detour through the omitted variable. In the same way, for the distance, $43.1=-30+12\cdot6.09$.

The detour vanishes in two cases: if the omitted variable has no influence on the response ($b_2=0$), or if it is uncorrelated with the predictor ($S_{12}=0$). Otherwise the simple regression is off by the product, and the sign of the product tells the direction. This is a useful tool when a variable has *not* been measured. One can often guess the two signs.

A variable that influences both the predictor and the response is a *confounder*. In an experiment, chance decides who gets which value of the predictor. Then nothing can be systematically correlated with it, not even causes that nobody thought of. A regression only adjusts for the variables that are in it.

Should one therefore put in everything that was measured? No. What a variable does depends on its place among the causes.

![Three diagrams with size and rent: distance as a common cause, the number of rooms on the way from size to rent, and the weeks until the flat is let as a consequence of both](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/multiple_regression_roles.svg)

The *distance* influences size (land is cheaper further out, so flats are larger) and rent. It belongs in the model. The *number of rooms* is a way in which size raises the rent. With the rooms in the model, the coefficient of size answers another question: what are more square metres worth without a further room? That may be interesting, but it is not the whole effect of size. The *weeks until the flat was let* are a consequence of size and rent. To compare only flats that took equally long creates a relation between size and rent that does not exist among all flats. Such a variable should stay out.

The data cannot decide between these diagrams. That takes knowledge of the subject.

## The matrix form

With more predictors, writing out sums becomes tedious. Put the responses into a vector $y$ and the predictors into the *design matrix* $X$ with one row per flat, one column per predictor, and a first column of ones for the intercept:

```math
X=\begin{bmatrix}1&30&1\\1&40&4\\\vdots&\vdots&\vdots\\1&80&8\end{bmatrix},\qquad
y=\begin{bmatrix}570\\625\\\vdots\\955\end{bmatrix},\qquad
Y=X\beta+\varepsilon .
```

The predictions are $\hat y=Xb$. Whatever $b$ we choose, $Xb$ is a combination of the columns of $X$, so the possible predictions form a plane through the origin in a space with eight dimensions. The data $y$ do not lie in this plane. The closest point of the plane is the foot of the perpendicular. There the residual vector $y-Xb$ is at right angles to every column:

$$
X^T(y-Xb)=0,\qquad\text{hence}\qquad X^TXb=X^Ty .
$$

These are the normal equations once more. For the flats,

```math
\begin{bmatrix}8&440&32\\440&26150&1955\\32&1955&160\end{bmatrix}
\begin{bmatrix}230\\12\\-30\end{bmatrix}=\begin{bmatrix}6160\\356350\\26020\end{bmatrix} .
```

If no column is a combination of the others, $X^TX$ can be inverted and $b=(X^TX)^{-1}X^Ty$.

The scatter of the estimates follows quickly. Insert $Y=X\beta+\varepsilon$ to get $b=\beta+(X^TX)^{-1}X^T\varepsilon$. The errors have mean zero, so $b$ is right on average, provided that the model contains the right variables. The errors are independent with variance $\sigma^2$, so the [covariance matrix](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md) of $b$ is

$$
(X^TX)^{-1}X^T\cdot\sigma^2I\cdot X(X^TX)^{-1}=\sigma^2(X^TX)^{-1} .
$$

The standard error of $b_j$ is the square root of its diagonal entry, with $\sigma^2$ replaced by the estimate

$$
s^2=\frac{\mathrm{SSE}}{n-k-1}=\frac{3750}{8-2-1}=750,\qquad s=27.4\text{ euros}.
$$

Here $k$ is the number of predictors. One degree of freedom is spent for each of them and one for the intercept.

```python
import numpy as np
import statsmodels.api as sm

size = np.array([30, 40, 45, 50, 60, 65, 70, 80])
distance = np.array([1, 4, 2, 5, 4, 3, 5, 8])
rent = np.array([570, 625, 685, 645, 815, 935, 930, 955])
X = np.column_stack([np.ones(8), size, distance])
print(np.linalg.solve(X.T @ X, X.T @ rent))
fit = sm.OLS(rent, X).fit()
print("standard errors:", fit.bse.round(3))
print("p-values:       ", fit.pvalues.round(4))
```

```text
[230.  12. -30.]
standard errors: [37.312  0.992  7.746]
p-values:        [0.0016 0.0001 0.0117]
```

(Libraries avoid $X^TX$ and work on $X$ itself with a QR or singular value decomposition, because forming the product loses accuracy. For eight flats it does not matter.)

## Intervals and tests

If the errors are normal, $(b_j-\beta_j)/\mathrm{SE}(b_j)$ has a [t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) with $n-k-1=5$ degrees of freedom and $t_{0.975,5}=2.571$:

| | estimate | SE | 95% interval | t | p-value |
|---|--:|--:|---|--:|--:|
| size (euros per m²) | 12 | 0.99 | 9.4 to 14.6 | 12.09 | 0.0001 |
| distance (euros per km) | −30 | 7.75 | −50 to −10 | −3.87 | 0.012 |

The t test for the distance asks: do we need it, *if size is already in the model*? The answer depends on what else is in the model. In the regression with distance alone its p-value was 0.13.

The *F test* compares two models of which one contains the other. If $q$ predictors are superfluous, leaving them out raises SSE only by chance. The statistic

$$
F=\frac{(\mathrm{SSE}_{\text{small}}-\mathrm{SSE}_{\text{big}})/q}{\mathrm{SSE}_{\text{big}}/(n-k-1)}
$$

then has an [F distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/f_distribution.md) with $q$ and $n-k-1$ degrees of freedom. For the distance, $F=(15{,}000-3750)/750=15$. That is the square of $t=-3.87$, and the p-value is the same. Against a model without any predictor, whose SSE is $\mathrm{SST}=172{,}950$, we get $F=(169{,}200/2)/750=112.8$. This is the "overall F" in the output of most programs. It tests whether *all* slopes are zero. The [analysis of variance](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/analysis_of_variance.md) is built on the same comparison.

## How good is the fit?

$R^2=1-3750/172{,}950=0.978$, up from 0.913 with size alone. But $R^2$ cannot fall when a predictor is added, because the bigger model could always choose the coefficient 0. Add a column of random numbers to our two predictors, and SSE drops by a fifth on average, and $R^2$ rises to 0.983. Whoever adds five columns to eight flats reaches $R^2=1$ and has learned nothing.

The *adjusted* $R^2$ divides each sum of squares by its degrees of freedom:

$$
R^2_{\text{adj}}=1-\frac{\mathrm{SSE}/(n-k-1)}{\mathrm{SST}/(n-1)}=1-\frac{750}{24{,}707}=0.970 .
$$

It falls if a new predictor does too little. But "too little" is a low bar: it rises whenever the new t value is larger than 1 in size, which happens to a useless variable here in 37 percent of cases. To choose a model for prediction, test it on data that were not used for the fit, as described in [validation and model selection](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md).

## Collinearity

What if two predictors nearly say the same? The variance of a coefficient can be written as

$$
\mathrm{Var}(b_j)=\frac{\sigma^2}{S_{jj}(1-R_j^2)},
$$

where $R_j^2$ comes from the regression of predictor $j$ on all others. $S_{jj}(1-R_j^2)$ is the remainder that we met above. The factor $1/(1-R_j^2)$ is the *variance inflation factor*, VIF. For the flats $R_1^2=0.61$ and $\mathrm{VIF}=2.56$. The standard error is $\sqrt{2.56}=1.6$ times what it would be with uncorrelated predictors. (It is nevertheless smaller than in the simple regression, 0.99 against 1.13, because the distance also explains a good part of the errors.)

![500 simulated pairs of estimates; with uncorrelated predictors a small round cloud, with correlation 0.95 a long narrow cloud along the line on which the sum is 2](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/multiple_regression_collinearity.svg)

The figure shows simulated estimates of two coefficients whose true values are both 1, from 30 observations each. On the left the predictors are uncorrelated. On the right they have the correlation 0.95 and a VIF of 10. The single coefficients scatter three times as much, and some even have the wrong sign. Their *sum*, however, is as well known as ever. The data show clearly what the two do together, but not how to divide it between them.

In the extreme case one predictor is an exact function of the others. Enter the size in square metres and again in square feet, and the two columns are proportional. Then infinitely many pairs of coefficients give the same predictions, $X^TX$ has no inverse, and the question what a square foot costs at a fixed number of square metres has no answer. Some programs stop, some drop a column, and some silently pick one of the solutions.

What should one do about strong collinearity? Often nothing. Predictions within the range of the data do not suffer, and neither do the coefficients of other variables. If the single coefficients matter, one needs data in which the predictors vary separately. Leaving out one of the two makes the standard error small and the answer wrong if the variable was a confounder: 9 with a small standard error is not better than 12. *Ridge regression* accepts a small bias on purpose. It minimizes $\mathrm{SSE}+\lambda\sum b_j^2$ and has the solution $(X^TX+\lambda I)^{-1}X^Ty$ for centred and standardized predictors. The *lasso* uses $\lambda\sum|b_j|$ and sets some coefficients to exactly zero. Both help prediction, but their coefficients can no longer be read as differences between flats.

## What "linear" allows

The model has to be linear in the *coefficients*. The columns of $X$ may be anything that can be calculated: $x^2$ for a curve, $\log x$, or a column of zeros and ones for a balcony, whose coefficient is then the mean difference between flats with and without one.

A product of two predictors is called an *interaction*. In

$$
Y=\beta_0+\beta_1x_1+\beta_2x_2+\beta_3x_1x_2+\varepsilon
$$

a square metre is worth $\beta_1+\beta_3x_2$, which may depend on the distance. The three lines in the figure would no longer be parallel. Note that $\beta_1$ alone now is the price of a square metre at distance 0, a different quantity from before. For our flats the estimate of $\beta_3$ is 0.09 with a standard error of 0.29. Eight flats cannot tell whether the lines are parallel.

The other assumptions are those of the simple regression, and so are the checks. With several predictors one plots the residuals against the *fitted values* and against each predictor. For data in the order of time one also looks at neighbouring residuals. The Durbin-Watson statistic

$$
D=\frac{\sum_{i=2}^n(e_i-e_{i-1})^2}{\sum_{i=1}^ne_i^2}
$$

is near 2 if they are uncorrelated and near 0 if each resembles the one before. For flats without an order it means nothing. [Lesson 13](https://github.com/djeada/Statistics-Notes/blob/main/course/13-multiple-regression-and-confounding/theory.md) of the course applies all of this to advertising, and [lesson 15](https://github.com/djeada/Statistics-Notes/blob/main/course/15-residual-analysis-and-model-diagnostics/theory.md) treats the diagnostics.

## Questions

**1.** For a flat of 80 m² at 1 km from the centre the model predicts $230+960-30=1160$ euros. Both values occur in the table. Why should you be careful?

<details>
<summary>Answer</summary>

Each value occurs, but not together. All large flats in the data are far out, so this is an extrapolation, although it does not look like one. The standard error of the mean rent is 46 euros there, against 22 for 80 m² at 8 km. And even the 46 assume that the model still holds for large flats in the centre.

</details>

**2.** Which is the more important predictor, distance with $-30$ or size with 12?

<details>
<summary>Answer</summary>

The coefficients have different units and cannot be compared. Multiply each by the standard deviation of its predictor: a typical difference in size (16.7 m²) goes with 200 euros, a typical difference in distance (2.1 km) with 64. For these flats size matters more. In a town with a larger spread of distances the answer could be different, so it is a statement about the data and not about nature.

</details>

**3.** A program reports p-values of 0.40 and 0.35 for two predictors and 0.0001 for the overall F test. Is something broken?

<details>
<summary>Answer</summary>

No. Each t test asks whether one predictor is needed when the other is present. If the two are strongly correlated, each can replace the other, and neither is needed *in addition*. The F test asks whether both can go, and they cannot. This is the long narrow cloud in the figure: it excludes (0, 0) but not (0, 2) or (2, 0).

</details>

**4.** In a survey, people who drink more coffee have more heart disease. With the number of cigarettes in the model the coefficient of coffee falls almost to zero. What are the signs in the formula for the detour? Does this prove that coffee is harmless?

<details>
<summary>Answer</summary>

Smoking raises the risk ($b_2\gt0$), and smokers drink more coffee ($S_{12}\gt0$). The product is positive, so the simple slope was too large. The adjusted result speaks for coffee, but it is no proof. Other confounders may be missing in either direction, cigarettes are reported inaccurately, and "almost zero" needs an interval that shows which effects are still possible.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/regression/multiple_regression.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/regression/multiple_regression.ipynb).
