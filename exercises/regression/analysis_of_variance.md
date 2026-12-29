# Analysis of Variance: Exercises

These problems belong to the note [Analysis of Variance](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/analysis_of_variance.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/regression/analysis_of_variance.ipynb).

## 1. Coffee on the table

Coffee was spilled over the table of an analysis of variance. Readable are only: four groups, 24 observations, $\mathrm{SST}=420$ and $\mathrm{SSW}=300$. Complete the table, calculate $\eta^2$ and $\omega^2$, and decide at the 5% level (the 0.95 quantile of $F(3,20)$ is 3.10).

<details>
<summary>Solution</summary>

| Source | Sum of squares | df | Mean square | F |
|---|--:|--:|--:|--:|
| between groups | 120 | 3 | 40 | 2.67 |
| within groups | 300 | 20 | 15 | |
| total | 420 | 23 | | |

SSB is what is missing from the total, $420-300=120$, and in the same way the degrees of freedom add up to $24-1=23$. Since $2.67$ is below 3.10 (the p-value is 0.076), the test does not reject.

The groups account for $\eta^2=120/420=0.29$ of the variation in these data. The corrected value is $\omega^2=(120-3\cdot15)/(420+15)=0.17$. Between "no effect shown" and "no effect" lies a lot of room here.

</details>

## 2. How long does bread keep?

Three recipes for bread are baked three times each. The loaves stay fresh for 5, 7, 9 days with recipe A, 8, 10, 12 with B and 11, 13, 15 with C (invented numbers). Calculate $F$. For two degrees of freedom in the numerator $P(F>x)=(1+2x/d_2)^{-d_2/2}$, so you can find the p-value by hand. Which conclusion may the baker draw?

<details>
<summary>Solution</summary>

The means are 7, 10 and 13, the grand mean is 10. So

```math
\mathrm{SSB}=3\cdot(9+0+9)=54,\qquad\mathrm{SSW}=8+8+8=24,\qquad F=\frac{54/2}{24/6}=6.75 .
```

The p-value is $(1+2\cdot6.75/6)^{-3}=3.25^{-3}=0.029$. If the recipes were equally good, means as different as these would come up in about 3 of 100 such experiments.

The baker may conclude that the recipes are not all equal. With nine loaves he may not yet conclude that C is the best by six days. The estimate $\omega^2=(54-2\cdot4)/(78+4)=0.56$ is clearly below $\eta^2=54/78=0.69$, which shows how much luck a small experiment can contain. He should also ask whether the three loaves of a recipe came from the same dough.

</details>

## 3. The wrong middle

A group of 4 has the mean 10, a group of 12 the mean 14. A student uses $(10+14)/2=12$ as the grand mean and gets $\mathrm{SSB}=64$. What is right? Show that a wrong middle $c$ always makes the sum too large, by $N(c-\bar y)^2$.

<details>
<summary>Solution</summary>

The grand mean is the mean of all 16 values, $(4\cdot10+12\cdot14)/16=13$. The larger group pulls it to its side. Then $\mathrm{SSB}=4\cdot3^2+12\cdot1^2=48$.

For any $c$ write $\bar y_j-c=(\bar y_j-\bar y)+(\bar y-c)$ and square:

```math
\sum_jn_j(\bar y_j-c)^2=\mathrm{SSB}+2(\bar y-c)\sum_jn_j(\bar y_j-\bar y)+N(\bar y-c)^2 .
```

The sum in the middle is zero, because the grand mean is the weighted mean of the group means. Here $64=48+16\cdot1^2$. The student's sum of squares no longer fits $\mathrm{SST}=\mathrm{SSB}+\mathrm{SSW}$, and his F is too large. With groups of equal size the two middles agree, and nobody notices the mistake.

</details>

## 4. A hundred and twenty pupils, six classes

Three methods of teaching are tried in two classes each, with 20 pupils per class. The class means are 60 and 68 for the first method, 66 and 74 for the second, 71 and 75 for the third, and within every class the standard deviation is 10. A program that receives 120 pupils reports $F=7.7$ and $p=0.0008$. Repeat the analysis with the class as the unit.

<details>
<summary>Solution</summary>

The methods have the means 64, 70 and 73, and the grand mean is 69. With six class means as data,

```math
\mathrm{SSB}=2\cdot(25+1+16)=84,\qquad\mathrm{SSW}=32+32+8=72,\qquad F=\frac{84/2}{72/3}=1.75
```

