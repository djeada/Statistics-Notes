# Descriptive Statistics: Exercises

These problems belong to the note [Descriptive Statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/descriptive_statistics.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/foundations/descriptive_statistics.ipynb). Quartiles follow the convention of the note, position $h=1+(n-1)p$ in the sorted list.

## 1. Twelve opinions

Twelve students rate a lecture from 1 (bad) to 5 (good):

$$
3,\quad 4,\quad 2,\quad 3,\quad 5,\quad 4,\quad 3,\quad 2,\quad 4,\quad 3,\quad 5,\quad 3
$$

Make a table with frequencies, relative and cumulative relative frequencies. Read the median and the mode off the table. Then calculate the mean. Which of the three assumes most about the ratings?

<details>
<summary>Solution</summary>

| rating | frequency | relative | cumulative |
|--:|--:|--:|--:|
| 1 | 0 | 0% | 0% |
| 2 | 2 | 16.7% | 16.7% |
| 3 | 5 | 41.7% | 58.3% |
| 4 | 3 | 25.0% | 83.3% |
| 5 | 2 | 16.7% | 100% |

The cumulative share passes 50% at the rating 3, so the median is 3. The mode is 3 as well. The mean is $(2\cdot2+5\cdot3+3\cdot4+2\cdot5)/12=41/12=3.42$.

The mode needs only categories, and the median needs an order. The mean needs equal steps: it treats a 5 and a 3 as exactly as good as two 4s. For ratings nobody can check that.

</details>

## 2. Two numbers missing

Of five whole numbers you know the mean 8, the median 6 and the only mode, 5. What are the smallest and the largest value that the biggest number can have?

<details>
<summary>Solution</summary>

The median is the third number in the sorted list, so two numbers are at most 6 and two at least 6. The mode 5 must appear twice, and there is room for that only below the median: 5, 5, 6, $a$, $b$. The sum is $5\cdot8=40$, so $a+b=24$. Neither can be 6, or 6 would be as frequent as 5, and they must differ from each other for the same reason.

The biggest number is therefore at least 13 (with 11) and at most 17 (with 7).

</details>

## 3. Which average?

(a) A course grade consists of 50% exam, 30% project and 20% homework. A student has 80, 90 and 70 points. (b) An investment grows by the factors 1.10, 0.95 and 1.20 in three years. What is the average growth per year? (c) A driver always fills up for 40 euros, once at 1.60 and once at 2.00 euros per litre. What did a litre cost on average?

<details>
<summary>Solution</summary>

Ask each time what the total is.

(a) The weights are given: $0.5\cdot80+0.3\cdot90+0.2\cdot70=81$ points.

(b) Growth factors are multiplied, and the total growth is $1.10\cdot0.95\cdot1.20=1.254$. The constant factor with the same effect is the geometric mean $\sqrt[3]{1.254}=1.0784$, a growth of 7.84% per year. The arithmetic mean 1.0833 would promise $1.0833^3=1.271$, which is more than there is.

(c) The totals are 80 euros and $40/1.60+40/2.00=25+20=45$ litres, so a litre cost $80/45=1.78$ euros and not 1.80. The same money buys more of the cheap petrol, so the cheap price counts more. Somebody who always buys 40 *litres* does pay 1.80 on average.

</details>

## 4. A moving fence

Nine parcels weigh 12, 15, 11, 18, 20, 14, 16, 13 and 19 kg. Find the quartiles and the boxplot fences. Then a tenth parcel arrives. Is it flagged if it weighs 40 kg? And if it weighs 26 kg?

<details>
<summary>Solution</summary>

Sorted: 11, 12, 13, 14, 15, 16, 18, 19, 20. The positions are $h=1+8p=3$, 5 and 7, so $Q_1=13$, the median is 15 and $Q_3=18$. The IQR is 5 and the fences lie at $13-7.5=5.5$ and $18+7.5=25.5$.

With a tenth parcel heavier than 20 kg the positions are $h=1+9p=3.25$, 5.5 and 7.75:

```math
Q_1=13+0.25\cdot1=13.25,\qquad Q_3=18+0.75\cdot1=18.75 ,
```

and the median is 15.5. The upper fence moves to $18.75+1.5\cdot5.5=27$. The quartiles do not depend on how heavy the tenth parcel is. So 40 kg is flagged. The 26 kg are not, although they lie beyond the old fence at 25.5. A value takes part in setting the limit by which it is judged. If new parcels are to be checked one by one, calculate the fence from the old ones and leave it there.

