# Covariance: Exercises

These problems belong to the note [Covariance](https://github.com/djeada/Statistics-Notes/blob/main/notes/joint_distributions_and_covariance/covariance.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/joint_distributions_and_covariance/covariance.ipynb).

## 1. Four pupils

Four pupils practise 2, 4, 6 and 8 hours and then play 1, 5, 4 and 10 pieces without a mistake. Find the sample covariance. What happens to it if everybody practises 100 hours more, and what if the pieces are counted in thirds? Find the variance of the sum of both columns from the covariance and check it directly.

<details>
<summary>Solution</summary>

Both means are 5. The deviations are $-3,-1,1,3$ and $-4,0,-1,5$, their products 12, 0, $-1$ and 15, and

```math
s_{xy}=\frac{26}3=8.67 .
```

A shift changes no deviation, so 100 more hours change nothing. Counting thirds multiplies every $y$ by 3 and the covariance too: 26.

The variances are $20/3=6.67$ and $42/3=14$. So the sum has the variance $6.67+14+2\cdot8.67=38$. Directly: the sums are 3, 9, 10 and 18 with mean 10, and $(49+1+0+64)/3=38$.

</details>

## 2. Only the rules

$X$ has variance 4, $Y$ has variance 9, and their covariance is 3. Find the variances of $X+Y$, $X-Y$ and $2X-3Y$, and the covariance of $2X+1$ and $3Y-5$. For which $t$ are $X$ and $Y-tX$ uncorrelated?

<details>
<summary>Solution</summary>

$4+9+6=19$ and $4+9-6=7$. For the third, multiply out the square with the weights 2 and $-3$:

```math
2^2\cdot4+3^2\cdot9-2\cdot2\cdot3\cdot3=16+81-36=61 .
```

The constants 1 and $-5$ do nothing, so the last covariance is $2\cdot3\cdot3=18$.

$\mathrm{Cov}(X,Y-tX)=3-4t$ is zero for $t=\frac34$. This is the slope of the regression line. It takes out of $Y$ exactly the part that goes along with $X$, and the residuals are therefore uncorrelated with $X$.

</details>

## 3. Three sentences from reports

What is wrong in each? (a) "The standard deviations are 2 and 4, and the covariance is 10." (b) "Between height in meters and weight in kilograms the covariance was 0.9. After we measured in centimeters it was 90, so the more precise measurement shows a much stronger relation." (c) "The covariance is 0, so the two quantities have nothing to do with each other."

<details>
<summary>Solution</summary>

(a) The covariance can be at most $2\cdot4=8$ in size. Perhaps one number was divided by $n$ and the other by $n-1$, or a variance was reported as a standard deviation.

(b) Changing the unit multiplies every height by 100, and with it the covariance. The relation is the same. In grams instead of kilograms it would be 90,000. Only after dividing by both standard deviations can one speak of strength.

(c) A covariance of 0 excludes a linear trend and nothing else. Let $X$ be $-1$, 0 or 1 with equal probability and $Y=X^2$. Then $E[XY]=E[X^3]=0$ and $E[X]=0$, so the covariance is 0, and yet $X$ determines $Y$.

</details>

## 4. The same patients or others?

A drug for blood pressure is tested. In the population, a single measurement has the variance 100, and two measurements of the same person at different times have the covariance 80. Plan A measures 20 people before and after the treatment. Plan B treats 20 people and compares them with 20 others. What is the variance of the mean difference in each plan? How many people does Plan B need to be as precise as Plan A? When would Plan A gain nothing?

<details>
<summary>Solution</summary>

In Plan A one difference has the variance $100+100-2\cdot80=40$, and the mean of 20 has $40/20=2$. In Plan B the two groups are independent, so the variance is $100/20+100/20=10$.

For the same precision Plan B needs $200/n=2$, so $n=100$ in each group, 200 people instead of 20. What makes people different from each other, such as age or weight, is in both measurements of a person and cancels in the difference.

With covariance 0, Plan A would have the variance $200/20=10$ too. It would still need only half as many people, since everyone is measured twice. But Plan A has a weakness that no variance shows: if all blood pressures fall in summer, it takes the season for the drug. The best plan measures before and after, *and* has a control group.

</details>

## 5. Ones and sixes

A die is thrown $n$ times. Let $X$ be the number of ones and $Y$ the number of sixes. What sign do you expect for the covariance? Calculate it, and the correlation. (Write $X$ and $Y$ as sums over the throws.)

<details>
<summary>Solution</summary>

A throw that gives a one cannot give a six, so many ones leave less room for sixes. The sign should be negative.

Let $A_i$ be 1 if throw $i$ is a one and 0 otherwise, and $B_i$ the same for a six. Multiply out $\mathrm{Cov}(\sum A_i,\sum B_j)$. Different throws are independent and contribute nothing. For the same throw, $A_iB_i=0$ always, so

```math
\mathrm{Cov}(A_i,B_i)=0-\frac16\cdot\frac16=-\frac1{36},\qquad \mathrm{Cov}(X,Y)=-\frac n{36} .
```

Each count has the variance $n\cdot\frac16\cdot\frac56=\frac{5n}{36}$, so the correlation is $-\frac15$ for every $n$. The covariance grows with the number of throws, and the correlation does not. With a coin instead of a die, heads and tails would have the correlation $-1$, because there is nothing else for a throw to be.

</details>

## 6. The direction of largest variance

Two variables have the covariance matrix

```math
S=\begin{bmatrix}4&3\\3&9\end{bmatrix} .
```

Find weights $a_1,a_2$ with $a_1^2+a_2^2=1$ for which $a_1X+a_2Y$ has the largest possible variance. How large is it? Why is it more than 9?

<details>
<summary>Solution</summary>

The variance $a^TSa$ is largest in the direction of the eigenvector with the largest eigenvalue, and it equals that eigenvalue. The eigenvalues solve

```math
(4-\lambda)(9-\lambda)-9=\lambda^2-13\lambda+27=0,\qquad \lambda=\frac{13\pm\sqrt{61}}2 ,
```

which gives $10.41$ and $2.59$. For the larger one, $(4-10.41)a_1+3a_2=0$, so $a_2=2.14\thinspace a_1$. Scaled to length 1 this is $a=(0.42,\ 0.91)$.

$Y$ alone has the variance 9. Turning a little towards $X$ adds some of the covariance and costs less of the variance of $Y$. The two eigenvalues add up to $13=4+9$: turning the axes redistributes the total variance and does not change it. The first direction carries $10.41/13=80$ percent of it, which is how principal component analysis would report the result.

</details>

## 7. The mean and the deviations

$X_1,\ldots,X_n$ are independent with the same variance $\sigma^2$. Show that the mean $\bar X$ is uncorrelated with each deviation $X_i-\bar X$. What does this mean for $\bar x$ and $s$ of normal data?

<details>
<summary>Solution</summary>

In $\mathrm{Cov}(\bar X,X_i)$ only the term of $\bar X$ with the same number $i$ contributes, and it has the weight $1/n$. So $\mathrm{Cov}(\bar X,X_i)=\sigma^2/n$. The variance of the mean is $\sigma^2/n$ as well, hence

```math
\mathrm{Cov}(\bar X,X_i-\bar X)=\frac{\sigma^2}n-\frac{\sigma^2}n=0 .
```

This holds for every distribution with a finite variance. For normal data, mean and deviations are jointly normal, and then uncorrelated means independent. So $\bar x$ says nothing about $s$, a fact on which the [t distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md) is built. For skewed data it fails. In samples from a distribution with a long right tail, a large value raises both $\bar x$ and $s$, though the mean is still uncorrelated with every single deviation.

</details>
