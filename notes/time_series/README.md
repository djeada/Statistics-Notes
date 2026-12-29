# Time Series

Values that come one after the other, like the flow of a river from year to year or the sales of a shop from quarter to quarter. Neighbouring values resemble each other, and this has two sides. The usual formulas for uncertainty become wrong, because the values are not independent. And the future becomes a little predictable.

Before you start you should know [correlation](../joint_distributions_and_covariance/correlation.md) and [simple regression](../regression/simple_linear_regression.md). If you want to forecast something soon, read [Time Series Analysis](time_series.md), [Seasonality and Trends](seasonality_and_trends.md), [Forecasting](forecasting.md) and [Forecast Evaluation](forecast_evaluation.md) first, and come back for the rest. If you want to understand the models, read in the order of the tables.

## Foundations

| Note | What it is about | To do |
|---|---|---|
| [Time Series Analysis](time_series.md) | A hundred years of the Nile. What changes when neighbouring values resemble each other, and an overview of the unit. | [exercises](../../exercises/time_series/foundations.md), [notebook](../../notebooks/time_series/time_series.ipynb) |
| [Sequences and Series](series.md) | A tablet every morning. Does the amount in the body grow for ever? Sums with infinitely many terms. | [exercises](../../exercises/time_series/foundations.md), [notebook](../../notebooks/time_series/series.ipynb) |
| [Difference Equations](difference_equations.md) | Rules that calculate the next value from the last ones: fading, growing and swinging. | [exercises](../../exercises/time_series/foundations.md), [notebook](../../notebooks/time_series/difference_equations.ipynb) |
| [Stochastic Processes and White Noise](stochastic_processes_and_white_noise.md) | The till of a café. A series as one of many possible histories, and noise without a memory. | [exercises](../../exercises/time_series/foundations.md), [notebook](../../notebooks/time_series/stochastic_processes_and_white_noise.ipynb) |
| [Statistical Moments and Time Series](statistical_moments_and_time_series.md) | Sixty years of sea temperature. How uncertain is a mean if the values depend on each other? | [exercises](../../exercises/time_series/foundations.md), [notebook](../../notebooks/time_series/statistical_moments_and_time_series.ipynb) |
| [Stationarity](stationarity.md) | Which of four series follows the same rules at the beginning and at the end? Unit roots and tests for them. | [exercises](../../exercises/time_series/dependence_and_identification.md), [notebook](../../notebooks/time_series/stationarity.ipynb) |
| [Random Walk](random_walk.md) | One player is ahead for the whole second half. Is the coin loaded? Adding up coin tosses. | [exercises](../../exercises/time_series/foundations.md), [notebook](../../notebooks/time_series/random_walk.ipynb) |
| [Seasonality and Trends](seasonality_and_trends.md) | Is 24 thousand good for a winter quarter? Taking a series apart into trend, season and rest. | [exercises](../../exercises/time_series/arima_and_seasonality.md), [notebook](../../notebooks/time_series/seasonality_and_trends.ipynb) |

## Memory

| Note | What it is about | To do |
|---|---|---|
| [Autocovariance Function](autocovariance_function.md) | Why 30 daily temperatures are worth less than 30 independent ones. | [exercises](../../exercises/time_series/dependence_and_identification.md), [notebook](../../notebooks/time_series/autocovariance_function.ipynb) |
| [Autocorrelation Function](autocorrelation_function.md) | If this year was wet, will the next be wet too? ACF, partial ACF and the band around zero. | [exercises](../../exercises/time_series/dependence_and_identification.md), [notebook](../../notebooks/time_series/autocorrelation_function.ipynb) |
| [Autoregressive Models](autoregressive_models.md) | Today is colder than normal. What about tomorrow? Models that lean on the last values. | [exercises](../../exercises/time_series/dependence_and_identification.md), [notebook](../../notebooks/time_series/autoregressive_models.ipynb) |
| [Moving Average Models](moving_average_models.md) | Rain that still runs in the brook the day after. Models with a memory that ends. | [exercises](../../exercises/time_series/dependence_and_identification.md), [notebook](../../notebooks/time_series/moving_average_models.ipynb) |
| [Backward Shift Operator](backward_shift_operator.md) | One symbol that turns differences, seasons and models into polynomials. | [exercises](../../exercises/time_series/arima_and_seasonality.md), [notebook](../../notebooks/time_series/backward_shift_operator.ipynb) |
| [Invertibility](invertibility.md) | Calculating yesterday's rain from the water level, and why it works in one brook and not in the other. | [exercises](../../exercises/time_series/dependence_and_identification.md), [notebook](../../notebooks/time_series/invertibility.ipynb) |
| [Yule-Walker Equations](yule_walker_equations.md) | From two correlations to a model of the sunspots, without the 309 years of data. | [exercises](../../exercises/time_series/dependence_and_identification.md), [notebook](../../notebooks/time_series/yule_walker_equations.ipynb) |

