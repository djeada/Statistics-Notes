# Simple Linear Regression

You are looking for a flat of 60 square metres in a certain town. What will the rent be? And how much does each additional square metre cost?

Eight flats have been let there recently (they are made up):

| Size $x$ (m²) | 30 | 40 | 45 | 50 | 60 | 65 | 70 | 80 |
|---|--:|--:|--:|--:|--:|--:|--:|--:|
| Rent $y$ (euros per month) | 570 | 625 | 685 | 645 | 815 | 935 | 930 | 955 |

Larger flats cost more, but not in a fixed way: the one with 50 m² is cheaper than the one with 45. *Regression* describes how the *mean* rent changes with the size, and leaves the rest to other causes. The simplest description is a straight line.

We shall find that a square metre costs about 9 euros. That number comes from eight flats only. So the second half of this note asks how far it can be trusted, and how far a prediction for the next flat can.

## The model

We suppose that the rent of a flat of size $x_i$ is

$$
Y_i=\beta_0+\beta_1x_i+\varepsilon_i .
$$

The line $\beta_0+\beta_1x$ is the mean rent of all flats of size $x$, a [conditional mean](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/joint_distributions.md). The *slope* $\beta_1$ is the difference between the mean rents of flats that differ by one square metre. The *error* $\varepsilon_i$ is everything else that makes flat $i$ dearer or cheaper: the floor, the view, the landlord. It has the mean 0 and the variance $\sigma^2$.

Nobody knows $\beta_0$, $\beta_1$ and $\sigma$. We estimate them from the data and call the estimates $b_0$, $b_1$ and $s$. An individual flat may lie far from the line although the model is right. It is a statement about means.

## Finding the line

A line predicts the rent $\hat y_i=b_0+b_1x_i$ for flat $i$. The difference between the actual rent and the prediction, $e_i=y_i-\hat y_i$, is the *residual*. The method of *least squares* takes the line for which the sum of the squared residuals is as small as possible,

$$
\mathrm{SSE}=\sum_{i=1}^n(y_i-b_0-b_1x_i)^2 .
$$

Why squares? Residuals of both signs must not cancel, and one large miss should count more than several small ones. The mean is the number that minimizes the squared distances to a set of values, and least squares is the same idea for a mean that moves with $x$. If the errors are normally distributed, the line is also the one that makes the data most probable.

To find the minimum, measure both variables from their means, $a_i=x_i-\bar x$ and $d_i=y_i-\bar y$. Every line can be written as $y=c+b(x-\bar x)$, where $c$ is its height at the mean size. The residual is then $(d_i-ba_i)+(\bar y-c)$. Square and add. Since the $a_i$ and the $d_i$ both add up to zero, the mixed term disappears:

$$
\mathrm{SSE}=\sum(d_i-ba_i)^2+n(\bar y-c)^2 .
$$

The second term is smallest for $c=\bar y$. The best line passes through the point of means. In the first term, multiply out and complete the square, with the abbreviations $S_{xx}=\sum a_i^2$, $S_{xy}=\sum a_id_i$ and $S_{yy}=\sum d_i^2$:

$$
S_{yy}-2bS_{xy}+b^2S_{xx}=S_{xx}\Bigl(b-\frac{S_{xy}}{S_{xx}}\Bigr)^2+S_{yy}-\frac{S_{xy}^2}{S_{xx}} .
$$

Only the bracket depends on $b$. It is zero for

$$
b_1=\frac{S_{xy}}{S_{xx}},\qquad\text{and then}\qquad b_0=\bar y-b_1\bar x .
$$

The slope is the [covariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md) of $x$ and $y$ divided by the variance of $x$, since the factors $n-1$ cancel. If all flats had the same size, $S_{xx}$ would be 0. Such data cannot tell what an extra square metre costs.

## The eight flats by hand

The means are $\bar x=55$ and $\bar y=770$.

| $x_i$ | $y_i$ | $a_i$ | $d_i$ | $a_id_i$ | $\hat y_i$ | $e_i$ |
|--:|--:|--:|--:|--:|--:|--:|
| 30 | 570 | −25 | −200 | 5000 | 545 | 25 |
| 40 | 625 | −15 | −145 | 2175 | 635 | −10 |
| 45 | 685 | −10 | −85 | 850 | 680 | 5 |
| 50 | 645 | −5 | −125 | 625 | 725 | −80 |
| 60 | 815 | 5 | 45 | 225 | 815 | 0 |
| 65 | 935 | 10 | 165 | 1650 | 860 | 75 |
| 70 | 930 | 15 | 160 | 2400 | 905 | 25 |
| 80 | 955 | 25 | 185 | 4625 | 995 | −40 |

