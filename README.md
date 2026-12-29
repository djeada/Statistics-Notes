# Statistics Notes

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

Eighty notes on statistics, from the first average to forecasts and maps. Each one starts with a question that somebody could really have. Is the next customer due? Is 24 thousand good for a winter quarter? Then it works out the answer with a few numbers that you can check by hand, and derives the formula on the way.

![A thousand people as dots. 19 of the 20 sick ones and 49 of the 980 healthy ones have a positive test, so 19 of the 68 positive ones are sick, 28 percent](assets/probability/bayes_theorem_people.svg)

*A test finds 95% of the sick and wrongly reports 5% of the healthy. Yours is positive. If two in a hundred people have the disease, you are ill with a probability of 28%, not 95%. From [Bayes' Theorem](notes/probability/bayes_theorem.md).*

## What Do You Want to Know?

| Question | Where to look |
| --- | --- |
| What does $p=0.04$ mean, and what does it not mean? | [Null Hypothesis and P-value](notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md) |
| Is the difference between two groups real? Which test do I take? | [Hypothesis Testing](notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md#choosing-a-test) |
| How many people do I have to ask? | [Confidence Intervals](notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md#how-long-and-how-many-bags), [Type I and Type II Errors](notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md#how-many-patients-are-needed) |
| May I stop the test as soon as it is significant? | [Type I and Type II Errors](notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md#looking-before-the-end) |
| I measured twenty things, and one is significant | [Multiple Comparisons](notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md) |
| My data are counts in a table | [Analysis of Categorical Data](notes/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md) |
| Two things rise together. Are they related? | [Correlation](notes/joint_distributions_and_covariance/correlation.md#correlation-is-not-causation), [Random Walk](notes/time_series/random_walk.md#two-walks-that-seem-to-belong-together) |
| There is no formula for the uncertainty of my result | [Resampling](notes/resampling_and_model_assessment/resampling.md) |
| Is my model good, or does it only know its own data? | [Validation and Model Selection](notes/resampling_and_model_assessment/validation_and_model_selection.md) |
| What will the next twelve months bring? | [Forecasting](notes/time_series/forecasting.md) |
| I measured at sixty places and need a map | [Kriging](notes/spatial_statistics/kriging.md) |

## Four Surprises

| | |
| --- | --- |
| ![Two independent random walks drift down together with a correlation of 0.91, while their steps have the correlation 0.01](assets/time_series/random_walk_pair.svg) | ![Twelve investments on two scales. The mean of all possible paths rises, the median falls](assets/random_variables_and_distributions/log_normal_distribution_paths.svg) |
| Two series that have nothing to do with each other, and a correlation of 0.91. [Random Walk](notes/time_series/random_walk.md#two-walks-that-seem-to-belong-together) | This investment gains 5% a year on average. After 20 years more than half of the people have less than 35 cents of each euro left. [Log-Normal Distribution](notes/random_variables_and_distributions/continuous/log_normal_distribution.md) |
| ![Histograms of simulated studies. With 20 patients per group the significant ones report 8.3 on average, with 63 patients 5.6, and the truth is 5](assets/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors_exaggeration.svg) | ![Left a map of the predicted phosphorus in a field, right a map of its uncertainty, which is small around each of the 60 samples](assets/spatial_statistics/kriging_maps.svg) |
| The drug lowers blood pressure by 5. Small studies that find a significant effect report 8.3 on average. [Type I and Type II Errors](notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md#small-studies-exaggerate) | Sixty soil samples become a map, and a second map says how far the first one can be trusted. [Kriging](notes/spatial_statistics/kriging.md#the-map) |

## The Notes

1. **[Foundations](notes/foundations/README.md)**: [Introduction to Statistics](notes/foundations/introduction_to_statistics.md), [Descriptive Statistics](notes/foundations/descriptive_statistics.md)
2. **[Probability](notes/probability/README.md)**: [Introduction to Probability](notes/probability/introduction_to_probability.md), [Axioms of Probability](notes/probability/axioms_of_probability.md), [Conditional Probability](notes/probability/conditional_probability.md), [The Law of Total Probability](notes/probability/total_probability.md), [Bayes' Theorem](notes/probability/bayes_theorem.md), [Probability Trees](notes/probability/probability_tree.md), [Geometric Probability](notes/probability/geometric_probability.md)
3. **[Random Variables and Distributions](notes/random_variables_and_distributions/README.md)**: [Introduction to Distributions](notes/random_variables_and_distributions/introduction_to_distributions.md), [Statistical Moments](notes/random_variables_and_distributions/statistical_moments.md), [The Normal Curve and Z-Scores](notes/random_variables_and_distributions/normal_curve_and_z_score.md), [Binomial Distribution](notes/random_variables_and_distributions/discrete/binomial_distribution.md), [Geometric Distribution](notes/random_variables_and_distributions/discrete/geometric_distribution.md), [Negative Binomial Distribution](notes/random_variables_and_distributions/discrete/negative_binomial_distribution.md), [Poisson Distribution](notes/random_variables_and_distributions/discrete/poisson_distribution.md), [Uniform Distribution](notes/random_variables_and_distributions/continuous/uniform_distribution.md), [Exponential Distribution](notes/random_variables_and_distributions/continuous/exponential_distribution.md), [Gamma Distribution](notes/random_variables_and_distributions/continuous/gamma_distribution.md), [Normal Distribution](notes/random_variables_and_distributions/continuous/normal_distribution.md), [Log-Normal Distribution](notes/random_variables_and_distributions/continuous/log_normal_distribution.md), [Beta Distribution](notes/random_variables_and_distributions/continuous/beta_distribution.md)
4. **[Joint Distributions and Covariance](notes/joint_distributions_and_covariance/README.md)**: [Joint Distributions](notes/joint_distributions_and_covariance/joint_distributions.md), [Covariance](notes/joint_distributions_and_covariance/covariance.md), [Correlation](notes/joint_distributions_and_covariance/correlation.md)
5. **[Sampling and Sampling Distributions](notes/sampling_and_sampling_distributions/README.md)**: [Sampling Distributions](notes/sampling_and_sampling_distributions/sampling_distributions.md), [Standard Error and the Law of Large Numbers](notes/sampling_and_sampling_distributions/standard_error_and_lln.md), [Central Limit Theorem](notes/sampling_and_sampling_distributions/central_limit_theorem.md), [Chi-Square Distribution](notes/sampling_and_sampling_distributions/chi_square_distribution.md), [Student's t Distribution](notes/sampling_and_sampling_distributions/student_t_distribution.md), [F Distribution](notes/sampling_and_sampling_distributions/f_distribution.md)
6. **[Estimation](notes/estimation/README.md)**: [Point Estimation](notes/estimation/point_estimation.md)
7. **[Hypothesis Testing and Confidence Intervals](notes/hypothesis_testing_and_confidence_intervals/README.md)**: [Null Hypothesis and P-value](notes/hypothesis_testing_and_confidence_intervals/null_hypothesis.md), [Hypothesis Testing](notes/hypothesis_testing_and_confidence_intervals/hypothesis_testing.md), [Confidence Intervals](notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md), [Type I and Type II Errors](notes/hypothesis_testing_and_confidence_intervals/type_i_and_type_ii_errors.md), [Multiple Comparisons](notes/hypothesis_testing_and_confidence_intervals/multiple_comparisons.md), [Analysis of Categorical Data](notes/hypothesis_testing_and_confidence_intervals/analysis_of_categorical_data.md)
8. **[Regression](notes/regression/README.md)**: [Simple Linear Regression](notes/regression/simple_linear_regression.md), [Multiple Linear Regression](notes/regression/multiple_regression.md), [Analysis of Variance](notes/regression/analysis_of_variance.md), [Logistic Regression](notes/regression/logistic_regression.md)
9. **[Resampling and Model Assessment](notes/resampling_and_model_assessment/README.md)**: [Resampling](notes/resampling_and_model_assessment/resampling.md), [Evaluation Metrics](notes/resampling_and_model_assessment/metrics.md), [Validation and Model Selection](notes/resampling_and_model_assessment/validation_and_model_selection.md)
10. **[Time Series](notes/time_series/README.md)**: [Time Series Analysis](notes/time_series/time_series.md), [Sequences and Series](notes/time_series/series.md), [Difference Equations](notes/time_series/difference_equations.md), [Stochastic Processes and White Noise](notes/time_series/stochastic_processes_and_white_noise.md), [Statistical Moments and Time Series](notes/time_series/statistical_moments_and_time_series.md), [Stationarity](notes/time_series/stationarity.md), [Random Walk](notes/time_series/random_walk.md), [Seasonality and Trends](notes/time_series/seasonality_and_trends.md), [Autocovariance Function](notes/time_series/autocovariance_function.md), [Autocorrelation Function](notes/time_series/autocorrelation_function.md), [Autoregressive Models](notes/time_series/autoregressive_models.md), [Moving Average Models](notes/time_series/moving_average_models.md), [Backward Shift Operator](notes/time_series/backward_shift_operator.md), [Invertibility](notes/time_series/invertibility.md), [Yule-Walker Equations](notes/time_series/yule_walker_equations.md), [Time Series Modeling](notes/time_series/time_series_modeling.md), [ARIMA and Seasonal ARIMA Models](notes/time_series/arima_models.md), [Randomness and Trend Tests](notes/time_series/randomness_tests.md), [Forecasting with Time Series](notes/time_series/forecasting.md), [Forecast Evaluation and Backtesting](notes/time_series/forecast_evaluation.md), [Regression with ARMA Errors](notes/time_series/regression_with_arma_errors.md), [Dynamic Regression](notes/time_series/dynamic_regression.md), [Multivariate Time Series](notes/time_series/multivariate_time_series.md), [State-Space Models and the Kalman Filter](notes/time_series/state_space_models.md), [Frequency-Domain Analysis](notes/time_series/frequency_domain_analysis.md), [Financial Time Series Models](notes/time_series/financial_time_series_models.md)
11. **[Spatial Statistics](notes/spatial_statistics/README.md)**: [Spatial Data and Distance](notes/spatial_statistics/spatial_data_and_distance.md), [Spatial Weights](notes/spatial_statistics/spatial_weights.md), [Spatial Autocorrelation](notes/spatial_statistics/spatial_autocorrelation.md), [Spatial Regression](notes/spatial_statistics/spatial_regression.md), [Geostatistics](notes/spatial_statistics/geostatistics.md), [Kriging](notes/spatial_statistics/kriging.md), [Point Processes](notes/spatial_statistics/point_processes.md), [Spatial Validation](notes/spatial_statistics/spatial_validation.md)
12. **[Extensions](notes/extensions/README.md)**: [Bayesian vs Frequentist Statistics](notes/extensions/bayesian_vs_frequentist.md)

If statistics is new to you, read the first seven units in order. Regression and everything after it can then be read as you need it. [The page about the notes](notes/README.md) shows which unit needs which, and explains the symbols.

## Try It Yourself

- **[Notebooks](notebooks/README.md)**, one for each note. You guess first, run the experiment, and compare.
- **[Exercises](exercises/README.md)** for paper and pencil, with solutions.
- **[Quizzes](quizzes/)** and **[flashcards](flashcards/)**, also as an [app for the quizzes](https://adamdjellouli.com/tools/quiz_app/?category=statistics) and [one for the cards](https://adamdjellouli.com/tools/flash_cards/?category=statistics).
- **[A course in thirty lessons](course/README.md)** with data from a shop, a cold room or a web service. Each lesson has a task, a solved spreadsheet and a Grafana dashboard.

## Run the Code

You need Python 3.10 or newer.

```bash
git clone https://github.com/djeada/Statistics-Notes.git
cd Statistics-Notes
python3 -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scripts/spatial_statistics/kriging.py     # prints the numbers of a note and draws its figures
jupyter notebook                                 # opens the notebooks
```

Every number in the notes is calculated twice, by the script of the note and by a test, which takes another way where there is one:

```bash
python -m unittest discover -s tests             # numbers in notes, exercises and quizzes
python tools/run_notebooks.py --check            # do the notebooks still give the same results?
python tools/check_docs.py                       # links, formulas and figures
```

Did you find a mistake, or a sentence that you had to read three times? Please [open an issue](https://github.com/djeada/Statistics-Notes/issues).