with 2 and 3 degrees of freedom. The p-value is 0.31.

The methods were assigned to classes. Two classes with the *same* method differ by up to 8 points, because of their teachers, their history or the hour of the lesson. This is the yardstick for the differences between methods. The program compared them with the scatter between pupils, as if 40 pupils had met each method independently.

More pupils per class would hardly help. The experiment needs more classes, for example twelve classes of 10 pupils.

</details>

## 5. Which F do you expect?

The true means of three groups are $\mu-4$, $\mu$ and $\mu+4$, and $\sigma=8$. Calculate $E[\mathrm{MSB}]$ for 5 and for 10 observations per group, and compare it with $\sigma^2$. How many observations per group make $E[\mathrm{MSB}]$ five times as large as $\sigma^2$? Why does $F$ grow with the sample size, although the means stay the same?

<details>
<summary>Solution</summary>

From the note, $E[\mathrm{MSB}]=\sigma^2+\frac{n\sum_j\tau_j^2}{k-1}$ for groups of equal size. Here $\sum_j\tau_j^2=16+0+16=32$, so

```math
E[\mathrm{MSB}]=64+\frac{32n}{2}=64+16n .
```

For $n=5$ this is 144, that is 2.25 times $\sigma^2$, and for $n=10$ it is 224 or 3.5 times. Five times is $64+16n=320$, so $n=16$.

A larger sample does not make the groups more different. It reduces the share of chance in the group means. MSB multiplies the scatter of the means by $n$, and so the constant part that comes from the real differences grows, while the part from chance stays at $\sigma^2$. So $F$ is no measure for the size of an effect.

</details>

## 6. Four tasters

Four people taste three wines and give points (invented):

| Taster | Wine 1 | Wine 2 | Wine 3 |
|---|--:|--:|--:|
| Ada | 4 | 6 | 8 |
| Bo | 2 | 4 | 6 |
| Cem | 7 | 8 | 12 |
| Dora | 3 | 6 | 6 |

First carry out the ordinary analysis of variance for the wines. Then take the tasters out: calculate a sum of squares for the four *rows*, in the same way as for the columns, and subtract it from SSW. What changes, and why?

<details>
<summary>Solution</summary>

The wines have the means 4, 6 and 8, the grand mean is 6, and $\mathrm{SSB}=4\cdot(4+0+4)=32$. The total is $\mathrm{SST}=78$, so $\mathrm{SSW}=46$ with 9 degrees of freedom. This gives $F=16/5.11=3.13$ and the p-value 0.093.

The tasters have the means 6, 4, 9 and 5, and their sum of squares is $3\cdot(0+4+9+1)=42$ with 3 degrees of freedom. Of the 46, only 4 remain, with $9-3=6$ degrees of freedom:

```math
F=\frac{32/2}{4/6}=24,\qquad\text{p-value }0.0014 .
```

Cem gives high marks to everything and Bo low ones. In the first analysis this counts as noise. But each taster judged all three wines, so his generosity cancels in a comparison of wines. This is the *randomized block design*, the paired t test for more than two treatments. The price is three degrees of freedom. It is well spent if the blocks really differ, and it requires that the wines were tasted in random order.

</details>

## 7. The best against the worst

Ten groups of ten are compared. The researcher skips the analysis of variance, looks for the largest and the smallest mean, and makes one t test with the common MSW for this pair. "It is only one test, so no correction is needed." How often does he find a difference if all ten true means are equal? Simulate it.

<details>
<summary>Solution</summary>

```python
import numpy as np
from scipy.stats import t

data = np.random.default_rng(5).normal(size=(20_000, 10, 10))
means = data.mean(axis=2)
msw = data.var(axis=2, ddof=1).mean(axis=1)
largest_t = (means.max(axis=1) - means.min(axis=1)) / np.sqrt(msw * 2 / 10)
print(f"false alarms: {np.mean(largest_t > t.ppf(0.975, 90)):.2f}")
```

```text
false alarms: 0.61
```

He made one test on paper but 45 in his head. The pair was chosen *because* its difference is the largest, and the t distribution describes a pair that was chosen beforehand. In well over half of all experiments with equal groups he announces a discovery.

The right yardstick for the distance between the largest and the smallest mean is the studentized range, and this is what Tukey's method uses.

</details>
