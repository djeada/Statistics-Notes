# Simple Linear Regression: Exercises

These problems belong to the note [Simple Linear Regression](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/simple_linear_regression.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/regression/simple_linear_regression.ipynb).

## 1. Five weeks of typing

Somebody learns to type and makes a test after every week $x$. The scores $y$ (invented) are

| Week $x$ | 1 | 2 | 3 | 4 | 5 |
|---|--:|--:|--:|--:|--:|
| Score $y$ | 2 | 4 | 5 | 4 | 5 |

Find the line, the residuals, $R^2$, $s$ and the 95% interval for the slope ($t_{0.975,3}=3.182$). Which assumption is doubtful before anything has been calculated?

<details>
<summary>Solution</summary>

The means are 3 and 4. With $S_{xy}=(-2)(-2)+0+0+0+2\cdot1=6$ and $S_{xx}=10$ the slope is 0.6 and the intercept $4-0.6\cdot3=2.2$. The residuals are $-0.8,0.6,1.0,-0.6,-0.2$. They add up to zero, and their squares to $\mathrm{SSE}=2.4$.

With $\mathrm{SST}=6$ we get $R^2=1-2.4/6=0.60$ and $s=\sqrt{2.4/3}=0.894$. The estimated standard error of the slope is $0.894/\sqrt{10}=0.283$, so $t=2.12$ with the p-value 0.12, and the interval is $0.6\pm3.182\cdot0.283$, from $-0.30$ to 1.50. An $R^2$ of 60% sounds like a lot, but with five points it is compatible with no progress at all.

The doubtful assumption is independence. All scores belong to one person, and a good or bad week may continue into the next. The straight line is doubtful, too. Learning is usually fast in the beginning and then levels off, and the residuals form an arch.

</details>

## 2. Weeks, days and a new zero

Take the data of problem 1. (a) Measure the time in days instead of weeks. What happens to slope, intercept, standard error of the slope, $t$ and $R^2$? (b) Measure the time from week 3 instead, $u=x-3$. What happens now, and why does the intercept suddenly have a smaller standard error?

<details>
<summary>Solution</summary>

(a) The slope becomes $0.6/7=0.0857$ points per day and its standard error $0.283/7=0.0404$. The quotient $t$ stays 2.12. The intercept, $R^2$ and all predictions stay the same. The line is the same line, only the labels on the axis have changed. This is also why a small coefficient does not mean a small influence.

(b) The slope and everything about it stay as they are. The intercept is now the height of the line at week 3, which is $\bar y=4$. Its standard error is $0.894\sqrt{\frac15}=0.40$, against $0.894\sqrt{\frac15+\frac9{10}}=0.94$ before.

The old intercept asked for the score at week 0, outside the data. The new one asks for the middle, where the line is known best. The model did not improve. We asked an easier and more useful question.

</details>

## 3. One point far away

To the five weeks a test after week 10 is added, again with the score 5. The line becomes $\hat y=3.20+0.23x$ with $R^2=0.40$. Calculate the leverage of the new point and its residual. Compare the residual with the distance of the new point from the *old* line. What do you learn about looking for outliers by their residuals?

<details>
<summary>Solution</summary>

Now $\bar x=25/6=4.17$ and $S_{xx}=50.8$, so the leverage is $\frac16+\frac{5.83^2}{50.8}=0.84$. The six leverages always add up to 2, the number of coefficients. A single point has taken 42% of that.

The residual is $5-(3.20+2.33)=-0.52$, less than some of the others. But the old line predicted $2.2+0.6\cdot10=8.2$, and the point missed this by $-3.2$. The new line has moved towards the point until little of the distance was left. In general the residual is $1-h$ times the distance from the line that was fitted *without* the point, here $-3.2\cdot0.16=-0.52$.

A small residual can thus hide the most influential point. Yet the point need not be wrong. It may be the only one that shows that learning levels off, and then not the point but the straight line should go.

</details>

## 4. Those who need it most

A clinic measures the blood pressure of its patients before and after a treatment. It plots the *change*, after minus before, against the value before and finds a clearly falling line: "The higher the pressure was, the more it fell. The treatment helps those who need it most." Show that the same picture arises if before and after are two unrelated numbers with the same variance.

<details>
<summary>Solution</summary>

Let $x$ be the value before and $y$ the value after. Since $S_{x,y-x}=S_{xy}-S_{xx}$, the slope of $y-x$ on $x$ is

```math
\frac{S_{xy}-S_{xx}}{S_{xx}}=b_1-1,
```

where $b_1$ is the slope of $y$ on $x$. If the two are unrelated, $b_1\approx0$, and the slope is about $-1$. The change has the variance $2\sigma^2$, so the correlation is $-\sigma^2/(\sigma\cdot\sqrt2\sigma)=-0.71$. A strong relation has been made out of nothing, because $x$ stands on both axes, once with a minus sign.

Realistic values lie in between. If before and after have the correlation 0.7 and nobody is treated, the correlation of the change with the initial value is still $-0.39$. A high value is partly an accident of the day and is followed by a more usual one. Whether the treatment helps those with high values more can be seen only in comparison with an untreated group.

</details>

## 5. A weak and a strong relation

Among 1,000 pupils the hours of reading explain 5% of the variation in a language test. A ministry forms ten groups of 100 pupils with equal reading time, plots the ten averages and gets $R^2=0.84$. It writes: "Reading explains 84% of success." Assume $y=\beta_0+\beta_1x+\varepsilon$ with $\sigma^2=1$ and $\beta_1^2\mathrm{Var}(x)=0.0526$, and explain both numbers.

<details>
<summary>Solution</summary>

For single pupils the explained share is about $0.0526/(0.0526+1)=0.05$. In an average of 100 pupils the errors largely cancel, and their variance is only $1/100$. The part explained by reading stays, because all pupils of a group read equally long. So for the averages the share is about

```math
\frac{0.0526}{0.0526+0.01}=0.84 .
```

Both lines have the same expected slope, and both numbers are right. They answer different questions. Reading time predicts the average of a large group very well and the result of a single child hardly at all. The sentence of the ministry is about children and quotes the number for groups.

$R^2$ is thus not a property of the relation alone. It also depends on what counts as one observation and on how widely $x$ varies. The slope and its interval are the better summary.

</details>

## 6. A line through the origin

Sometimes $y$ must be zero when $x$ is zero. Derive the least squares slope for the model $Y=\beta x+\varepsilon$ without an intercept, and calculate it for the data of problem 1. Do the residuals still add up to zero? When is it wise to leave the intercept out?

<details>
<summary>Solution</summary>

We have to minimize $\sum(y_i-bx_i)^2=\sum y_i^2-2b\sum x_iy_i+b^2\sum x_i^2$. This parabola in $b$ has its minimum at

```math
b=\frac{\sum x_iy_i}{\sum x_i^2}=\frac{66}{55}=1.2 .
```

The residuals are $0.8,1.6,1.4,-0.8,-1.0$ with the sum 2. Only the condition $\sum x_ie_i=0$ is left, because there is only one coefficient to vary. SSE is 6.8 instead of 2.4, and the slope is twice as large as with an intercept. The line has to go through the origin and pays for this in the region where the data are.

Even if the true curve goes through zero, a straight line may be a good description only between weeks 1 and 5. So leave out the intercept only if a law demands proportionality over the whole range, such as mass and volume of one material, and if the data reach close to zero. And do not compare its $R^2$ with that of an ordinary line. Many programs calculate it with $\sum y_i^2$ instead of SST, which makes it look much larger.

</details>
