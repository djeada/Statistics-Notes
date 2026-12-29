# Spatial Regression

How much cooler does a district become with more green? In the made-up town of the [previous notes](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_autocorrelation.md) we can fit a line through the nine districts. But the usual standard error of its slope assumes nine independent errors, and districts that lie side by side share weather, buildings and history. What becomes of the line, and of our confidence in it, if neighbours err together?

There are three different answers. Something may be missing from the equation. The errors may really be correlated. Or the districts may act on each other. The residuals can look the same in all three cases, but the coefficients mean different things.

## The line and its residuals

Let $x$ be the green area in units of 10 percentage points and $y$ the temperature in °C.

| | A | B | C | D | E | F | G | H | I |
|---|--:|--:|--:|--:|--:|--:|--:|--:|--:|
| $x$ | 6 | 4 | 4 | 4 | 1 | 2 | 2 | 1 | 3 |
| $y$ | 24 | 25 | 23 | 28 | 31 | 26 | 30 | 31 | 25 |

The means are 3 and 27, and $S_{xx}=22$, $S_{xy}=-32$, $S_{yy}=76$. The line of [ordinary least squares](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md) (OLS) has the slope $b_1=-32/22=-1.45$. The residual sum of squares is $76-32^2/22=29.45$, so $s^2=29.45/7=4.21$, and the estimated standard error of the slope is $\sqrt{4.21/22}=0.44$. With $t_{0.975,7}=2.36$ the 95 percent interval runs from $-2.49$ to $-0.42$ °C per 10 points of green.

![Left: temperature against green area with the fitted line; the western districts lie above it, the eastern ones below. Middle: the residuals on the map, positive in the west, negative in the east. Right: the residuals after the distance to the lake has been added, small and without pattern](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_regression_residuals.svg)

The residuals are not scattered at random over the map. In the west the line predicts too little, in the east too much. Moran's $I$ of the residuals is 0.53. For independent errors we would expect $-0.19$, and a simulation gives 0.53 or more only about once in 9,000 cases.

## First look for what is missing

A pattern in the residuals is first of all a hint that the equation lacks something: a predictor, a curve instead of a line, a difference between regions. Here the map suggests what. East of the town lies a lake. Let $k=0,1,2$ be the column of the map, that is, the distance from the western edge in kilometres, and fit both:

$$
\hat y=34.48-1.76x-2.21k .
$$

Each kilometre towards the lake lowers the temperature by 2.2 °C. The residuals shrink to less than one degree, and their Moran's $I$ of $-0.35$ is what independent errors would give ($-0.31$). The standard error of the green slope falls from 0.44 to 0.13.

The slope itself has moved too, from $-1.45$ to $-1.76$. This is no accident. The eastern districts are a little less green. The regression of $k$ on $x$ has the slope $-3/22=-0.136$, and the short equation charges this part of the lake's effect to the green area:

$$
-1.76+(-2.21)\cdot(-0.136)=-1.45 .
$$

In general, let $y=X\beta+u$, where $u$ contains everything that was left out. Insert this into the least-squares formula:

$$
b=(X^TX)^{-1}X^Ty=\beta+(X^TX)^{-1}X^Tu .
$$

If $E[u\mid X]=0$, the mean of $b$ is $\beta$. If $u$ is related to $X$, it is not, and no method that only deals with the *correlation* of the errors can repair it. So the search for a missing cause comes before everything else in this note.

## What correlated errors do

Now suppose the equation is right and only the errors are correlated, $\mathrm{Cov}(u)=\Sigma$. By the last formula least squares remains unbiased. But its variance changes. Since $b-\beta=(X^TX)^{-1}X^Tu$,

$$
\mathrm{Var}(b)=(X^TX)^{-1}X^T\Sigma X(X^TX)^{-1} .
$$

Only for $\Sigma=\sigma^2I$ does this shrink to the $\sigma^2(X^TX)^{-1}$ that every program prints. For other $\Sigma$ the printed standard errors are wrong.

In which direction? Take two errors with variance 1 and correlation 0.8. Their mean has the variance $(1+0.8)/2=0.9$ instead of 0.5, because they rarely cancel. Their difference has $2(1-0.8)=0.4$ instead of 2, because what they share drops out. A slope is built from both kinds. If the predictor changes slowly across the map, the slope compares one side of the town with the other, and whole regions of errors go astray together. If the predictor changes from neighbour to neighbour, the slope compares neighbours, and the common part cancels.

![Ratio of the true to the claimed standard error for increasing dependence of the errors: above 1 for a predictor that rises from north to south and for the green area, below 1 for a chessboard pattern](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_regression_spread.svg)

