# Analysis of Categorical Data: Exercises

These problems belong to the note [Analysis of Categorical Data](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.ipynb).

## 1. Satisfied with age

A survey asked 150 people in each of three age groups how satisfied they are (invented numbers).

| Age | Low | Medium | High |
| --- | ---: | ---: | ---: |
| 18 to 34 | 40 | 60 | 50 |
| 35 to 54 | 30 | 70 | 50 |
| 55 and older | 20 | 40 | 90 |

Calculate the expected counts, $X^2$ and Cramér's $V$. For 4 degrees of freedom the 0.95 quantile is 9.49. Which cell contributes most? May one conclude that getting older makes people satisfied?

<details>
<summary>Solution</summary>

The columns have the totals 90, 170 and 190. The three groups are equally large, so each row expects a third of them: 30, 56.7 and 63.3. The contributions $(O-E)^2/E$ are

| Age | Low | Medium | High |
| --- | ---: | ---: | ---: |
| 18 to 34 | 3.3 | 0.2 | 2.8 |
| 35 to 54 | 0.0 | 3.1 | 2.8 |
| 55 and older | 3.3 | 4.9 | 11.2 |

Their sum is 31.7, far above 9.49. A third of it comes from the older people with high satisfaction, 90 instead of 63.3, with the residual 3.35. The association is certain but not strong: $V=\sqrt{31.7/(450\cdot2)}=0.19$.

The table compares different people of different ages at one moment. Those who are over 55 today also grew up in other times, and perhaps the dissatisfied ones refuse to answer more often. To see what getting older does, one has to ask the same people again after years.

</details>

## 2. Risk almost four times as high?

Of 100 people who worked with a solvent, 30 developed a rash, and of 200 others 20 did. A newspaper writes: "The risk is almost four times as high." Where does this number come from, and what is right? For which kind of disease would the mistake be harmless?

<details>
<summary>Solution</summary>

The risks are $30/100=0.30$ and $20/200=0.10$, so the risk is *three* times as high. The newspaper used the odds ratio,

```math
\frac{30\cdot180}{70\cdot20}=3.86 ,
```

and read it as a ratio of risks. If the risk really were 3.9 times as high, it would be 0.39, and the odds ratio would be 5.8.

For rare diseases the two agree. With risks of 3 and 1 in a thousand the odds ratio is $\frac{3/997}{1/999}=3.006$. But then another trap opens. "Three times the risk" sounds the same in both cases, while the solvent harms 20 more people out of 100 in the first and 2 more out of 1,000 in the second. State the two risks, and nobody has to guess.

</details>

## 3. Goals by chance

In 100 matches of a league a team scored no goal 34 times, one goal 33 times, two goals 20 times, three 9 times and four 4 times (invented numbers). Does a Poisson distribution fit? Put "three or more" into one class. How many degrees of freedom are there, and why?

<details>
<summary>Solution</summary>

The mean must be estimated from the data: $(33+2\cdot20+3\cdot9+4\cdot4)/100=1.16$ goals. A Poisson distribution with this mean leads to the expected counts

| Goals | 0 | 1 | 2 | 3 or more |
| --- | ---: | ---: | ---: | ---: |
| Observed | 34 | 33 | 20 | 13 |
| Expected | 31.3 | 36.4 | 21.1 | 11.2 |

and $X^2=0.88$. Four classes would leave 3 degrees of freedom. One more is lost because the mean was chosen to suit the data. For 2 degrees of freedom the p-value is $e^{-0.44}=0.64$. (With 3 it would be 0.83. The fit would look better than it is.)

The model is not in conflict with the data. That does not prove that goals are independent events with a constant rate. With 100 matches a moderate deviation, such as a weaker effort after a lead, would hardly be visible.

</details>

## 4. The better hospital

Hospital A cured 50 of 100 patients and hospital B 70 of 100. The test gives $X^2=8.33$ and $p=0.004$. Then somebody separates the mild and the severe cases:

| | Mild | Severe |
| --- | ---: | ---: |
| A | 18 of 20 | 32 of 80 |
| B | 64 of 80 | 6 of 20 |

Where would you go? How can both views be correct, and what does the small p-value mean here?

<details>
<summary>Solution</summary>

Hospital A is better in both groups: 90% against 80% of the mild cases and 40% against 30% of the severe ones. Everybody knows whether his own case is mild or severe, so everybody should go to A.

A has the lower total because it treats mostly severe cases. The total compares A's severe cases with B's mild ones. If both had half of each kind, A would cure $(90+40)/2=65$% and B $(80+30)/2=55$%.

The p-value is right about its own question. The share of cured patients differs between the hospitals, and chance is a poor explanation. The better explanation is not the quality of treatment but the kind of patient. This reversal is called *Simpson's paradox*. No larger sample removes it, only a comparison of like with like, or patients who are distributed by lot.

</details>

## 5. A shortcut, and a limit

For a table with the rows $a,b$ and $c,d$ and the total $N$, show that

$$
X^2=\frac{N(ad-bc)^2}{(a+b)(c+d)(a+c)(b+d)} .
$$

Check it with the ferry of the note (18, 42, 30, 30). What is the largest value that $X^2$ can have for 8 people, four in each group? What does this mean for the p-value?

<details>
<summary>Solution</summary>

The first cell misses its expected count by

```math
a-\frac{(a+b)(a+c)}{N}=\frac{a(a+b+c+d)-(a+b)(a+c)}{N}=\frac{ad-bc}{N},
```

and the others by the same amount, up to the sign. As in the note, $X^2$ is the square of it times the sum of the four values $1/E$. With the row totals $r_1,r_2$ and the column totals $k_1,k_2$ this sum is

```math
N\left(\frac1{r_1}+\frac1{r_2}\right)\left(\frac1{k_1}+\frac1{k_2}\right)=\frac{N\cdot N\cdot N}{r_1r_2k_1k_2},
```

and the product is the formula. For the ferry $ad-bc=-720$ and $X^2=120\cdot720^2/(60\cdot60\cdot48\cdot72)=5.0$.

For 4, 0, 0, 4 the formula gives $8\cdot16^2/4^4=8$. In general $X^2$ is at most $N$. The chi-square curve assigns the p-value 0.005 to this result, but by lot the perfect separation arises in 2 of $\binom84=70$ cases, which is 0.029. With so few people the smallest honest p-value is six times what the curve claims.

</details>

## 6. Five steps up

In five age groups of 200 people each, 20, 24, 28, 32 and 36 have back pain. The chi-square test gives $X^2=6.64$ with 4 degrees of freedom and $p=0.16$. But the numbers rise with every step. Construct a test that uses the order: give the groups the values $-2,-1,0,1,2$ and look at $T=\sum_i(\text{value}\cdot\text{count})$.

<details>
<summary>Solution</summary>

Without any trend $T$ has the mean 0, because the values add up to 0 and all groups expect 28. The observed value is $T=-40-24+0+32+72=40$.

Each count has approximately the variance $200\cdot0.14\cdot0.86=24.08$, where 0.14 is the overall share, and the squares of the values add up to 10. (That the total is given makes the counts slightly dependent, but this does not affect a sum whose values add up to 0.) So $\mathrm{Var}(T)=240.8$ and

```math
z=\frac{40}{\sqrt{240.8}}=2.58,\qquad z^2=6.64,\qquad p=0.010 .
```

The statistic is the same 6.64, but now it has one degree of freedom instead of four. The chi-square test spreads its attention over all possible patterns, also a zigzag. The trend test asks one question. If the order has a meaning, it should be used, and this has to be decided before looking at the counts.

</details>
