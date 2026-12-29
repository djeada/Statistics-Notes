# Student's t Distribution: Exercises

These problems belong to the note [Student's t Distribution](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/student_t_distribution.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/sampling_and_sampling_distributions/student_t_distribution.ipynb).

## 1. Reading a report backwards

A report says only: "16 patients, 95% interval for the mean 47.7 to 56.3." It was calculated with $t_{0.975,15}=2.131$. Recover the mean, the estimated standard error and the standard deviation. Is a true mean of 50 compatible with the data? What would a 99% interval be ($t_{0.995,15}=2.947$)?

<details>
<summary>Solution</summary>

The mean is the middle, 52. Half of the width is 4.3, so the estimated standard error is $4.3/2.131=2.0$ and $s=2.0\cdot\sqrt{16}=8$.

For $\mu=50$ we get $t=(52-50)/2=1.0$. Values beyond $\pm1$ have the probability 0.33 under $t(15)$, so 50 fits well. We could have seen this without calculating, since 50 lies inside the interval.

The 99% interval is $52\pm2.947\cdot2$, from 46.1 to 57.9. An interval, the sample size and the word "mean" contain everything that is needed. A report that gives only a p-value does not allow this.

</details>

## 2. Three measurements

Three measurements give 12, 14 and 19 (invented numbers). Is a true mean of 10 plausible? For two degrees of freedom the probability can be calculated by hand:

$$
P(|T|>t)=1-\frac{t}{\sqrt{2+t^2}} .
$$

Check first that this formula belongs to the density of $t(2)$, which is $f(t)=(2+t^2)^{-3/2}$.

<details>
<summary>Solution</summary>

At $t=0$ the formula gives 1, as it must. Its derivative is

```math
-\frac{\sqrt{2+t^2}-t\cdot t/\sqrt{2+t^2}}{2+t^2}=-\frac{2}{(2+t^2)^{3/2}}=-2f(t),
```

and $P(|T|>t)$ loses exactly this much when $t$ grows, once on each side.

The mean is 15, the squared deviations are $9+1+16=26$, so $s^2=13$ and the estimated standard error is $\sqrt{13/3}=2.08$. Then $t=(15-10)/2.08=2.40$ and

```math
P(|T|>2.40)=1-\frac{2.40}{\sqrt{2+5.77}}=0.14 .
```

A mean of 10 cannot be ruled out, although all three values lie above it. The normal curve would have given 0.016.

</details>

## 3. Bigger effect, weaker evidence

Five patients improved by 4, 5, 6, 5 and 5 points. In a second hospital five patients improved by 4, 5, 6, 5 and 50 points. Calculate $t$ for the hypothesis of no improvement in both cases. How can the second hospital have the larger mean and the smaller $t$? What does $t$ approach if the last value grows without limit?

<details>
<summary>Solution</summary>

In the first hospital the mean is 5, $s^2=2/4=0.5$, the estimated standard error $\sqrt{0.5/5}=0.32$ and $t=15.8$, with a p-value of 0.0001.

In the second the mean is 14, the squared deviations add up to $100+81+64+81+1296=1622$, so $s^2=405.5$, the estimated standard error is 9.0 and $t=1.55$ with a p-value of 0.20. The value 50 has raised the mean by 9 points and the standard error to 28 times its size.

If the last value $M$ is much larger than all others, they are practically zero. The mean is $M/5$, and the squared deviations add up to $M^2(1-\frac15)$. So $s^2=M^2/5$, the standard error is $\sqrt{M^2/25}=M/5$, and $t$ approaches 1. A single outlier can never make a t test significant, but it can prevent it. Look at the data. Perhaps the 50 is a typing error for 5.

</details>

## 4. Twenty rows, four patients

Four patients are measured five times each. Their average changes are 1, 6, 3 and 10, and the five readings of a patient hardly differ. A program receives all 20 rows and reports $t=6.4$ with 19 degrees of freedom, $p=0.000004$. What is the right analysis if the question is about patients in general?

<details>
<summary>Solution</summary>

Patients in general are represented by four patients, not by 20. The readings of one patient repeat the same information. So use one number for each patient. The mean is 5, the squared deviations are $16+1+4+25=46$, $s^2=46/3=15.3$, and the estimated standard error is $\sqrt{15.3/4}=1.96$. This gives

```math
t=\frac{5}{1.96}=2.55\quad\text{with 3 degrees of freedom},
```

and a p-value of 0.084. Seen in this way there is only weak evidence.

The program made two mistakes at once. It divided by $\sqrt{20}$ instead of $\sqrt4$, and it claimed 19 degrees of freedom for a spread that it knows from four patients. Five readings each are still useful. They make each patient's average more precise, but they do not make it a fifth patient.

</details>

## 5. When the small group is the noisy one

A group of 5 has $s_1=10$, a group of 50 has $s_2=2$. The means differ by 5. Calculate $t$ once with the pooled variance and once with Welch's method. Which result do you believe?

<details>
<summary>Solution</summary>

The pooled variance is $(4\cdot100+49\cdot4)/53=11.2$, dominated by the large quiet group. The estimated standard error becomes $\sqrt{11.2\left(\frac15+\frac1{50}\right)}=1.57$ and $t=3.18$ with 53 degrees of freedom, so $p=0.002$.

Welch leaves the groups apart: $\sqrt{100/5+4/50}=\sqrt{20.08}=4.48$ and $t=1.12$. For the degrees of freedom his formula gives $20.08^2/(20^2/4+0.08^2/49)=4.03$, and $p=0.33$.

Welch is right. Nearly all of the uncertainty comes from the mean of the five noisy values, and this is known with only 4 degrees of freedom. Pooling lends the small group the quietness of the large one. If instead the *large* group is the noisy one, pooling makes the standard error too big, and real differences are missed.

</details>

## 6. How many cars?

You want a 95% interval that reaches only 1 metre to each side, and you expect a standard deviation of about 3 metres. Find the sample size, first with 1.96 and then with the t quantiles $t_{0.975,34}=2.032$, $t_{0.975,36}=2.028$ and $t_{0.975,37}=2.026$. How much is the last step worth?

<details>
<summary>Solution</summary>

With 1.96 the condition $1.96\cdot3/\sqrt n\leq1$ gives $n\geq34.6$, so 35. With 35 cars the t quantile is 2.032, and the interval reaches $2.032\cdot3/\sqrt{35}=1.03$ metres, a little too far. For 37 cars it is $2.028\cdot3/\sqrt{37}=1.0002$, and for 38 cars 0.986. So 38 is the answer.

The three additional cars are a refinement of a guess. If the standard deviation turns out to be 4 instead of 3, the interval reaches 1.31 metres. It is more useful to ask how sure one is about the 3 metres, and to plan with a value near the upper end of what is plausible.

</details>

## 7. The quantile 12.71 in a picture

Let $X_1$ and $X_2$ be independent normal values with mean 0 and the same standard deviation. Show that

$$
T=\frac{\bar X}{S/\sqrt2}=\frac{X_1+X_2}{|X_1-X_2|} .
$$

The point $(X_1,X_2)$ lies in a round cloud, so every direction is equally likely. Use this to find $t_{0.975,1}$ with nothing but an angle.

<details>
<summary>Solution</summary>

For two values $S=|X_1-X_2|/\sqrt2$, so $S/\sqrt2=|X_1-X_2|/2$. Divide $\bar X=(X_1+X_2)/2$ by it.

$X_1+X_2$ measures how far the point lies along the diagonal, and $X_1-X_2$ how far away from it, both with the same factor. If $\alpha$ is the angle between the direction of the point and the diagonal line, between $0^\circ$ and $90^\circ$, then $|T|=1/\tan\alpha$. A large $|T|$ means that the point lies almost on the diagonal, where both values are nearly equal.

All angles are equally likely. The smallest 5% of them lie below $0.05\cdot90^\circ=4.5^\circ$, and

```math
t_{0.975,1}=\frac{1}{\tan4.5^\circ}=12.71 .
```

This is the lamp from the note on the [central limit theorem](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/central_limit_theorem.md) again. A random direction and a tangent lead to the Cauchy distribution, and that is $t(1)$.

</details>