The figure shows this for our nine districts. (The strength $\lambda$ of the dependence is explained below.) For $\lambda=0.6$ the true standard error of the green slope is 1.3 times the claimed one, for a steady north-south gradient 1.5 times, and for a chessboard only 0.56 times. Most predictors in practice vary slowly, like the green area. Therefore the usual intervals are mostly too narrow, but it is not a law.

## Generalised least squares

Three thermometers show 31, 30 and 25 °C. The first two hang in the same street, and their errors have the correlation 0.8. The third is far away. What is the best estimate of the common mean?

The plain average is 28.67. It gives the street two votes of three. To do better, turn the errors into independent ones. The part of the second error that is not already contained in the first is $u_2-0.8u_1$. It is uncorrelated with $u_1$ and has the variance $1-0.8^2=0.36$, so we divide it by 0.6. Do the same with the readings and with the coefficient 1 of the mean:

| reading | transformed reading | transformed 1 |
|--:|--:|--:|
| 31 | 31 | 1 |
| 30 | $(30-0.8\cdot31)/0.6=8.67$ | $(1-0.8)/0.6=0.33$ |
| 25 | 25 | 1 |

The errors in this table are independent with variance 1, and ordinary least squares is right again (the same step is known from [time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/regression_with_arma_errors.md)):

$$
\hat\mu=\frac{31\cdot1+8.67\cdot0.33+25\cdot1}{1+0.11+1}=\frac{58.89}{2.11}=27.89 .
$$

The second thermometer counts as only 0.11 of an independent one. In terms of the original readings the weights are 0.26, 0.26 and 0.47. The variance is $1/2.11=0.47$, against 0.51 for the plain average, which would itself have claimed 0.33.

This is *generalised least squares*, GLS. In general, find a matrix $L$ with $LL^T=\Sigma$ and multiply everything by $L^{-1}$. The new errors $L^{-1}u$ have the covariance $L^{-1}\Sigma(L^{-1})^T=I$. One calls this *whitening*. Ordinary least squares on $L^{-1}y$ and $L^{-1}X$ gives

$$
b_{GLS}=(X^T\Sigma^{-1}X)^{-1}X^T\Sigma^{-1}y,\qquad\mathrm{Var}(b_{GLS})=(X^T\Sigma^{-1}X)^{-1} .
$$

After whitening, the conditions of the Gauss-Markov theorem hold. So no linear unbiased estimator has a smaller variance, for any coefficient or combination of them. The gain can be small, though. In our town with $\lambda=0.6$ it reduces the standard error of the slope by a tenth. The more important gain is that the stated standard error is true.

All this requires $\Sigma$, and nobody knows $\Sigma$. A table of $n$ observations cannot determine $n(n+1)/2$ covariances. We need a model with few parameters. For measurements at points one lets the covariance fall with the distance, for example as $\sigma_s^2e^{-d/a}$, plus an independent part $\sigma_n^2$ for each measurement. With $\sigma_s^2=4$, $a=2$ km and $\sigma_n^2=1$, two places 1 km apart have the correlation $4e^{-1/2}/5=0.49$. This is the language of [geostatistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/geostatistics.md). For areas one uses the weights of the map.

## The error model

Let the error of a district consist of an own part and a share of its neighbours' errors:

$$
y=X\beta+u,\qquad u=\lambda Wu+\varepsilon .
$$

$W$ is the [weight matrix](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_weights.md) with rows that add up to 1, and the $\varepsilon_i$ are independent with variance $\sigma^2$. Solve for $u$:

$$
u=(I-\lambda W)^{-1}\varepsilon=\varepsilon+\lambda W\varepsilon+\lambda^2W^2\varepsilon+\ldots
$$

A disturbance reaches the neighbours with the factor $\lambda$, their neighbours with $\lambda^2$, and also returns to its origin. For $|\lambda|<1$ the series converges. The covariance is $\Sigma=\sigma^2(I-\lambda W)^{-1}\bigl((I-\lambda W)^{-1}\bigr)^T$. For two districts that are each other's only neighbour,

```math
\Sigma=\frac{\sigma^2}{(1-\lambda^2)^2}\begin{bmatrix}1+\lambda^2&2\lambda\\2\lambda&1+\lambda^2\end{bmatrix},
```

and with $\lambda=0.5$ the correlation is $2\lambda/(1+\lambda^2)=0.8$, that of the two thermometers. So $\lambda$ is not itself a correlation.

Whitening is easy here, since $(I-\lambda W)u=\varepsilon$. For a given $\lambda$, transform $y$ and $X$ with $I-\lambda W$ and use least squares. To find $\lambda$ it is not enough to make the sum of squares small. The [likelihood](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md) of normal errors contains a second term, because the density of $y$ is that of $\varepsilon$ times the factor by which the transformation stretches volumes:

