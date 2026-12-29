# Quizzes on Correlation and Regression

Each card asks one question about relations between variables. Several of them use eight made-up flats, with sizes from 30 to 80 m² and the fitted line rent = 275 + 9 · size.

## Correlation

<details>
<summary>What does Pearson's correlation coefficient measure?</summary>

How closely the points follow a straight line. It is the covariance divided by both standard deviations, so it has no unit and lies between −1 and 1:

$r = \dfrac{s_{xy}}{s_x s_y}$

The sign gives the direction. The size says nothing about how steep the line is.

</details>

<details>
<summary>What is covariance, and why is it hard to interpret?</summary>

The average product of the deviations from the two means, divided by $n - 1$ for a sample. It is positive if large values of both variables tend to come together. Its unit is the product of both units, so it changes with the scale, and only the comparison with $s_x s_y$ tells whether it is large.

</details>

<details>
<summary>Does a correlation of zero mean that two variables are independent?</summary>

No, it only means that there is no linear trend. For $x = -2, -1, 0, 1, 2$ and $y = x^2$ the correlation is 0, although $x$ determines $y$. Independent variables do have correlation zero.

</details>

<details>
<summary>When is a rank correlation better than Pearson's?</summary>

When the relation always rises or always falls but is not straight, or when single values lie far out. Spearman's coefficient is Pearson's coefficient of the ranks, so only the order counts. A curve that rises and then falls is invisible to both.

</details>

<details>
<summary>What are three ways to get a correlation without a causal effect of x on y?</summary>

A third variable influences both, as hot weather does with ice cream and drownings. The effect runs the other way round, from y to x. Or it is chance or selection, for example because only some of the cases ever got into the data.

</details>

<details>
<summary>Why must you look at a scatter plot before you quote r?</summary>

The same value of $r$ can come from a straight cloud, a curve, a single point far away, or two separate groups. The number cannot tell these apart, a plot does so at a glance.

</details>

## Linear Regression

<details>
<summary>What does simple linear regression describe?</summary>

The mean of the response as a straight line in one predictor, $Y = \beta_0 + \beta_1 x + \varepsilon$. Single values scatter around this line with the standard deviation $\sigma$. The estimates from data are written $b_0$ and $b_1$.

</details>

<details>
<summary>What does least squares minimize, and what does it give?</summary>

The sum of the squared vertical distances between the points and the line. The result is

$b_1 = \dfrac{\sum (x_i - \bar{x})(y_i - \bar{y})}{\sum (x_i - \bar{x})^2} = r \dfrac{s_y}{s_x}$

and $b_0 = \bar{y} - b_1 \bar{x}$, so the line passes through the point of the means.

</details>

<details>
<summary>How do you read a slope of 9 euros per square metre?</summary>

Flats that are 1 m² larger cost 9 euros more on average. It compares different flats and does not say what happens if one flat is enlarged.

</details>

<details>
<summary>When does the intercept have a meaning of its own?</summary>

Only if the value $x = 0$ is possible and lies near the data. For flats of 30 to 80 m² an intercept of 275 euros is not the rent of a flat without space. It just fixes the height of the line.

</details>

<details>
<summary>What is a residual, and how does it differ from an error?</summary>

The residual is what the fitted line misses, $e_i = y_i - \hat{y}_i$, and it can be calculated. The error is the distance from the true line, which nobody knows. With an intercept the residuals always sum to zero, the errors do not.

</details>

<details>
<summary>What is the difference between a confidence interval for the mean and a prediction interval?</summary>

The first one says where the mean response at a given $x$ lies and shrinks as data are added. The second one is for a single new case, which has its own error, so it stays about $\pm 2s$ wide. For flats of 60 m² they were 770 to 860 and 684 to 946 euros.

</details>

## Multiple Regression

<details>
<summary>What does a coefficient mean in a multiple regression?</summary>

The average difference in the response between cases that differ by one unit in this predictor and agree in all the others in the model. In the rent example a square metre is worth 12 euros at equal distance from the centre, and 9 euros if distance is ignored.

</details>

<details>
<summary>Why does a coefficient change when another predictor is added?</summary>

The simple slope contains a detour through the variable that was left out: its own effect times how much it changes with the predictor. For the flats $9 = 12 + (-30) \cdot 0.1$. The detour vanishes if the two predictors are uncorrelated or if the omitted one has no effect.

</details>

