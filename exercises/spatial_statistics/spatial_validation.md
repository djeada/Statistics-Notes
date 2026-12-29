# Spatial Validation: Exercises

These problems belong to the note [Spatial Validation](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/spatial_validation.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_validation.ipynb).

## 1. A hole in the grid

Samples lie on a large square grid with a spacing of 100 m. The semivariogram is that of the note, $\gamma(h)=0.2+2.8(1-e^{-h/1.5})$ with $h$ in units of 100 m. The predictor copies the nearest sample. Which RMSE does leaving one out lead us to expect? Which one has the *worst* place in the field? Is leaving one out too optimistic here?

<details>
<summary>Solution</summary>

A left-out sample has its nearest partner at 100 m. The expected squared error is $2\gamma(1)=3.125$, the RMSE 1.77.

The worst place is the middle of a square, 71 m from four samples. There the RMSE is $\sqrt{2\gamma(0.707)}=1.58$. Over the whole field the mean distance to the nearest sample is only 38 m, and the RMSE is 1.28.

So the test is too *pessimistic*. Leaving out a sample tears a hole in the grid that is larger than any that exists in reality. With scattered samples the two agree, with samples in groups the test is too kind. "Random validation is always too optimistic" is not true. Compare the distances.

</details>

## 2. One number for the brochure

A company predicts the yield of vineyards. Leaving out single plots gives an RMSE of 0.9 t/ha, leaving out whole regions 2.4 t/ha. Of its customers 70% have plots between existing measurements, 30% live in new regions. The brochure says 0.9. The head of sales would accept the mean, $0.7\cdot0.9+0.3\cdot2.4=1.35$. Your advice?

<details>
<summary>Solution</summary>

Each value belongs to one kind of customer. For the mixture one has to average the *squared* errors:

```math
\sqrt{0.7\cdot0.9^2+0.3\cdot2.4^2}=\sqrt{2.295}=1.51 .
```

This is the RMSE over all customers, and it describes none of them. In new regions they would expect an error of 1.5 and get 2.4. Print both numbers and say for whom each holds, or better the error as a function of the distance to the nearest measured plot.

</details>

## 3. Forty stations, every day

Forty stations have measured the air for a year, which gives 14,600 rows. Three validations of the same model give these made-up values of $R^2$: 0.93 when rows are left out at random (ten folds), 0.60 when the last two months are left out, and 0.35 when whole stations are left out. Explain the first. Which counts for (a) filling the gaps of a broken instrument, (b) tomorrow's value at a station, (c) a map of the streets without a station?

<details>
<summary>Solution</summary>

In random folds each other row stays in training with probability 0.9. So for a left-out day the day before or after at the same station is there with a probability of about $1-0.1^2=0.99$. The model needs to do little more than interpolate between yesterday and tomorrow.

For (a) this is the task, if single days are missing. If the instrument fails for weeks, leave out weeks. For (b) the past must predict the future, so 0.60 is closest. Better still, predict one day at a time from everything before it. For (c) only 0.35 counts.

A *forecast* for a street without a station needs both at once: leave out a station and the future. Expect less than 0.35.

</details>

## 4. Before or after the split?

You have 60 soil samples and predict phosphorus. Which steps may be done once with all samples, and which must be repeated within each split? (a) The height of each place is read from a satellite map. (b) From 40 available columns the five with the highest correlation with phosphorus are chosen. (c) Rainfall is divided by its standard deviation. (d) A published phosphorus map is added as a predictor.

<details>
<summary>Solution</summary>

(a) Once. The height does not come from the readings and is known for every future place.

(b) Within each split. The choice has looked at the readings. In a simulation with 40 columns of pure noise, choosing once gave an $R^2$ of about 0.13 on average in ten random folds. Choosing within each fold gave $-0.25$, the honest answer.

(c) Strictly within, but it hardly matters, since no phosphorus reading is involved.

(d) The most dangerous case, because the leak lies outside your own program. If the map was made from some of your 60 samples, it contains the answers, and no split of yours can remove them. Ask which data went into it. If they are independent of your samples, the map is a good predictor.

</details>

## 5. How large would the blocks have to be?

The range of the dependence is 450 m. Blocks without a buffer should be so large that at most 20% of the test places lie within 450 m of the border of their block. How long must a side be? The field has 1000 by 800 m. What do you suggest?

<details>
<summary>Solution</summary>

In a square of side $a$ the share farther than $t$ from the border is $(1-2t/a)^2$. From $(1-900/a)^2=0.8$ follows

```math
a=\frac{900}{1-\sqrt{0.8}}=8525\text{ m},
```

19 times the range. In our field not even a single such block fits.

A buffer reaches the goal for every test place, at the price of fewer training samples. If the question is about other fields, the clean solution is to take samples in several fields and leave out whole ones.

</details>

## 6. Five regions, five hundred samples

Two models are compared by leaving out regions. Their RMSE in five regions is

| | 1 | 2 | 3 | 4 | 5 |
|---|--:|--:|--:|--:|--:|
| model A | 1.9 | 1.1 | 2.4 | 1.6 | 1.3 |
| model B | 1.7 | 1.0 | 2.6 | 1.4 | 1.2 |

A paired test over the 500 single samples gives a p-value of 0.0001 in favor of B. What does the comparison by regions say? Which do you believe?

<details>
<summary>Solution</summary>

The differences are 0.2, 0.1, $-0.2$, 0.2 and 0.1, with the mean 0.08 and the standard deviation 0.164. The estimated standard error is $0.164/\sqrt5=0.073$, so $t=1.09$ with 4 degrees of freedom, and the p-value is 0.34. A count tells the same: B wins four of five, which has the two-sided p-value $12/32=0.375$.

The test over 500 samples treats them as independent. But the errors within a region share soil and weather. It shows that B is better *in these five regions*. For a sixth one the regions are the sample, and there are five. B is a reasonable choice, but not a proven one.

</details>

## 7. When the wide buffer is not enough

The range is 450 m, and the predictor copies the nearest sample, with the semivariogram of problem 1. In the test a buffer puts the nearest sample at 500 m. In the neighbor's field it is 1000 m away. Compare the expected RMSE. Now let the mean rise by 0.2 mg/kg per 100 m in the direction of the neighbor, and assume that the nearest sample lies in this direction in both cases.

<details>
<summary>Solution</summary>

Without a trend the RMSE is $\sqrt{2\gamma(5)}=2.41$ at 500 m and $\sqrt{2\gamma(10)}=2.45$ at 1000 m. Beyond the range one far place is like another, and the test is fair.

A trend adds the square of the change of the mean. At 500 m this is $1^2$, at 1000 m $2^2$:

```math
\sqrt{5.80+1}=2.61,\qquad\sqrt{5.99+4}=3.16 .
```

The test now promises too little error. Dependence ends at the range, but a trend goes on. In a real test the gap is even wider, because the nearest sample lies in any direction, often one in which the mean does not change.

No buffer inside the field can repair this. One gets a hint by leaving out strips at the edge and predicting *outwards*, over growing distances. Safer are a few samples in the new field.

</details>