The products add up to $S_{xy}=17{,}550$, and the squares of the $a_i$ to $S_{xx}=1950$. So

$$
b_1=\frac{17{,}550}{1950}=9,\qquad b_0=770-9\cdot55=275 .
$$

![Left: the eight flats with the fitted line and the residuals; right: the sum of squared errors for different slopes, a parabola with its minimum at 9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/simple_linear_regression_fit.svg)

Each square metre goes with 9 euros more rent, and for 60 m² we expect $275+9\cdot60=815$ euros. The intercept 275 would be the rent of a flat of size zero. It has no meaning of its own here and only fixes the height of the line.

The residuals add up to 0, and so do the products $x_ie_i$. This is no sign of a good model. It is true for every least-squares line, because otherwise a shift or a turn would improve it.

## How much does the line explain?

Without the sizes, our best prediction for each flat would be the mean, 770. The squared errors would add up to $\mathrm{SST}=S_{yy}=172{,}950$, the *total* sum of squares. With the line they add up to

$$
\mathrm{SSE}=25^2+10^2+5^2+80^2+0^2+75^2+25^2+40^2=15{,}000 .
$$

The difference is the part explained by the *regression*, $\mathrm{SSR}=\sum(\hat y_i-\bar y)^2=157{,}950$. That it fits so neatly, $\mathrm{SST}=\mathrm{SSR}+\mathrm{SSE}$, follows from the derivation: the minimum of SSE was $S_{yy}-S_{xy}^2/S_{xx}$, and $\hat y_i-\bar y=b_1a_i$ gives $\mathrm{SSR}=b_1^2S_{xx}=S_{xy}^2/S_{xx}$. The share of the explained part is

$$
R^2=\frac{\mathrm{SSR}}{\mathrm{SST}}=1-\frac{\mathrm{SSE}}{\mathrm{SST}}=\frac{S_{xy}^2}{S_{xx}S_{yy}}=0.913 .
$$

The last fraction is the square of the [correlation](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/correlation.md), so $R^2=r^2$ with $r=0.956$. About 91 percent of the variation in rent goes along with size, and 9 percent is due to other things.

$R^2$ has no unit and is easily misread. Usually the typical size of a residual is more useful,

$$
s=\sqrt{\frac{\mathrm{SSE}}{n-2}}=\sqrt{\frac{15{,}000}6}=50\text{ euros}.
$$

Why $n-2$? The line has been fitted to these very flats and lies closer to them than the true line does. The expected value of $S_{yy}$ is $\beta_1^2S_{xx}+(n-1)\sigma^2$. Of this, the line takes $b_1^2S_{xx}$, with the expectation $\beta_1^2S_{xx}+\sigma^2$ (the variance of $b_1$ is $\sigma^2/S_{xx}$, as we are about to see). What is left is $(n-2)\sigma^2$. So dividing by $n-2$ gives $\sigma^2$ on average. One says that two *degrees of freedom* have been spent, one for each coefficient.

## How far can the slope be trusted?

Eight other flats would have given another line. Suppose for a moment that the true line is $275+9x$ with $\sigma=50$, and let the computer draw the rents of eight flats of the same sizes, again and again.

![Left: 40 simulated samples give 40 lines around the true one; right: histogram of 10,000 simulated slopes with a normal curve of standard deviation 1.13](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/simple_linear_regression_sampling.svg)

The slopes scatter around the true 9 with a standard deviation of about 1.1. We can calculate it without a simulation. Insert the model into the formula for $b_1$. Because $\sum a_i=0$ and $\sum a_ix_i=S_{xx}$,

$$
b_1=\frac{\sum a_iY_i}{S_{xx}}=\beta_1+\frac{\sum a_i\varepsilon_i}{S_{xx}} .
$$

The estimate is the true slope plus a weighted sum of the errors. The errors have mean zero, so $b_1$ is right on average. They are independent with the variance $\sigma^2$, so

$$
\mathrm{Var}(b_1)=\frac{\sum a_i^2\sigma^2}{S_{xx}^2}=\frac{\sigma^2}{S_{xx}} .
$$

The slope is precise if the errors are small and if $S_{xx}$ is large, that is, with many flats of very different sizes. With $s=50$ in place of the unknown $\sigma$ we get the estimated [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md)

$$
\mathrm{SE}(b_1)=\frac s{\sqrt{S_{xx}}}=\frac{50}{\sqrt{1950}}=1.132 .
$$

If the errors are normal, $(b_1-\beta_1)/\mathrm{SE}(b_1)$ has a [t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) with $n-2=6$ degrees of freedom. Its quantile $t_{0.975,6}=2.447$ gives the 95% [confidence interval](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md)

