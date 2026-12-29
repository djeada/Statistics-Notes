# Hypothesis Testing: Exercises

These problems belong to the note [Hypothesis Testing](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/hypothesis_testing.ipynb).

## 1. Four faulty pairs

Each of these pairs of hypotheses has a mistake. Find it and correct it.

(a) An inspector suspects that loaves weigh less than the promised 500 g: $H_0:\bar x=500$, $H_1:\bar x<500$.

(b) A school asks whether a new timetable changes the average mark of 72: $H_0:\mu\neq72$, $H_1:\mu=72$.

(c) A shop hopes that a new page raises the share of buyers above 4%: $H_0:p=0.04$, $H_1:p=0.05$.

(d) A doctor compares two drugs: $H_0$: "the difference is not significant".

<details>
<summary>Solution</summary>

(a) Hypotheses are about the population. The sample mean will be known, and nobody needs to test it. Right: $H_0:\mu=500$, $H_1:\mu<500$.

(b) The roles are exchanged. $H_0$ must be the exact statement, because the reference distribution is calculated from it. Right: $H_0:\mu=72$, $H_1:\mu\neq72$.

(c) The shop would be happy about 6% too, and 4.5% would also count. Right: $H_0:p\leq0.04$, $H_1:p>0.04$. The value 0.05 is useful when planning the number of visitors.

(d) Significance is a property of the result, not of the drugs. Right: $H_0:\mu_1=\mu_2$.

</details>

## 2. Under ten minutes

A courier service advertises that its deliveries take less than ten minutes on average. Twelve deliveries took 9.2 minutes on average with $s=1.5$. Test the claim one-sided and two-sided at the level 0.05, and give the 95% interval ($t_{0.975,11}=2.201$). The manager had planned a two-sided test, and after seeing the data he reports the one-sided one. What do you say?

<details>
<summary>Solution</summary>

The estimated standard error is $1.5/\sqrt{12}=0.433$ minutes, so $t=(9.2-10)/0.433=-1.85$ with 11 degrees of freedom. The one-sided p-value is 0.046 and the two-sided one 0.092. The interval is $9.2\pm2.201\cdot0.433$, from 8.25 to 10.15 minutes.

The planned test does not reject. With the change of plan the manager gives himself the 5% on the side where the data already are. If he does this whenever it helps, his false alarm rate is 10%. If the advertisement had been the question from the start, the one-sided test would have been legitimate, and even then 0.046 would be thin.

The interval is the same for both. The average may be 8.3 minutes or just above 10. Twelve deliveries are too few to advertise with.

</details>

## 3. Two buttons

Of 200 visitors who saw button A, 45 clicked. Of 180 who saw button B, 30 did. Test $H_0:p_A=p_B$ with the common standard error, and give a 95% interval for the difference. The designer of B says: "No difference, so we can take B." Is he right?

<details>
<summary>Solution</summary>

The shares are $\hat p_A=0.225$ and $\hat p_B=0.167$. If both buttons are equally good, the best estimate of the common share is $75/380=0.197$, and

```math
z=\frac{0.225-0.167}{\sqrt{0.197\cdot0.803\left(\frac1{200}+\frac1{180}\right)}}=\frac{0.058}{0.041}=1.43,
```

with the two-sided p-value 0.15. For the interval we no longer assume equal shares. The standard error is again 0.041, and the interval goes from $-0.02$ to 0.14.

So $H_0$ is not rejected, but the designer is wrong. A may be better by 14 percentage points, which would nearly double the clicks, while B can hardly be better by more than 2. Whoever has to decide today should take A. Whoever can wait should collect more visitors.

</details>

## 4. Significant here, not significant there

In a trial the treated group improved by 6 points on average, with a standard error of 2.4. The untreated group improved by 3.5 points, also with a standard error of 2.4. The report says: "The treated patients improved significantly ($p=0.012$), the untreated ones did not ($p=0.14$). The treatment works." Find the mistake, and carry out the right test.