</details>

## 5. Zeros and hundreds

A machine writes only 0 or 100. (a) In ten records there are five of each. Find the mean and the standard deviation, both with $n$ and with $n-1$. How many records lie near the mean? (b) Now a share $p$ of a long record is 100. Find the mean and the standard deviation (divided by $n$). For which $p$ is the spread largest?

<details>
<summary>Solution</summary>

(a) The mean is 50. Every record is exactly 50 away from it, so the mean squared distance is $50^2=2500$ and the root is 50. With $n-1$ we get $\sqrt{25000/9}=52.7$. No record lies near the mean.

(b) The mean is $100p$. A share $p$ lies $100(1-p)$ above it and a share $1-p$ lies $100p$ below it, so

```math
\sigma^2=p\cdot100^2(1-p)^2+(1-p)\cdot100^2p^2=100^2p(1-p) .
```

This is largest at $p=1/2$. For $p=0.1$ the mean is 10 and the standard deviation $100\sqrt{0.09}=30$. No data between 0 and 100 can have a larger standard deviation (divided by $n$) than 50, so somebody who reports 60 for a percentage has made a mistake.

</details>

## 6. The tallest bar

A library draws the ages of 90 visitors: 20 are under 10, 30 are from 10 to under 20, 40 are from 20 to under 60. In the picture the bars have the heights 20, 30 and 40, and the caption says: "Most of our visitors are adults, and few are children." What is wrong, and how should the bars look?

<details>
<summary>Solution</summary>

The last class is four times as wide as the others, so its bar has four times the width *and* the greatest height. The eye compares areas, and they stand in the ratio $200:300:1600$. To make the area show the count, divide by the width. The heights are then 2, 3 and 1 visitors per year of age.

Now the picture shows a library full of children and teenagers. The caption is wrong as well: 50 of the 90 visitors are under 20.

</details>

## 7. Two groups become one

Group A has 10 members, mean 20 and $s=3$. Group B has 15 members, mean 25 and $s=4$. Find the mean and the standard deviation $s$ of all 25 together, without the original data. Why is $s$ larger than in either group?

<details>
<summary>Solution</summary>

The mean is $(10\cdot20+15\cdot25)/25=23$. For the spread we need the sum of squares around 23. The note splits such a sum for any centre $c$ into the squares around the group's own mean plus $n(\bar x-c)^2$:

```math
9\cdot3^2+10\cdot(20-23)^2=81+90=171,\qquad 14\cdot4^2+15\cdot(25-23)^2=224+60=284 .
```

Together that is 455, so $s^2=455/24=18.96$ and $s=4.35$.

Of the 455, only $81+224=305$ come from differences within the groups. The other 150 exist because the groups have different means. Averaging the two standard deviations would lose exactly this part. The same split is the idea behind the [analysis of variance](https://github.com/djeada/Statistics-Notes/blob/main/notes/regression/analysis_of_variance.md).

</details>

## 8. The union and the management

Six people work in a firm and earn 30, 32, 35, 36, 38 and 400 thousand a year. "Our average salary is 95,000", says the management. "35,500 is typical", says the union. (a) Check both. (b) Can the mean and the median lie as far apart as you like? Show that they never differ by more than one standard deviation (divided by $n$).

<details>
<summary>Solution</summary>

(a) The mean is $571/6=95.2$ and the median $(35+36)/2=35.5$, so both are right. Nobody earns anything near 95. Without the 400 the mean is 34.2. The management's figure says what a head costs, the union's what people earn.

(b) Call the median $m$. The distance between the two is the size of an average of differences, and this is at most the average of the plain distances:

```math
|\bar x-m|=\left|\frac1n\sum(x_i-m)\right|\leq\frac1n\sum|x_i-m| .
```

The median makes the sum of plain distances as small as possible, so it only grows if we replace $m$ by $\bar x$. And the mean of some numbers is never larger than the root of the mean of their squares (their variance would be negative otherwise). Hence

```math
|\bar x-m|\leq\frac1n\sum|x_i-\bar x|\leq\sqrt{\frac1n\sum(x_i-\bar x)^2} .
```

In the firm the chain reads $59.7\leq62.8\leq101.6\leq136.4$. The gap can grow without limit, but only if the spread grows with it.

</details>
