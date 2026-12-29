# Correlation and Regression Quiz

Notes: [Covariance](../notes/joint_distributions_and_covariance/covariance.md), [Correlation](../notes/joint_distributions_and_covariance/correlation.md), [Simple Linear Regression](../notes/regression/simple_linear_regression.md), [Multiple Regression](../notes/regression/multiple_regression.md), [Logistic Regression](../notes/regression/logistic_regression.md), [Analysis of Variance](../notes/regression/analysis_of_variance.md)

Questions about covariance and correlation, about fitting a line and trusting it, and about models with several predictors or a yes-or-no response. All data are made up.

#### Q. Two variables have covariance 12, and their standard deviations are 3 and 5. What is their **correlation**?

* [ ] 0.08
* [ ] 0.48
* [x] 0.8
* [ ] 12

> **Explanation:** $r = \frac{s_{xy}}{s_x s_y} = \frac{12}{3 \times 5} = 0.8$. Dividing by both standard deviations removes the units. It also shows that the covariance of these two variables can never exceed 15.

#### Q. All sales figures $y$ of a shop are **doubled**, the temperatures $x$ stay the same. What happens to the slope of the line and to the correlation $r$?

* [x] The slope doubles, $r$ stays the same
* [ ] Both double
* [ ] The slope stays the same, $r$ doubles
* [ ] Both stay the same

> **Explanation:** The slope has a unit, sales per degree, and follows the scale of $y$. The correlation has none and does not change if a variable is multiplied by a positive number or shifted. So $r$ says how closely the points follow a line, and nothing about how steep the line is.

#### Q. For $x = -2, -1, 0, 1, 2$ the response is exactly $y = x^2$. What does the **correlation** say?

* [ ] $r = 1$, because $x$ determines $y$ completely
* [ ] $r$ is close to 1, because the curve is smooth
* [ ] $r = 0$, so the two variables are independent
* [x] $r = 0$, although $x$ determines $y$ completely

> **Explanation:** The products of the deviations cancel, because $y$ falls on the left just as it rises on the right. A correlation of zero only means that there is no linear trend. Independent variables have correlation zero, but not the other way round.

#### Q. For $x = 1, 2, 3, 4, 5$ the values of $y$ are 1, 2, 4, 8 and 100. What are **Pearson's and Spearman's** coefficients?

* [ ] Both are 1
* [ ] Both are below 1
* [ ] Pearson's is 1, Spearman's is below 1
* [x] Spearman's is 1, Pearson's is below 1

> **Explanation:** The order of the $y$ values is the same as that of the $x$ values, so the ranks agree perfectly. Pearson's coefficient asks for a straight line and gives 0.75. A rank correlation does not notice how far away the last point is, only that it is the largest.

#### Q. Among all applicants, the entrance test and the later success correlate with 0.6. A company hires only the **best tenth** in the test. What will it find among the people it has hired?

* [x] A correlation closer to zero, because the scores hardly differ
* [ ] A correlation above 0.6, because only good people are left
* [ ] A correlation of 0.6, because the test is the same
* [ ] A negative correlation, because the best ones get bored

> **Explanation:** The correlation compares the trend with the whole scatter. If the test scores of all employees lie in a narrow range, the trend has little room, while the other influences on success scatter as before. The company may wrongly conclude that its test is useless.

#### Q. A study finds that cities with more ice-cream sales have more drownings. What is the most reasonable interpretation?

* [x] A third variable, such as hot weather, may drive both
* [ ] Ice-cream consumption causes drowning
* [ ] Drowning causes higher ice-cream sales
* [ ] The correlation must be a calculation error

> **Explanation:** Correlation does not establish causation. Hot weather raises both ice-cream sales and swimming, and a confounder like this can produce a strong correlation without any causal link between the two.

#### Q. In an ordinary least-squares regression that **includes an intercept**, what do the residuals always sum to?

* [ ] One
* [ ] The sum of the observed responses
* [ ] The residual standard error
* [x] Zero

> **Explanation:** If they did not, moving the line up or down would make the sum of their squares smaller. As a result the fitted line passes through $(\bar{x}, \bar{y})$. This holds for every data set, so it says nothing about the quality of the fit.

#### Q. The correlation between x and y is 0.5, with $s_x = 2$ and $s_y = 10$. What is the least-squares **slope** for predicting y from x?

* [ ] 0.1
* [ ] 1.0
* [x] 2.5
* [ ] 10

> **Explanation:** $b_1 = r\frac{s_y}{s_x} = 0.5 \times \frac{10}{2} = 2.5$. The slope for predicting x from y is $0.5 \times \frac{2}{10} = 0.1$. The product of the two slopes is $r^2 = 0.25$, so they belong to different lines unless the fit is perfect.

#### Q. A fitted line has slope 2.5, and the data have $\bar{x} = 4$ and $\bar{y} = 50$. What is the predicted y at **x = 6**?

* [ ] 40
* [ ] 52.5
* [x] 55
* [ ] 65

