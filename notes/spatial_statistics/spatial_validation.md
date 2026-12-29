# Spatial Validation

In the [note on kriging](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/kriging.md) a farmer got a map of the phosphorus in his field, made from 60 soil samples. To test it, we left out one sample at a time and predicted it from the others. The root mean squared error (RMSE) was 1.22 mg/kg.

Now a neighbor turns up. His field begins 500 m further east, he has no samples, and he would like to use the same model. May he expect an error of 1.22 as well?

He may not. His error will be about 1.82, and that is no better than guessing the average. Nothing was wrong with the test. It answered a different question. When one of our samples is left out, there is usually another one within 60 or 70 m. In the neighbor's field the nearest sample is a kilometer away. A validation score tells how well we predict at places that lie relative to the samples *as the left-out ones did*. This holds for every model, kriging or random forest, and it is the reason why shuffling the data and splitting them at random, the usual recipe for [validation](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md), can mislead on a map.

The samples are made up, so the true [semivariogram](https://github.com/djeada/Statistics-Notes/blob/main/notes/spatial_statistics/geostatistics.md) is known: $\gamma(h)=0.2+2.8(1-e^{-h/1.5})$, with $h$ in units of 100 m. The variance of the readings is 3.0, and the practical range, at which 95% of the dependence is gone, is 449 m. This allows us to calculate what each kind of validation claims and what is true.

## What a near sample is worth

Take the simplest predictor there is: copy the value of the nearest sample. If it lies at the distance $d$, the expected squared error is

$$
E\bigl[(Z(s)-Z(s+d))^2\bigr]=2\gamma(d),
$$

twice the semivariogram, by its very definition. At 50 m this is $2\cdot0.994$ and gives an RMSE of 1.41. At 500 m it is $2\cdot2.900$, an RMSE of 2.41. Someone who ignores the samples and always says the mean, if he knows it, has the RMSE $\sqrt{3.0}=1.73$. So copying pays only up to a distance of 94 m, where $2\gamma(d)$ reaches the variance.

A better predictor moves from the mean towards the sample only as far as their correlation $r$ justifies. Its expected squared error is $3(1-r^2)$. At 50 m the correlation is 0.67 and the RMSE 1.29. At 500 m the correlation is 0.03, and the RMSE 1.73 is that of the mean.

![Expected error against the distance of the sample: copying the nearest sample gets worse than the mean beyond 94 m, and the best combination reaches the error of the mean at about the practical range](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_validation_distance.svg)

The range of the dependence thus sets the scale for everything that follows. Well inside it, a sample next door does most of the work. Beyond it, the samples help only through the mean, or through other variables such as height or soil type.

## Three ways to leave out

![One fold of each design: six samples scattered among the others, all samples of one quarter of the field, and a single sample with all others within 450 m removed](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_validation_splits.svg)

*Random folds.* Shuffle the samples, divide them into ten groups, and predict each group from the other nine. Leaving out one sample at a time is the extreme case.

*Blocks.* Divide the area into tiles or strips and leave out all samples of one tile together. Natural units serve as well: a catchment, a farm, a city.

*Buffer.* Leave out one sample or one block, and remove in addition every training sample within a distance $b$ of it.

For our field and ordinary kriging they give:

| Design | Median distance to the nearest training sample | RMSE expected | RMSE, our samples |
|---|---:|---:|---:|
| leave one out | 63 m | 1.22 | 1.22 |
| ten random folds (mean of 50 shuffles) | 65 m | 1.24 | 1.24 |
| blocks of 200 by 200 m | 92 m | 1.41 | 1.44 |
| blocks of 500 by 400 m | 167 m | 1.62 | 1.75 |
| buffer of 200 m | 209 m | 1.65 | 1.69 |
| buffer of 450 m | 460 m | 1.82 | 1.73 |
| *truth, all of this field* | 56 m | 1.22 | |
| *truth, a field 500 m away* | 1051 m | 1.82 | |

The column "expected" is an average over all fields that the model could produce, calculated from the kriging variance. The last column is what 60 actual readings show.

## Which one is right?

The first row agrees with the truth for this field, the row with the wide buffer with the truth for the neighbor. For the neighbor, random folds claim an error that is a third too small. For the farmer, the buffer claims one that is half as large again as it should be. Neither design is honest or dishonest in itself. A harder test is not a better one. It has to resemble the task.

![RMSE against the width of the buffer: it rises from the true error in this field to the true error in the distant field, which it reaches at the practical range of 449 m](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_validation_buffer.svg)

The figure connects the two. As the buffer grows, near samples disappear, and the error climbs most steeply within the first 200 m. Around the practical range it arrives at the level of the distant field. For the task "no samples nearby" the buffer should therefore be about as wide as the range. If the task is a gap of 200 m between stations, take 200 m. The range itself comes from a fitted semivariogram and is only roughly known, so calculate the curve for several widths instead of relying on one.

One condition is easy to overlook. In our model the mean is the same everywhere. Suppose it rose by only 0.2 mg/kg per 100 m towards the east, where the other field lies. Then the wide buffer would promise an RMSE of 1.98, and the neighbor would get 3.64. Dependence ends at the range, a trend does not.

How do we know what the task is like? Compare distances. For every place where a prediction is wanted, find the distance to the nearest sample. Do the same for every left-out sample and the samples it is predicted from. The two distributions should be similar.

![Shares of distances: for spread-out samples the curves of left-out samples and of the field agree; for samples in groups the left-out ones are much closer to each other than the field is to them](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_validation_clusters.svg)

This check also catches a trap inside a single field. On the left are our 60 samples, spread over the whole area. On the right, somebody has taken 60 samples in groups, as it happens when they are collected along paths or around towns. Every left-out sample now has a sibling next to it, and leaving one out promises an RMSE of 0.94. Over the whole field it is 1.46. Random validation is right for filling gaps only if the samples cover the area as evenly as the predictions will.

## How large a block, and what a buffer costs

It is often said that blocks should be as wide as the range. That separates less than one would think. In a square block of side $a$, a random point is farther than $t$ from the border with probability $(1-2t/a)^2$, and the mean distance to the border is

$$
\int_0^{a/2}\Bigl(1-\frac{2t}{a}\Bigr)^2dt=\frac a6 .
$$

For a side of 450 m this is 75 m. Many test samples therefore still have a training sample close by, just across the line. Blocks have to be several times wider than the range, or they need a buffer. Their direction matters as well: if the field changes mainly from west to east, leaving out a strip in the west is a harder task than leaving out one in the south.

A buffer has a price too. With 450 m only 29 of the 59 other samples remain on average. Is the error larger because the samples are far or because they are few? Try the second alone: predict from 29 others chosen at random. The expected RMSE is 1.38. So of the step from 1.22 to 1.82, the smaller part comes from the number and the larger one from the distance. Always report how many samples were left for training, and how far away they were.

## The better model depends on the test

Here are eleven made-up readings along a line, at the positions 0 to 10:

10.0, 11.1, 11.9, 11.9, 11.8, 11.8, 12.2, 13.1, 14.2, 15.2, 15.9

We leave out the positions 4, 5 and 6 and compare two predictors, the nearest reading (the mean of two if they are equally near) and a straight line fitted by least squares. Without a buffer the nearest readings predict 11.9, 12.5 and 13.1 instead of 11.8, 11.8 and 12.2, with the RMSE

$$
\sqrt{\frac{0.1^2+0.7^2+0.9^2}{3}}=0.66 .
$$

A buffer of 2 removes all positions that are at most 2 away from a test position, that is 2, 3, 7 and 8. Now the readings at 1 and 9 have to do.

| Training positions | Nearest reading | Straight line |
|---|---:|---:|
| 0 to 3 and 7 to 10 | 0.66 | 1.02 |
| 0, 1, 9, 10 | 1.94 | 1.16 |

```python
import numpy as np

y = np.array([10.0, 11.1, 11.9, 11.9, 11.8, 11.8, 12.2, 13.1, 14.2, 15.2, 15.9])
test = np.array([4, 5, 6])
for train in ([0, 1, 2, 3, 7, 8, 9, 10], [0, 1, 9, 10]):
    line = np.polyfit(train, y[train], 1)
    print(np.sqrt(np.mean((y[test] - np.polyval(line, test)) ** 2)).round(2))   # 1.02, then 1.16
```

Copying wins when there is something nearby to copy, and the trend wins when there is not. So the design has to be fixed *before* the models are compared, from the task and not from the scores. Otherwise one can always find a design in which the favorite wins.

## Models that recognize the place

For a model with many predictors a random split does something worse than being a little too kind. We drew six smooth random maps of the field, which have nothing to do with phosphorus. Then we predicted each sample by the mean of the five others with the most similar values on these maps, and repeated this for 1000 sets of maps.

![Distribution of R squared for 1000 sets of six random maps: around 0.26 when one sample is left out, mostly negative with a buffer of 450 m](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/spatial_statistics/spatial_validation_useless.svg)

With one sample left out, the maps "explain" on average 26% of the variation, and 97% of the sets do better than the plain mean. How can noise predict phosphorus? Two samples with similar values on six smooth maps are probably neighbors. The model has found a complicated way of copying from next door. As long as next door has samples this works, but it is no sign that the maps matter for phosphorus. With the buffer, $R^2$ is $-0.37$ on average, worse than the mean of the training samples.

Temperature, height, rainfall and distance to the sea are smooth maps too. A flexible model that is given a dozen of them will score well in random folds whether they matter or not. If you want to know which of them carry information to new regions, leave out regions.

## Leaks

A split by distance is of no use if the answer comes in through a back door. Suppose we add a helpful predictor to the table: the mean of the three nearest readings. We calculate it for all samples, then split into the four large blocks and fit a line. The RMSE is 1.2, excellent for blocks of this size. But samples near the border of a block have their neighbor means from the other side, and those inside it have them from other test samples, whose readings we claim not to know. Calculated within each split, from training samples only, the same predictor gives 1.9.

Everything that is learned from the readings belongs inside the split: neighbor means, interpolated maps, scaling, the choice of variables, the semivariogram. The damage differs. Fitting the semivariogram again without each left-out sample changes the RMSE of our kriging from 1.23 to 1.25. A map of the height, made by others and available for every future place, may be used everywhere. The question is always whether the information will be there when the prediction is made.

The same goes for settings such as the number of neighbors. If they are chosen by the validation score, that score is no longer an honest estimate. Choose them by an inner validation of the same spatial kind, and use the outer one, or a region kept aside until the end, only for the final figure.

## What the number hides

With the four large blocks our samples give 1.75. The single blocks have 1.80, 0.90, 2.20 and 1.83. A model that is fine in one quarter and poor in another may be useless to the owner of the second, so show the errors on a map. Note also that the mean of the four values, 1.68, is not 1.75. The latter comes from pooling the squared errors of all 60 samples. A mean over regions gives each region the same weight, pooling gives it to each sample. Neither weighs by area or by people. Decide which average the task needs.

And the number is uncertain. The errors of neighboring samples are alike, so 60 of them count for fewer. In 2000 simulated fields sampled at the same places, the RMSE from leaving one out varied with a standard deviation of 0.13, and that with the wide buffer with 0.31. Four blocks are not four independent experiments. Shifting the borders and repeating shows how much depends on the borders. It does not add a new landscape.

Finally, no way of splitting can test what the data do not contain. If all samples are from sandy soil, no fold will show how the model does on clay. Distance on the map and distance in the predictors are two things: a far region with familiar soil can be easy, and a clay lens in the middle of the field hard. Look at both.

## Questions

**1.** Region A has 100 test samples with an RMSE of 1, region B has 10 with an RMSE of 3. Calculate a pooled RMSE and one in which both regions count the same. When would you use which?

<details>
<summary>Answer</summary>

Pooled: $\sqrt{(100\cdot1+10\cdot9)/110}=1.31$. With equal weights for the mean squared errors: $\sqrt{(1+9)/2}=2.24$. (The mean of the two RMSEs is 2, a third number.) Pooling fits if future predictions are distributed like the samples. Equal weights fit if the next user comes from either region with the same probability.

</details>

**2.** Stations for air pollution stand along main roads. A model for the whole city is tested by leaving out one station at a time. In which direction will the result be wrong?

<details>
<summary>Answer</summary>

It will be too optimistic. A left-out station has others on the same road close by, but most people live away from the main roads and from the stations. In addition the air there differs from everything the model has seen, and no design can test this with roadside stations alone. A few measurements in side streets would be worth more than any clever split.

</details>

**3.** Twenty test errors come from one small area, and their squares have pairwise correlations of 0.2. How many independent ones are they worth when we estimate the mean squared error?

<details>
<summary>Answer</summary>

The variance of a mean of $m$ values with common correlation $\rho$ is $1+(m-1)\rho$ times that of independent ones, here $1+19\cdot0.2=4.8$. So they are worth $20/4.8=4.2$ independent errors, and the standard error is more than twice as large as the naive one.

</details>

**4.** Forest samples come from 100 to 900 m above sea level. The model has been validated with blocks and a wide buffer. May it be used at 1800 m?

<details>
<summary>Answer</summary>

The validation says nothing about it. Leaving out blocks tests new places under known conditions, and 1800 m is a new condition. One can get a hint by leaving out the highest samples, say all above 700 m, and looking at how fast the error grows. Trust comes only from samples up there.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/spatial_statistics/spatial_validation.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/spatial_statistics/spatial_validation.ipynb).
