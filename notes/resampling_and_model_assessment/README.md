# Resampling and Model Assessment

What to do when there is no formula for the uncertainty, and how to find out whether a model is good or only looks good on its own data.

| Note | What it is about | To do |
|---|---|---|
| [Resampling](resampling.md) | Twelve repair times and a median. Bootstrap, permutation tests and jackknife, and where the bootstrap fails. | [exercises](../../exercises/resampling_and_model_assessment/resampling.md), [notebook](../../notebooks/resampling_and_model_assessment/resampling.ipynb) |
| [Evaluation Metrics](metrics.md) | Two pizza apps: one is usually right and once very wrong, the other always a little wrong. Which is better? Errors, ROC curves, calibration. | [exercises](../../exercises/resampling_and_model_assessment/metrics.md), [notebook](../../notebooks/resampling_and_model_assessment/metrics.ipynb) |
| [Validation and Model Selection](validation_and_model_selection.md) | A line, a parabola or a polynomial of degree 9? Cross-validation, AIC and BIC, and the leaks that make a bad model look good. | [exercises](../../exercises/resampling_and_model_assessment/validation_and_model_selection.md), [notebook](../../notebooks/resampling_and_model_assessment/validation_and_model_selection.ipynb) |

For data that are ordered in time or lie close to each other on a map, random splits give answers that are too good: see [Forecast Evaluation](../time_series/forecast_evaluation.md) and [Spatial Validation](../spatial_statistics/spatial_validation.md).

The figures and numbers of each note come from the script of the same name in [`scripts/resampling_and_model_assessment/`](../../scripts/resampling_and_model_assessment/).