> **Explanation:** The line passes through the means, and 6 lies 2 to the right of $\bar{x}$, so $\hat{y} = 50 + 2 \times 2.5 = 55$. The same comes out with the intercept $b_0 = 50 - 2.5 \times 4 = 40$ and $\hat{y} = 40 + 2.5 \times 6$.

#### Q. A regression of rent on size gives a slope of 9 euros per square metre. Which **reading** does this justify?

* [ ] Enlarging a certain flat by 10 m² raises its rent by 90 euros
* [ ] Of any two flats, the one with 10 m² more costs 90 euros more
* [ ] The size explains 90% of the differences in rent
* [x] Flats that are 10 m² larger cost 90 euros more on average

> **Explanation:** The slope compares the mean rents of flats of different sizes. Single flats scatter around the line. What happens if one flat is changed is a question about cause and effect, and larger flats may differ from smaller ones in other ways, such as location. The share explained is $R^2$ and not the slope.

#### Q. In a first test some pupils score **two standard deviations** above the mean. The two tests have the same mean and standard deviation and correlate with 0.6. What does the regression predict for these pupils in the second test?

* [x] 1.2 standard deviations above the mean
* [ ] 0.6 standard deviations above the mean
* [ ] 1.4 standard deviations above the mean
* [ ] 2 standard deviations above the mean

> **Explanation:** In standard units the slope is $r$, so the prediction is $0.6 \cdot 2 = 1.2$. Part of an extreme result is luck, and luck does not repeat. This regression to the mean happens without any change in the pupils, and praise or extra lessons get the credit or the blame for it.

#### Q. A simple linear regression has correlation $r = -0.6$ between x and y. What is $R^2$?

* [ ] −0.36
* [x] 0.36
* [ ] 0.6
* [ ] 0.77

> **Explanation:** In simple linear regression $R^2 = r^2 = (-0.6)^2 = 0.36$: the line explains 36% of the variation in y. The typical distance from the line is still $\sqrt{1 - 0.36} = 0.8$ of the original standard deviation.

#### Q. You collect 5,000 flats instead of 50 and fit the line again. What happens to the 95% interval for the **mean rent** at 60 m² and to the 95% **prediction interval** for the next flat of 60 m²?

* [ ] Both shrink towards zero width
* [x] The first shrinks towards zero width, the second does not
* [ ] The second shrinks towards zero width, the first does not
* [ ] Neither changes, because the flats are as different as before

> **Explanation:** With many flats the line is known almost exactly, so the interval for the mean becomes ten times as narrow. The next flat has an error of its own, and the prediction interval stays about $\pm 2s$ wide however many other flats have been seen.

#### Q. With 10,000 observations a slope has a p-value below 0.001, and $R^2 = 0.02$. What is the best **summary**?

* [ ] The results contradict each other, so one is wrong
* [ ] The predictor determines the response almost completely
* [ ] The relation is weak and therefore not significant
* [x] The relation is real but explains very little

> **Explanation:** The p-value speaks against a slope of exactly zero, and with 10,000 observations even small slopes are detected. $R^2$ says how much of the variation the predictor explains, here 2%. Whether the slope matters is a question about its size and its interval.

#### Q. A line fits with $R^2 = 0.97$, but the **residuals** are positive at both ends and negative in the middle. What does this mean?

* [x] The mean follows a curve and not a straight line
* [ ] The fit is good, since $R^2$ is close to 1
* [ ] The errors have a variance that grows with x
* [ ] The errors depend on each other over time

> **Explanation:** Around a correct line the residuals show no pattern. A bow means that the true mean bends upwards. A high $R^2$ does not prove that the shape is right, and a prediction beyond the ends would be too low here.

#### Q. The residuals of a regression form a **funnel**: they scatter more and more as x grows. What is the consequence?

* [ ] The slope is too large on average, even in large samples
* [x] The usual standard errors and prediction bands are wrong
* [ ] The residuals no longer sum to zero
* [ ] $R^2$ can no longer be calculated

> **Explanation:** With unequal variances least squares is still right on average, but the formula $s/\sqrt{S_{xx}}$ assumes one common variance. The prediction band is too wide for small x and too narrow for large x. A logarithm of the response, weights or robust standard errors can help.

#### Q. A regression with monthly data has a **Durbin-Watson** statistic of 0.4. What does this suggest?

* [x] Residuals of neighbouring months resemble each other
* [ ] Residuals of neighbouring months are uncorrelated
* [ ] Two of the predictors are nearly the same
* [ ] The residuals have an unequal variance

> **Explanation:** The statistic is about $2(1 - r_1)$, where $r_1$ is the correlation of neighbouring residuals, so 2 means none and 0.4 means about 0.8. Such data contain less information than their number suggests, and the usual standard errors are too small.

#### Q. All flats in a data set have 30 to 80 m², except one with 300 m². It has a **small residual**. What should you check?

* [ ] Nothing, because the point fits the line well
* [ ] Whether the other flats have small residuals, too
* [ ] Whether the residuals still sum to zero
* [x] How the line changes if this flat is left out

> **Explanation:** A point far from the others in x has a high leverage and pulls the line towards itself. Its small residual may be the result of this pull. If the slope changes a lot without it, the result rests on one flat.

