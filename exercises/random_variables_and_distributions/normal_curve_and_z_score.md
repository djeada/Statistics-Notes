# The Normal Curve and Z-Scores: Exercises

These problems belong to the note [The Normal Curve and Z-Scores](https://github.com/djeada/Statistics-Notes/blob/main/notes/random_variables_and_distributions/normal_curve_and_z_score.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/random_variables_and_distributions/normal_curve_and_z_score.ipynb).

## 1. Two examinations

In the first examination the mean was 70 with a standard deviation of 8, and you had 78 points. In the second the mean was 55 with a standard deviation of 5, and you had 65. Where were you better? If the points are normally distributed, which share of the others was better than you?

<details>
<summary>Solution</summary>

The z-scores are $(78-70)/8=1$ and $(65-55)/5=2$. The second result is better, although it has fewer points. In the first examination a share of $1-\Phi(1)=0.159$ was better than you, about one in 6, in the second $1-\Phi(2)=0.023$, one in 44.

</details>

## 2. Standardize five numbers

Calculate the mean, the standard deviation $s$ and the z-scores of 4, 8, 6, 5 and 12. Check that the z-scores have the mean 0 and the variance 1. Are they now normally distributed?

<details>
<summary>Solution</summary>

The mean is 7. The squared deviations 9, 1, 1, 4 and 25 add up to 40, so $s=\sqrt{40/4}=3.16$. The z-scores are $-0.95$, $0.32$, $-0.32$, $-0.63$ and $1.58$. They add up to 0, and their squares add up to $40/10=4$, so their variance is $4/4=1$.

They are no more normal than before. The 12 is still far from the four others, with the same gaps in proportion. Standardizing changes the ruler and not the shape.

</details>

## 3. Two quantiles are enough

Of the adults in a (made-up) country, 10% are shorter than 160 cm and 5% are taller than 185 cm. Assume a normal distribution and find its mean and standard deviation. How many are taller than 195 cm?

<details>
<summary>Solution</summary>

The two statements say $\mu-1.282\sigma=160$ and $\mu+1.645\sigma=185$. Subtract them:

```math
2.927\thinspace\sigma=25,\qquad\sigma=8.54,\qquad\mu=160+1.282\cdot8.54=170.9 .
```

For 195 cm the z-score is $(195-170.9)/8.54=2.82$, and the share is $0.0024$, one in about 420.

This last number is less certain than it looks. Women and men together form a mixture of two groups, and the tail of a mixture is not that of a single normal curve.

</details>

## 4. The poorest 2.5 percent

"Monthly incomes in the town have a mean of 3,000 and a standard deviation of 2,500 euros. So 2.5% of the inhabitants earn less than $3{,}000-1.96\cdot2{,}500=-1{,}900$ euros." What went wrong? What can be said for certain about incomes above 8,000 euros?

<details>
<summary>Solution</summary>

The z-score is calculated correctly, but the step from $z=-1.96$ to 2.5% needs a normal distribution. A standard deviation nearly as large as the mean, for a quantity that is never negative, shows that the distribution has a long tail on the right.

8,000 is two standard deviations above the mean. Without the shape, only Chebyshev's inequality is left: at most $\frac14$ of the inhabitants are two or more standard deviations away. The normal curve would say 2.3%. The truth depends on the shape, and to know it one has to count.

</details>

## 5. Grades by the curve

A teacher gives the best 10% an A and the next 20% a B. The points are normal with mean 62 and standard deviation 12. Where are the limits? In the next year the class is much better and the mean is 70, with the same standard deviation. A pupil has 75 points in both years. What do you think of the system?

<details>
<summary>Solution</summary>

An A needs the quantile 0.90, $62+1.282\cdot12=77.4$ points. A or B together are the best 30%, so a B needs the quantile 0.70, $62+0.524\cdot12=68.3$.

With 75 points the pupil gets a B in the first year. In the second the limits are $85.4$ and $76.3$, and the same work is no longer worth a B. A z-score measures the place in a group. If the question is who may join the national team, that is right. If the question is who can speak French, it is wrong.

</details>

## 6. Good twice

A pupil has $z=1.5$ in mathematics and $z=1.5$ in languages. In each subject 6.7% are better. How many are better in the *sum* of both z-scores, if the two are independent? And if their correlation is $0.6$? (Assume that both are normal, and jointly so.)

<details>
<summary>Solution</summary>

The sum of the two scores is 3. For independent scores its variance is $1+1=2$, so the z-score of the sum is $3/\sqrt2=2.12$, and only 1.7% are better. With correlation $0.6$ the variance is $1+1+2\cdot0.6=3.2$, the z-score is $3/1.789=1.68$, and 4.7% are better.

Being good in two things that have little to do with each other is rarer than being good in one. So z-scores of a sum are *not* averages of the single z-scores. The sum must be standardized again with its own standard deviation.

</details>

## 7. The tail without a table

Show that $1-\Phi(z)<\varphi(z)/z$ for every $z>0$, where $\varphi$ is the density of the standard normal distribution. How good is this for $z=2$ and $z=4$?

<details>
<summary>Solution</summary>

In the tail every $t$ is larger than $z$, so $t/z>1$. Putting this factor into the integral makes it larger and also easy, because $\varphi'(t)=-t\varphi(t)$:

```math
1-\Phi(z)=\int_z^\infty\varphi(t)\thinspace dt<\int_z^\infty\frac tz\varphi(t)\thinspace dt=\frac{\varphi(z)}z .
```

For $z=2$ the bound is $0.0540/2=0.0270$ against the true $0.0228$. For $z=4$ it is $0.0000335$ against $0.0000317$, only 6% too much. The further out, the better, since the tail falls so fast that only the values just above $z$ count. In the tail beyond 4, the average value is only about $4.2$.

</details>