<details>
<summary>Solution</summary>

Both p-values are correct: $6/2.4=2.5$ and $3.5/2.4=1.46$ standard errors. But each compares a group with its own beginning. The question is whether one group improved more than the *other*, and this needs a test of the difference:

```math
z=\frac{6-3.5}{\sqrt{2.4^2+2.4^2}}=\frac{2.5}{3.4}=0.74,\qquad p=0.46 .
```

The 95% interval for the effect of the treatment goes from $-4.2$ to 9.2 points. The data say almost nothing about it.

One p-value fell just below the border and the other above it, though the results themselves are close together. The untreated group is there to show how much patients improve anyway.

</details>

## 5. Help for the weakest

In a school the marks of two tests are normally distributed with the same mean and a standard deviation of 10 points, and their correlation is 0.6. The weakest 10% in the first test get extra lessons. In the second test they are 7 points better on average, with a tiny p-value in the paired t test. How much would they have gained *without* extra lessons? (The lowest 10% of a normal distribution lie on average 1.75 standard deviations below the mean.)

<details>
<summary>Solution</summary>

In the first test the group is $1.75\cdot10=17.5$ points below the average. With a correlation of 0.6 one expects it to be only $0.6\cdot17.5=10.5$ points below in the second. That is a gain of 7 points, without any lesson.

The group was chosen *because* its first result was low. A low result is partly lack of skill, which remains, and partly bad luck, which does not. This is called *regression to the mean*. The paired t test rejects correctly: the change is real. But "the mean difference is zero" was the wrong null hypothesis for the question whether the lessons helped.

The remedy is a comparison group. Choose the weakest 20% and let lots decide which half gets the lessons. Both halves will move towards the mean, and the lessons must show up as a difference between them.

</details>

## 6. Three against four

Three plants with a new soil grew 14, 15 and 90 cm, four plants with the old soil 3, 5, 6 and 8 cm. Welch's t test gives $p=0.31$. Carry out a rank test: if the soil does not matter, every choice of three of the seven ranks is equally likely for the new soil. Why does the t test see so little? And how large must two equal groups be so that a two-sided rank test can reach 0.05 at all?

<details>
<summary>Solution</summary>

The new soil has the three highest ranks. There are $\binom73=35$ possible sets of three ranks, and one of them is this extreme. On the other side there is also one, the three lowest. So the two-sided p-value is $2/35=0.057$.

For the t test the plant of 90 cm raises the mean, but it raises the standard deviation even more, and $t$ becomes small. For the ranks, 90 is simply the largest value, and 16 would have done as well.

Two groups of three allow $\binom63=20$ sets, and the smallest two-sided p-value is $2/20=0.10$. Two groups of four allow 70, and $2/70=0.029$. So four per group is the minimum.

</details>

## 7. From t to the size of the effect

An article reports only "t = 1.51, 15 people per group, not significant". Show that for two groups of equal size $n$ the pooled t statistic and Cohen's $d$ are connected by $t=d\sqrt{n/2}$. Calculate $d$. About how many people per group would have made the same $d$ significant? Would you plan the next study with this number?

<details>
<summary>Solution</summary>

With $n_1=n_2=n$ the estimated standard error is $s_p\sqrt{\frac1n+\frac1n}=s_p\sqrt{2/n}$, so

```math
t=\frac{\bar x_1-\bar x_2}{s_p\sqrt{2/n}}=d\thinspace\sqrt{\frac n2} .
```

Here $d=1.51/\sqrt{7.5}=0.55$, a medium effect by the usual labels. "Not significant" ($p=0.14$) did not mean "small".

The t quantile is about 2 for such sizes, so we need $\sqrt{n/2}\geq2/0.55$ or $n\approx26$. The exact quantile gives 27 per group.

For the next study this is too few. The new $d$ will scatter around the true one, and even if that is 0.55, half of all studies with 27 people per group would fall short. The note on [type I and type II errors](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md) shows how to plan with a margin.

</details>