#### Q. The predictor x is measured with an independent random error. Its true values have variance 300, the errors variance 100, and the true slope is 10. Which slope does the regression find **on average**?

* [ ] 5
* [x] 7.5
* [ ] 10
* [ ] 13.3

> **Explanation:** Errors in x flatten the slope by the share of the true variance in the observed one, $300/400 = 0.75$, so $0.75 \cdot 10 = 7.5$. More data do not help. Errors in the response only make the slope less precise and not wrong on average.

#### Q. The true model is $y = 5 + 2x_1 + 3x_2$ plus noise. On average $x_2$ rises by 0.5 when $x_1$ rises by 1. What slope does a **simple** regression of y on $x_1$ find?

* [ ] 1.5
* [ ] 2
* [x] 3.5
* [ ] 5

> **Explanation:** The simple slope contains the detour through the variable that was left out: $2 + 3 \cdot 0.5 = 3.5$. It is the right number for predicting y from $x_1$ alone, and the wrong one for the difference that $x_1$ makes at equal $x_2$.

#### Q. In a multiple regression, the other predictors explain 75% of the variance of predictor $x_1$. By which factor does this increase the **standard error** of its coefficient, compared with uncorrelated predictors?

* [ ] 1.33
* [x] 2
* [ ] 4
* [ ] 16

> **Explanation:** The variance inflation factor is $1/(1 - R_1^2) = 1/0.25 = 4$. It belongs to the variance, so the standard error grows by $\sqrt{4} = 2$. Only a quarter of the differences in $x_1$ is its own and can tell something about its effect.

#### Q. A model with $k = 4$ predictors fitted to $n = 25$ observations has $R^2 = 0.80$. What is the **adjusted $R^2$**?

* [ ] 0.80
* [x] 0.76
* [ ] 0.84
* [ ] 0.64

> **Explanation:** $R^2_{adj} = 1 - (1 - 0.80)\frac{25 - 1}{25 - 4 - 1} = 1 - 0.2 \times \frac{24}{20} = 0.76$. The ordinary $R^2$ never falls when a predictor is added, not even for a column of random numbers. The adjusted one falls if the new predictor does too little.

#### Q. Eight flats are described by an intercept and **seven predictors**, among them the last digit of the phone number. The model has $R^2 = 1$. What does this show?

* [ ] The seven predictors contain everything that matters for the rent
* [ ] The phone number is a proxy for the location of the flat
* [x] Nothing, because eight coefficients can fit any eight values exactly
* [ ] The errors are zero, so the t tests are exact

> **Explanation:** With as many coefficients as observations no degrees of freedom are left, and the fit is perfect for any numbers whatsoever. Only new flats can show whether the model predicts anything.

#### Q. You want to know how much a fertilizer raises the harvest **in total**. Should the height of the plants in midsummer be in the regression as well?

* [ ] Yes, because it raises $R^2$
* [ ] Yes, because every measured variable reduces bias
* [x] No, because part of the effect passes through it
* [ ] No, because it is correlated with the harvest

> **Explanation:** The fertilizer makes the plants grow, and taller plants bear more. At equal height only the rest of the effect would remain. A variable that lies on the way from cause to effect stays out, while a common cause of both belongs in. The data alone cannot tell the two apart.

#### Q. Groups A, B and C have the means 20, 26 and 23. A regression uses $x_1 = 1$ for group B and $x_2 = 1$ for group C, else 0. Which **equation** does least squares give?

* [x] $\hat{y} = 20 + 6x_1 + 3x_2$
* [ ] $\hat{y} = 0 + 26x_1 + 23x_2$
* [ ] $\hat{y} = 23 + 6x_1 + 3x_2$
* [ ] $\hat{y} = 20 + 26x_1 + 23x_2$

> **Explanation:** Group A has both variables at 0, so the intercept is its mean, and each coefficient is a difference from group A. The overall F test of this regression is the analysis of variance: SSR is SSB, SSE is SSW, and $R^2$ is the share $\eta^2$ of the variation between the groups.

#### Q. In a logistic regression, a predictor has coefficient $\beta = 0.693$. What happens to the **odds** of the outcome when that predictor increases by one unit?

* [ ] They increase by 0.693
* [x] They roughly double
* [ ] They roughly halve
* [ ] The probability increases by 69.3 percentage points

> **Explanation:** The coefficient is added to the log-odds, so the odds are multiplied by $e^{0.693} \approx 2$. The probability does not double: from 0.5 it rises to 0.67, and from 0.9 only to 0.95.

#### Q. A logistic regression gives the log-odds $-1 + 0.5x$ of passing an exam after x hours of study. What is the **probability** of passing after 4 hours?

* [ ] 0.27
* [ ] 0.50
* [x] 0.73
* [ ] 1.00

> **Explanation:** The log-odds are $-1 + 0.5 \cdot 4 = 1$, the odds $e^1 = 2.72$, and the probability is $2.72/3.72 = 0.73$. A straight line for the probability itself would sooner or later leave the range from 0 to 1. The line for the log-odds has no such limit.