## Models and forecasts

| Note | What it is about | To do |
|---|---|---|
| [Time Series Modeling](time_series_modeling.md) | It is the end of 1949, and somebody wants the sunspots of 1950. A model from the first look to the last check. | [exercises](../../exercises/time_series/modeling_and_diagnostics.md), [notebook](../../notebooks/time_series/time_series_modeling.ipynb) |
| [ARIMA and Seasonal ARIMA Models](arima_models.md) | Carbon dioxide over Hawaii, ten years ahead. Trend, season and memory in one model. | [exercises](../../exercises/time_series/arima_and_seasonality.md), [notebook](../../notebooks/time_series/arima_models.ipynb) |
| [Randomness and Trend Tests](randomness_tests.md) | Is there anything left in these numbers? Turning points, runs, trends and Ljung-Box. | [exercises](../../exercises/time_series/modeling_and_diagnostics.md), [notebook](../../notebooks/time_series/randomness_tests.ipynb) |
| [Forecasting with Time Series](forecasting.md) | Next year's orders for a bicycle shop. Simple rules, exponential smoothing, and when more effort pays. | [exercises](../../exercises/time_series/forecasting_and_evaluation.md), [notebook](../../notebooks/time_series/forecasting.ipynb) |
| [Forecast Evaluation and Backtesting](forecast_evaluation.md) | Two forecasts of the sea temperature. Which one is better, and is the difference real? | [exercises](../../exercises/time_series/forecasting_and_evaluation.md), [notebook](../../notebooks/time_series/forecast_evaluation.ipynb) |

## Further models

| Note | What it is about | To do |
|---|---|---|
| [Regression with ARMA Errors](regression_with_arma_errors.md) | A falling water table, and errors that remember. Honest standard errors for a trend. | [exercises](../../exercises/time_series/dynamic_regression.md), [notebook](../../notebooks/time_series/regression_with_arma_errors.ipynb) |
| [Dynamic Regression](dynamic_regression.md) | Growth is back, unemployment still rises. Effects that arrive in instalments. | [exercises](../../exercises/time_series/dynamic_regression.md), [notebook](../../notebooks/time_series/dynamic_regression.ipynb) |
| [Multivariate Time Series](multivariate_time_series.md) | Growth and unemployment act on each other. Vector autoregressions, impulse responses and cointegration. | [exercises](../../exercises/time_series/multivariate.md), [notebook](../../notebooks/time_series/multivariate_time_series.ipynb) |
| [State-Space Models and the Kalman Filter](state_space_models.md) | The level of the Nile behind the noise. The Kalman filter step by step, and years without a measurement. | [exercises](../../exercises/time_series/state_space.md), [notebook](../../notebooks/time_series/state_space_models.ipynb) |
| [Frequency-Domain Analysis](frequency_domain_analysis.md) | How long is a cycle of the sun? Periodogram, leakage and aliasing. | [exercises](../../exercises/time_series/frequency_and_volatility.md), [notebook](../../notebooks/time_series/frequency_domain_analysis.ipynb) |
| [Financial Time Series Models](financial_time_series_models.md) | After a wild day comes another. ARCH and GARCH for the size of the movements. | [exercises](../../exercises/time_series/frequency_and_volatility.md), [notebook](../../notebooks/time_series/financial_time_series_models.ipynb) |

## Notation

| Symbol | Meaning |
|---|---|
| $X_t$, $x_t$ | the random variable at time $t$, and the value that was observed |
| $w_t$, $\sigma_w^2$ | white noise, that is what is new at time $t$, and its variance |
| $B$ | the backward shift, $Bx_t=x_{t-1}$; a difference is $(1-B)x_t=x_t-x_{t-1}$ |
| $\gamma(h)$, $\rho(h)$ | autocovariance and autocorrelation at distance $h$ |
| $\phi_1,\dots,\phi_p$ | weights of the last values in an autoregressive model |
| $\theta_1,\dots,\theta_q$ | weights of the last shocks in a moving average model, always with plus signs: $x_t=w_t+\theta_1w_{t-1}+\cdots$ |

Some books and programs write the moving average part with minus signs. Then all $\theta$ change their sign.

The figures and numbers of each note come from the script of the same name in [`scripts/time_series/`](../../scripts/time_series/). The real data sets (the Nile, sunspots, carbon dioxide, sea temperature, the US economy) come with the Python package `statsmodels`, so nothing has to be downloaded.
