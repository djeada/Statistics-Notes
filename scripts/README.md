# Scripts

Every note has one script with the same name. It holds the data, prints the numbers that the note quotes, and draws the figures into `assets/`. Run it from anywhere:

```bash
python scripts/spatial_statistics/kriging.py
```

The random seeds are fixed, so you get the same numbers and figures as in the note. The formulas are written out, so that you can read them next to the text.

| | Unit | |
|--:|---|---|
| 1 | [Foundations](foundations/) | [notes](../notes/foundations/README.md) |
| 2 | [Probability](probability/) | [notes](../notes/probability/README.md) |
| 3 | [Random Variables and Distributions](random_variables_and_distributions/) | [notes](../notes/random_variables_and_distributions/README.md) |
| 4 | [Joint Distributions and Covariance](joint_distributions_and_covariance/) | [notes](../notes/joint_distributions_and_covariance/README.md) |
| 5 | [Sampling and Sampling Distributions](sampling_and_sampling_distributions/) | [notes](../notes/sampling_and_sampling_distributions/README.md) |
| 6 | [Estimation](estimation/) | [notes](../notes/estimation/README.md) |
| 7 | [Hypothesis Testing and Confidence Intervals](hypothesis_testing_and_confidence_intervals/) | [notes](../notes/hypothesis_testing_and_confidence_intervals/README.md) |
| 8 | [Regression](regression/) | [notes](../notes/regression/README.md) |
| 9 | [Resampling and Model Assessment](resampling_and_model_assessment/) | [notes](../notes/resampling_and_model_assessment/README.md) |
| 10 | [Time Series](time_series/) | [notes](../notes/time_series/README.md) |
| 11 | [Spatial Statistics](spatial_statistics/) | [notes](../notes/spatial_statistics/README.md) |
| 12 | [Extensions](extensions/) | [notes](../notes/extensions/README.md) |

The tests in `tests/` calculate the same numbers in a second way, for example with SciPy or by counting all cases.