$$
\ln L=\ln|\det(I-\lambda W)|-\frac n2\ln(2\pi\sigma^2)-\frac{1}{2\sigma^2}\sum_i\varepsilon_i^2 .
$$

Without the determinant, a transformation that merely squeezes everything together would look like a good fit.

```python
import numpy as np
from scipy.optimize import minimize_scalar

x = np.array([6, 4, 4, 4, 1, 2, 2, 1, 3])
y = np.array([24, 25, 23, 28, 31, 26, 30, 31, 25])
row, column = np.divmod(np.arange(9), 3)
W = (abs(row[:, None] - row) + abs(column[:, None] - column) == 1).astype(float)
W /= W.sum(axis=1, keepdims=True)
X = np.column_stack([np.ones(9), x])

def fit(lam):
    A = np.eye(9) - lam * W
    b = np.linalg.lstsq(A @ X, A @ y, rcond=None)[0]
    variance = np.mean((A @ (y - X @ b)) ** 2)
    return np.linalg.slogdet(A)[1] - 9 / 2 * (np.log(2 * np.pi * variance) + 1), b

best = minimize_scalar(lambda lam: -fit(lam)[0], bounds=(-0.99, 0.99), method="bounded")
print(round(best.x, 2), fit(best.x)[1].round(2), round(-best.fun, 1))
```

```text
0.85 [31.46 -1.63] -14.8
```

The estimate is $\hat\lambda=0.85$, and the log-likelihood rises from $-18.1$ for the simple line to $-14.8$. But the line with the lake reaches $-6.3$ with the same number of parameters. The error model has noticed the pattern without knowing its cause.

This is also visible afterwards. The raw residuals $y-Xb$ of a GLS fit may and should be correlated, since the model says so. One has to look at the whitened ones, here $(I-\hat\lambda W)(y-Xb)$. Their Moran's $I$ is still 0.38. The model has not dealt with the pattern, and it is back to the search for causes. (Whitened residuals are only nearly independent, because they were fitted, so compare them with simulations from the model. For measurements at points, the variogram of the residuals takes the place of Moran's $I$. And as in any regression, look for unequal variances and for single places that pull the line towards them.)

Where the model is right, it does its work. We simulated a region of 10 by 10 districts 2,000 times with $\lambda=0.6$ and a slowly varying predictor. The usual 95 percent intervals of least squares contained the true slope in 85 percent of the cases, those of the error model in 94 percent, although $\lambda$ had to be estimated each time. Maximum likelihood divides by $n$ and ignores that the estimation of the mean uses up information. *Restricted* maximum likelihood (REML) corrects this, and for small $n$ it is worth it.

## The lag model

In the error model a green park in E changes the temperature of E and of no other district. But cooler air drifts. If the *temperature* of the neighbours acts on a district, the outcome itself appears on the right side:

$$
y=\rho Wy+X\beta+\varepsilon .
$$

This looks like an ordinary regression with the neighbours' mean as one more predictor. It is not, because the neighbours' temperature depends in turn on our own. Everything is determined at once, and we have to solve for $y$:

$$
y=(I-\rho W)^{-1}(X\beta+\varepsilon) .
$$

Two things follow.

*Least squares is the wrong tool.* For two districts, solving gives $y_2=\ldots+(\rho\varepsilon_1+\varepsilon_2)/(1-\rho^2)$. So the predictor $y_2$ in the equation of district 1 contains the error $\varepsilon_1$ of this equation, with the covariance $\rho\sigma^2/(1-\rho^2)$. That violates $E[u\mid X]=0$. In 2,000 simulated regions with $\rho=0.5$, least squares on $Wy$ and $x$ gave 0.55 on average, and this error does not vanish with more districts. Maximum likelihood, with the same determinant as above, gave 0.49. Instrumental variables are another way, and the neighbours' predictors $WX$ offer themselves for this. In Python the package `spreg` does both, and its documentation [derives the likelihood](https://pysal.org/spreg/notebooks/13_ML_estimation_spatial_lag.html).

*The coefficient is not the effect.* The change of all outcomes when the predictor of district $j$ rises by one unit is column $j$ of the matrix $(I-\rho W)^{-1}\beta$. Take $\beta=-1.2$ and $\rho=0.5$ and give E 10 points more green.

![Two maps of the cooling when only E becomes greener: in the error model E cools by 1.20 degrees and nothing else changes; in the lag model E cools by 1.33, its side neighbours by 0.27 and the corners by 0.13](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_regression_impacts.svg)

In the lag model E cools by 1.33 °C, more than $\beta$, because the cooled neighbours act back on it. The side neighbours cool by 0.27 °C and the corners by 0.13 °C. To report this in few numbers, one takes averages over all districts. The *direct effect* is the mean of the diagonal, here $-1.34$. The *total effect* is the mean of the row sums. Since the rows of $W$ add up to 1, it is

