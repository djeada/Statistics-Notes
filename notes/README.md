# The Notes

80 notes in twelve units. The page of each unit says what its notes are about and leads to the exercises and notebooks.

| | Unit | Notes | Needs unit |
|--:|---|--:|---|
| 1 | [Foundations](foundations/README.md) | 2 | nothing |
| 2 | [Probability](probability/README.md) | 7 | nothing |
| 3 | [Random Variables and Distributions](random_variables_and_distributions/README.md) | 13 | 2 |
| 4 | [Joint Distributions and Covariance](joint_distributions_and_covariance/README.md) | 3 | 3 |
| 5 | [Sampling and Sampling Distributions](sampling_and_sampling_distributions/README.md) | 6 | 3, 4 |
| 6 | [Estimation](estimation/README.md) | 1 | 5 |
| 7 | [Hypothesis Testing and Confidence Intervals](hypothesis_testing_and_confidence_intervals/README.md) | 6 | 5, 6 |
| 8 | [Regression](regression/README.md) | 4 | 4, 7 |
| 9 | [Resampling and Model Assessment](resampling_and_model_assessment/README.md) | 3 | 5, 8 |
| 10 | [Time Series](time_series/README.md) | 26 | 4, 8 |
| 11 | [Spatial Statistics](spatial_statistics/README.md) | 8 | 4, 8 |
| 12 | [Extensions](extensions/README.md) | 1 | 3, 7 |

## How a note is built

A note starts with a question that somebody could really have, and with a few numbers. The answer is calculated by hand first, and the formula is derived on the way. Then Python confirms it. The last sections show where the method fails, and a few questions with answers let you check yourself.

The data are small on purpose. If they are made up, the note says so. Most of the real data come with the package `statsmodels`, and every note names its source.

## Symbols

Books differ in these points. Here they are the same in all notes.

| Symbol | Meaning |
|---|---|
| $X$ and $x$ | a random variable, and a value that was observed |
| $\mu$, $\sigma$, $p$, $\rho$ | mean, standard deviation, proportion and correlation of the population |
| $\bar x$, $s$, $\hat p$, $r$ | the same calculated from a sample; $s$ is always divided by $n-1$ |
| $N(\mu,\sigma^2)$ | the normal distribution; the second number is the *variance* |
| $z_{0.975}$, $t_{0.975,9}$ | quantiles; the first index is the probability to the *left*, the second the degrees of freedom |
| SST, SSR, SSE | sums of squares in regression: total, explained by the line, left over |
| SSB, SSW | sums of squares in the analysis of variance: between the groups, within the groups |