$$
9\pm2.447\cdot1.132=9\pm2.77,\qquad\text{from }6.2\text{ to }11.8\text{ euros per m²}.
$$

The usual test asks whether $\beta_1=0$, that is, whether size matters at all:

$$
t=\frac{9-0}{1.132}=7.95,\qquad\text{p-value }0.0002 .
$$

If size had no influence, a slope this far from zero would be very rare. That is hardly news. The interval tells more: the price of a square metre may be 7 euros or 11. Eight flats do not settle it. In other cases it is the other way round, and with thousands of observations a slope can be clearly different from zero and still too small to matter.

## Two questions about 60 square metres

Our line gives 815 euros for 60 m². How accurate is this? It depends on what is meant.

*What is the mean rent of all flats of 60 m²?* The uncertainty comes from the line only. At $x_0$ its height is $\bar Y+b_1(x_0-\bar x)$. The mean $\bar Y$ and the slope $b_1$ are uncorrelated, since $\sum a_i=0$, so their variances add up:

$$
\mathrm{SE}_{\text{mean}}=s\sqrt{\frac1n+\frac{(x_0-\bar x)^2}{S_{xx}}}=50\sqrt{\frac18+\frac{25}{1950}}=18.6 .
$$

*What will the next flat of 60 m² cost?* This flat has its own error, with the variance $\sigma^2$, in addition to the uncertainty of the line:

$$
\mathrm{SE}_{\text{new}}=s\sqrt{1+\frac1n+\frac{(x_0-\bar x)^2}{S_{xx}}}=50\sqrt{1+\frac18+\frac{25}{1950}}=53.3 .
$$

Multiplied by 2.447, the first gives the *confidence interval for the mean*, 770 to 860 euros, and the second the *prediction interval*, 684 to 946 euros.

![The fitted line with a narrow band for the mean rent and a wide band for the rent of one more flat](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/simple_linear_regression_intervals.svg)

Whoever looks for a flat needs the wide band. A housing office that wants to know the general level of rents needs the narrow one. With more data the narrow band shrinks to a line. The wide band does not become narrower than about $\pm2\sigma$, because flats of the same size differ, no matter how many of them we have seen.

Both bands are narrowest at the mean size and open towards the sides. A small error in the slope has a large effect far away from the centre. At $x_0=0$ the first formula gives the standard error of the intercept, 64.7 euros.

```python
import numpy as np
import statsmodels.api as sm

size = np.array([30, 40, 45, 50, 60, 65, 70, 80])
rent = np.array([570, 625, 685, 645, 815, 935, 930, 955])
fit = sm.OLS(rent, sm.add_constant(size)).fit()
print("intercept, slope:", fit.params.round(3))
print("standard errors: ", fit.bse.round(3))
print("t of the slope:  ", fit.tvalues[1].round(2), " p-value:", fit.pvalues[1].round(4))
new = fit.get_prediction([[1, 60]])  # 1 for the intercept, 60 square metres
print("mean at 60 m2:   ", new.conf_int().round(0))
print("one flat, 60 m2: ", new.conf_int(obs=True).round(0))
```

```text
intercept, slope: [275.   9.]
standard errors:  [64.736  1.132]
t of the slope:   7.95  p-value: 0.0002
mean at 60 m2:    [[770. 860.]]
one flat, 60 m2:  [[684. 946.]]
```

## What has to be true

The formulas always give numbers. Whether they mean something depends on assumptions, and not all of them are equally important.

*The mean lies on a straight line.* If it does not, the slope is an average over different slopes, and predictions at the ends are wrong. No amount of data repairs this.