$$
\frac{\beta}{1-\rho}=\frac{-1.2}{0.5}=-2.40 ,
$$

the cooling if *every* district gets 10 points more green. The rest, $-1.06$, is the *indirect effect*, what a district gets from changes elsewhere.

## Which of them?

The two models are hard to tell apart by their residuals. With equal parameters they have the same covariance matrix $\sigma^2(I-\lambda W)^{-1}((I-\lambda W)^{-1})^T$. They differ in the mean, $X\beta$ against $(I-\rho W)^{-1}X\beta$. For our town the lag model gives $\hat\rho=0.54$ with a log-likelihood of $-17.0$. With the lake in the equation $\hat\rho$ falls to 0.04. What looked like an influence of neighbours was the lake. (Nine districts are far too few for such models in earnest. We use them because one can see everything. In the error model with the lake $\hat\lambda$ even becomes $-0.67$, and one should not try to interpret that.)

So the choice begins with the mechanism. Can the outcome of one place really act on that of the next, as with infections, house prices or drifting air? Then the lag model says something. Is there only a shared, unmeasured background? Then the error model, or a covariance that falls with the distance, fits better. If it is the neighbours' *predictor* that acts, say their parks, put $WX$ into the equation. Then nothing is determined at once, and it remains an ordinary regression whose residuals have to be checked like any others.

None of these terms turns a correlation into a cause. If green districts are also rich districts, a flexible spatial term may absorb part of the difference, but nobody knows which part. A smooth predictor and a smooth spatial term compete for the same pattern. The coefficient then moves with every change of the range or the smoothing, while the predictions hardly change. This is called *spatial confounding*. It has to be solved outside the formula, by measuring the common cause or by comparing neighbouring places that differ in their green. At the least, show how the coefficient depends on such choices.

Prediction is a different task and an easier one. For a new place one adds to $x_0^Tb$ a weighted mean of the residuals nearby, $c_0^T\Sigma^{-1}(y-Xb)$, where $c_0$ contains the covariances of the new place with the observed ones. This is [kriging](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/kriging.md) with a trend. It can work well with a wrong $\beta$, because the residuals nearby fill the gap. It works only as far as there are residuals nearby. Whoever wants to predict for another town must [test it on places far away](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_validation.md) and not on randomly omitted ones.

## Questions

**1.** A study has 100 sensors, 10 on each of 10 hills, and regresses the temperature on the height of the hill. The errors of two sensors on the same hill have the correlation 0.5, and different hills are independent. By which factor is the usual standard error of the slope too small?

<details>
<summary>Answer</summary>

The height is the same for all sensors of a hill, so only the hill means matter. A mean of 10 has the variance $\frac{\sigma^2}{10}(1+9\cdot0.5)=\frac{\sigma^2}{10}\cdot5.5$. The usual formula expects $\sigma^2/10$. So the variance is 5.5 times and the standard error $\sqrt{5.5}=2.3$ times as large. (In fact the factor is about 2.5, since $s^2$ also comes out a little too small.) The study has 10 observations rather than 100. If the predictor differed between the sensors of each hill, the common part would cancel, as on the chessboard.

</details>

**2.** After fitting an error model, a colleague maps the residuals $y-Xb$, finds a clear pattern and concludes that the model has failed. Is he right?

<details>
<summary>Answer</summary>

Not on this evidence. The model claims that these residuals are correlated, so a pattern in them agrees with it. What should be free of pattern are the whitened residuals $(I-\hat\lambda W)(y-Xb)$. If these still show one, as in our town, the model has failed.

</details>

**3.** Why is the total effect in the lag model $\beta/(1-\rho)$, and why does it not depend on the map?

<details>
<summary>Answer</summary>

Raise every predictor by 1. If all outcomes rise by the same amount $c$, the mean of the neighbours rises by $c$ too, because the rows of $W$ add up to 1. The equation says $c=\rho c+\beta$, so $c=\beta/(1-\rho)$. How this total splits into a direct and an indirect part does depend on the map. With an island, whose row is zero, the argument fails.

</details>

**4.** One model of house prices contains only the distance to the station. Another adds a flexible smooth surface. The coefficient of the distance falls from $-15$ to $-4$, and both predict equally well. Which coefficient is right?

<details>
<summary>Answer</summary>

The data cannot say. The distance to the station is itself a smooth surface, so the flexible one can take over most of its work. The first model credits the station with everything that changes in the same direction, the second gives much of it to an unnamed surface. If only predictions are needed, both will do. For the effect of the station one needs other information, such as prices before and after a new station opened, or houses close together whose way to it differs because of a railway line.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/spatial_statistics/spatial_regression.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_regression.ipynb).
