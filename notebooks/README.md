# Notebooks

Every note has one notebook with the same name. The note explains, the notebook lets you try: change the sample size, break an assumption, and see what happens. Most experiments ask you for a guess before you run the cell. At the end there are tasks with hidden solutions.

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

Install the packages and start Jupyter in the main folder of the repository:

```bash
pip install -r requirements.txt
jupyter notebook
```

The notebooks are stored with their results, so you can also read them on GitHub. `python tools/run_notebooks.py --check` runs them all again and reports every result that has changed.