*The errors are independent.* Flats in the same building share a landlord and a location. Suppose that our eight flats stood in four buildings, always two of similar size together. They would then tell less than eight flats spread over the town, and the standard error of the slope would be too small. (If all eight stood in *one* building, a surcharge common to all would only shift the line. The slope would not suffer, but the intercept would be valid for this building alone.) The same holds for measurements that follow each other in time (see [lesson 14](https://github.com/djeada/Statistics-Notes/blob/main/course/14-spurious-correlation-and-autocorrelation/theory.md)).

*The errors have the same variance everywhere.* If rents of large flats scatter more than those of small ones, the line is still right on average, but the standard errors and the prediction band are wrong.

*The errors are normal.* This makes the t distribution exact in small samples. In large ones the confidence interval of the slope hardly needs it, thanks to the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md). The prediction interval always does, because it concerns a single error.

*The sizes are measured correctly.* Independent errors in $x$ make the slope too flat. If the sizes in the advertisements were wrong by 10 m² (standard deviation) while the true sizes vary as ours do, the expected slope would fall from 9 to about 6.6. The factor is the share of the true variance in the observed one, $279/(279+100)$.

With the first three assumptions least squares has a further merit: among all estimates that are linear in the $y_i$ and right on average it has the smallest variance. This is the Gauss-Markov theorem. It does not need normal errors.

## Look at the residuals

A plot of the residuals against $x$ shows most violations at a glance. If the model is right, it contains nothing but noise.

![Four simulated data sets with their fitted lines above and their residuals below: a proper line, a curve, growing scatter, and one far point](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/regression/simple_linear_regression_residuals.svg)

In the second column the residuals form a bow: positive at both ends and negative in the middle. The line has missed a curve. Note that its $R^2$ of 0.94 is *higher* than the 0.91 of the first column, where everything is in order. A high $R^2$ does not prove that a line is the right shape.

In the third column the residuals form a funnel, so the variance grows with $x$. A logarithm of $y$, weights, or standard errors that allow for unequal variances can help.

In the last column a single point lies far to the right of all others. It has pulled the line towards itself. Without it the slope would be 0.41 instead of 0.64. Its residual is nevertheless not dramatic, precisely because the line has followed it. The influence of a point depends on its *leverage*

$$
h_i=\frac1n+\frac{(x_i-\bar x)^2}{S_{xx}},
$$

which for our smallest and largest flat is 0.45 and for the others at most 0.24. [Lesson 15](https://github.com/djeada/Statistics-Notes/blob/main/course/15-residual-analysis-and-model-diagnostics/theory.md) of the course continues with Cook's distance and tests for the variance, and [lesson 12](https://github.com/djeada/Statistics-Notes/blob/main/course/12-linear-and-nonlinear-regression/theory.md) shows what to do about curves.

For our eight flats such a plot can only reveal gross errors. Eight points always form some pattern.

## What the line does not say

For a flat of 150 m² the formula predicts 1625 euros, with a prediction interval from 1332 to 1918. Do not believe it. The largest flat in the data has 80 m². The interval includes the uncertainty of the coefficients, but not the possibility that large flats follow another line.

Nor does the slope say what happens if you *change* $x$. An owner who joins two rooms and adds 10 m² cannot count on 90 euros more. We have compared different flats, and large flats may also differ in other respects. Perhaps they lie further outside, where rents are lower. Then the 9 euros mix two effects, and the true price of space is higher. The note on [multiple regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/multiple_regression.md) follows this suspicion with the same eight flats and confirms it.

## Questions

**1.** You can pay 900 euros. To find the size of a typical flat at this rent, a friend solves $900=275+9x$ and gets 69.4 m². Regressing size on rent gives another answer. Which one, and why?

<details>
<summary>Answer</summary>

The slope of size on rent is $S_{xy}/S_{yy}=17{,}550/172{,}950=0.1015$ m² per euro. The predicted size is $55+0.1015\cdot(900-770)=68.2$ m². The two lines are different because one minimizes vertical and the other horizontal distances. The question was for the mean size of flats with a given rent, so size must be the response. The product of the two slopes is $R^2$, and only if all points lie on a line do both agree.

</details>

**2.** You may choose the eight flats that you visit. Which sizes between 30 and 80 m² give the smallest standard error of the slope? What is the drawback?

<details>
<summary>Answer</summary>

Four of 30 and four of 80 m². Then $S_{xx}=8\cdot25^2=5000$ and, with $\sigma=50$, the standard error is $50/\sqrt{5000}=0.71$ instead of 1.13. But with only two sizes a straight line always fits the two means. A curve in between would remain undetected.

</details>

**3.** A tenants' association calls every flat of 60 m² that costs more than 860 euros "overpriced", because the 95% interval ends there. What is wrong?

<details>
<summary>Answer</summary>

770 to 860 is the interval for the *mean* rent. It says how well the mean is known and nothing about how far single flats spread around it. If the line and $s=50$ were exact, about 18 percent of all flats of this size would cost more than 860, which is only 0.9 standard deviations above the mean.

</details>

**4.** By mistake each of the eight flats is entered twice. What happens to the line, to $R^2$ and to the t value?

<details>
<summary>Answer</summary>

The line and $R^2$ stay the same. All sums of squares double, but the divisor of $s^2$ grows from 6 to 14, so $s=\sqrt{30{,}000/14}=46.3$ and the standard error falls to $46.3/\sqrt{3900}=0.74$. The t value rises from 7.95 to 12.1. The computer takes the copies for new information. Dependent observations do the same to a lesser degree.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/regression/simple_linear_regression.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/regression/simple_linear_regression.ipynb).