<details>
<summary>What does multicollinearity do to a regression?</summary>

If predictors nearly determine each other, the data cannot divide the effect between them. The coefficients get large standard errors and change a lot from sample to sample, although predictions within the range of the data may still be good.

</details>

<details>
<summary>What does the variance inflation factor tell you?</summary>

By how much the variance of a coefficient is larger than with uncorrelated predictors, $1/(1 - R_j^2)$, where $R_j^2$ comes from regressing predictor $j$ on the others. For $R_j^2 = 0.9$ it is 10, so the standard error is 3.2 times as large.

</details>

<details>
<summary>Should every measured variable go into the model?</summary>

No. A common cause of predictor and response belongs in, because it would distort the comparison. A variable on the way from the cause to the effect stays out if you want the whole effect. The data alone cannot decide which of the two a variable is.

</details>

## Assumptions of Regression

<details>
<summary>What must be true for the usual regression intervals and tests?</summary>

The mean follows the assumed line, the errors are independent, they have the same variance everywhere, and they are normal. The last point matters least for the slope in large samples and always for prediction intervals. The predictors themselves need not be normal.

</details>

<details>
<summary>What goes wrong if the error variance is not constant?</summary>

The coefficients are still right on average, but the usual standard errors, tests and prediction bands are wrong. In a plot of the residuals the spread changes like a funnel.

</details>

<details>
<summary>What goes wrong if the errors depend on each other?</summary>

Neighbouring observations repeat part of the same information, so the usual standard errors are typically too small and the results look too certain. In data ordered by time a Durbin-Watson statistic far below 2 is a sign of it.

</details>

## Coefficient of Determination (R²)

<details>
<summary>What is the coefficient of determination (R²)?</summary>

The share of the variation in the response that the model explains, $R^2 = \mathrm{SSR}/\mathrm{SST} = 1 - \mathrm{SSE}/\mathrm{SST}$. For a line with one predictor it is $r^2$: a correlation of 0.3 explains 9 percent.

</details>

<details>
<summary>What does a high R² not prove?</summary>

That the shape of the model is right, that the predictor causes the response, or that new cases will be predicted well. A line fitted to a curve can have $R^2 = 0.97$, and with as many coefficients as observations it is always 1.

</details>

<details>
<summary>What does the adjusted R² correct?</summary>

The ordinary $R^2$ never falls when a predictor is added, even a useless one. The adjusted version divides both sums of squares by their degrees of freedom:

$R^2_{adj} = 1 - \dfrac{\mathrm{SSE}/(n-k-1)}{\mathrm{SST}/(n-1)}$

With $n = 25$, $k = 4$ and $R^2 = 0.80$ it is 0.76.

</details>

## Residual Analysis

<details>
<summary>Which patterns in a residual plot are warnings?</summary>

A bow shows that the mean follows a curve, a funnel that the variance changes, and long runs of the same sign over time that the errors depend on each other. Around a correct model the residuals show no pattern.

</details>

<details>
<summary>Why can a point with a small residual still be a problem?</summary>

If its $x$ lies far from the others, it has a high leverage and pulls the line towards itself. Fit the line once without it. If the slope changes a lot, the result rests on this single point.

</details>

## Logistic Regression

<details>
<summary>What does logistic regression model, and why not a straight line?</summary>

The probability $p$ of an event. A straight line for $p$ would leave the range from 0 to 1, so the line is drawn for the log-odds, which have no limits:

$\ln \dfrac{p}{1-p} = \beta_0 + \beta_1 x$

</details>

<details>
<summary>How do you read a coefficient of 0.693 in a logistic regression?</summary>

One unit more adds 0.693 to the log-odds and multiplies the odds by $e^{0.693} = 2$. The effect on the probability depends on the start: from 0.5 it rises to 0.67, from 0.9 to 0.95.

</details>

<details>
<summary>Why is an odds ratio of 3 not the same as "three times as likely"?</summary>

Odds are $p/(1-p)$. If $p = 0.4$, the odds are 0.67, and three times that is 2, which means $p = 0.67$. That is 1.67 times as likely. Only for rare events are the two nearly the same.

</details>

<details>
<summary>How are the coefficients of a logistic regression estimated?</summary>

By maximum likelihood: one looks for the curve under which the observed yes and no answers are most probable. There is no formula, so programs approach the maximum step by step. If a predictor separates the two groups perfectly, no maximum exists and the coefficient runs off to infinity.

</details>
