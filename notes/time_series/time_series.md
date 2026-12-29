# Time Series Analysis

From 1871 to 1970 the flow of the Nile at Aswan was measured every year. These are the years 1896 to 1901, in units of 100 million cubic metres:

```text
1896  1897  1898  1899  1900  1901
1220  1030  1100   774   840   874
```

Imagine that someone hands you all 100 numbers, but shuffled like a deck of cards. What have you lost? Not the mean, which is still 919. Not the standard deviation of 169, and not the histogram. Everything that is usually calculated from a sample survives. What is gone is the story.

![Two charts of the same 100 values. In the order of the years the flow drops from a mean of 1098 to a mean of 850 in 1899. In random order no change can be seen](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/time_series_shuffle.svg)

In the right order one sees at once that the river carried less water from 1899 on. No table of means and percentiles would have revealed that. A *time series* is a list of observations whose order carries information, and its analysis consists of methods that use the order instead of throwing it away.

This note shows with a few real series what is special about such data. The methods themselves are explained in the notes to which it leads. All data come with the Python package `statsmodels`.

## Neighbours resemble each other

Look at the six years above. From one year to the next the flow changed by 190, 70, 326, 66 and 34, which is 137 on average. If the order meant nothing, two neighbouring years would be as different as any two years. Six years form 15 pairs, and their average difference is 211.

For all 100 years the result is similar: neighbours differ by 133 on average, and two arbitrary years by 192. Last year's flow therefore tells us something about this year's flow.

The usual way to express this is the *autocorrelation*, the correlation of each value with the one before it. For the Nile it is 0.50. Could it be an accident? We can ask the shuffled deck. In 9,999 random orders of the same numbers, 95% of the autocorrelations were between −0.20 and 0.18, and the largest was 0.40. So the 0.50 is not an accident. (This is a [permutation test](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/resampling.md).) How autocorrelation is calculated for all distances in time, and how one reads the result, is the subject of the note on the [autocorrelation function](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md).

It would be tempting to conclude that the river has a memory. Calculate the same number separately for the years until 1898 and the years from 1899, and it falls to 0.12 and 0.18, hardly more than chance. Nearly all of the resemblance comes from the change of level: two neighbouring years are almost always on the same side of 1899.

One number, two explanations. Either each year influences the next, or the years are independent and the mean has moved. The two lead to different forecasts. To tell them apart is a large part of the work with time series, and it starts with the idea of [stationarity](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md).

## Four portraits

The first step is always to plot the series. Here are four, and each shows something else.

![Four series. Carbon dioxide rises with a yearly wave. The Nile drops around 1899. Sunspots go up and down about every eleven years with unequal heights. US unemployment wanders slowly between 3.4 and 10.7 percent](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/time_series_portraits.svg)

The carbon dioxide in the air over Hawaii has a *trend*, a slow and lasting movement of the level. On top of it lies a *season*, a pattern with a fixed and known period, here one year. The Nile has a *structural break*: around 1899 something about the process itself changed. The numbers alone do not tell us what it was.

Sunspots have a *cycle*. They come and go, but not by the calendar. In this record the maxima are between 7 and 17 years apart, 11 on average. For a season one knows the date of the next peak, for a cycle one does not.

Unemployment in the United States has no obvious pattern at all, and yet it is far from random. High values are followed by high values, and it takes years to come down again. Slow wandering of this kind is typical of a series that adds up many small shocks, as a [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md) does.

Whatever is left when these patterns have been taken out is called the *remainder*, or the irregular part. How a series is split into trend, season and remainder is shown in the note on [seasonality and trends](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/seasonality_and_trends.md).

These words describe what we see, not what causes it. A rising curve may have a reason to go on rising, or it may be the momentary direction of a series that wanders. One plot cannot always decide between them.

## What does one number stand for?

Before any calculation, find out what a single point of the plot means. The carbon dioxide values are averages of about four weekly air samples each. Some weeks are missing, and five months have no sample at all. The unemployment rate describes a state, like the balance of an account. The flow of the Nile is a total over a whole year, and one could not say what it was "on 1 July".

These differences decide what one may do with the numbers. Totals can be added to longer totals, states cannot. An empty cell can mean "not measured", "shop closed" or "nothing sold", and only the last of these is a zero.

A date can also have two meanings: the quarter that a number describes, and the day on which it was published. Economic figures appear weeks after the end of the quarter and are often revised later. Someone who tests a forecast on old data has to use the numbers that were known on the day of the forecast.

The distance between observations determines which patterns can be seen. Yearly means of the carbon dioxide show the trend and nothing of the season. If the measurements are too far apart, they can even show a cycle that does not exist (question 3). The note on [frequency domain analysis](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/frequency_domain_analysis.md) explains this effect, which is called aliasing, and a course lesson treats [time aggregation](https://github.com/djeada/Statistics-Notes/blob/main/course/06-time-aggregation-and-sampling-frequency/theory.md).

Most methods assume equal distances. Gaps can be filled by drawing a line between the neighbours, but such invented values are smoother than real ones and make the series look more regular than it is. By the way, the order need not be time. Metres along a drill core or positions on a production line work just as well, as long as "before" and "after" have a meaning.

## The future has neighbours on one side only

Suppose we want to test a method that predicts missing carbon dioxide values. The method is simple: take the mean of the two known months that are closest in time.

The record has 521 months with data. For an ordinary data set one would hide some of them at random and compare the predictions with the truth. With 60 hidden months the typical error (the root of the mean squared error, averaged over 200 random choices) is 0.77 ppm. For a series that runs from 313 to 374 ppm this is excellent.

Now hide the *last* 60 months, from January 1997 on, and use the same method.

![Left: hidden months between known ones are guessed almost perfectly. Right: when the last five years are hidden, the same method gives a flat line, while the true values rise far above it](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/time_series/time_series_split.svg)

The error is 6.91 ppm, nine times as large. The calculation is the same, but the question has changed. A random hidden month has a known month on each side, and nearly the same value can be read off there. The future has known months on one side only. The random split measures how well the method fills gaps, and nobody had asked for that.

So a forecast must be tested as it will be used: on data that come after everything the method has seen. For our series a better method is easily found. Take the same month of the last known year and add the average rise of the last ten years, 1.55 ppm per year. The error for the same five years falls to 0.82 ppm. How such tests are organised is described in [forecast evaluation](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecast_evaluation.md), and the general danger, *leakage*, in [validation and model selection](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md).

The rule concerns forecasts only. If the task is to describe what happened, one may and should use the values on both sides. A curve that is smoothed with later values is a good picture of the past and a dishonest forecast. And neither a description nor a good forecast shows what would have happened after an intervention, for example without the dam at Aswan. That requires assumptions about causes, which no property of the series can replace.

## What happens to ordinary statistics

Most formulas for a sample assume independent observations from one distribution. In a time series either half of this assumption may fail.

Take the mean flow of the Nile with its estimated standard error, $s/\sqrt n=169/\sqrt{100}=16.9$. The formula suggests that the mean of 919 is known to about 17 units. But the mean of what? Until 1898 the river carried 1098 on average, and from 1899 on 850. The value 919 describes neither period.

Even if the level is stable, neighbours that resemble each other bring less new information than independent observations, so the standard error is too small. By how much is worked out in [moments and time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/statistical_moments_and_time_series.md). And two series that have nothing to do with each other can have a correlation of 0.8, merely because both of them wander. The note on the [random walk](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/random_walk.md) counts how often this happens.

There is a deeper difficulty. History has happened only once. There is one Nile and one twentieth century, and no second sample can be drawn. To speak about probability at all we have to imagine that the series could have turned out differently. That is the idea of a [stochastic process](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stochastic_processes_and_white_noise.md).

## Where to go from here

| Question | Note |
|---|---|
| What is chance in a series, and what is noise? | [Stochastic processes and white noise](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stochastic_processes_and_white_noise.md) |
| How do I separate trend, season and remainder? | [Seasonality and trends](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/seasonality_and_trends.md) |
| Does the past still say something about the future? | [Stationarity](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/stationarity.md) |
| How strongly do values depend on earlier ones? | [Autocorrelation function](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autocorrelation_function.md) |
| How is such a dependence written as an equation? | [Autoregressive](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/autoregressive_models.md) and [moving average models](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/moving_average_models.md), joined in [ARIMA](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/arima_models.md) |
| What comes next, and how sure is it? | [Forecasting](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/forecasting.md) |
| Which cycles are hidden in the series? | [Frequency domain analysis](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/frequency_domain_analysis.md) |
| How do several series act on each other? | [Multivariate time series](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/multivariate_time_series.md) |

The order of the work is much the same for every series. Find out what a value means and when it was known. Plot the series. Describe trend, season and breaks before modelling the dependence that remains. Choose the simplest model that fits what is left, and compare its forecasts on later data with something even simpler, such as "the same as last year". The note on [time series modeling](https://github.com/djeada/Statistics-Notes/blob/main/notes/time_series/time_series_modeling.md) goes through these steps.

## Questions

**1.** Which of these lists are time series, in the sense that their order may carry information: the heights of 30 pupils in alphabetical order, the temperature at every metre of a borehole, the winning numbers of a lottery by date?

<details>
<summary>Answer</summary>

The heights are not. The alphabet has nothing to do with height, and another order would be just as good. The borehole is one, although its index is depth and not time. The lottery numbers are recorded in time and may be treated as a series, but if the machine is fair, their order is worthless. That is a claim one can test, by looking for exactly the kind of resemblance between neighbours that we found for the Nile.

</details>

**2.** None of the 9,999 shuffled orders of the Nile reached the autocorrelation of 0.50. What is the p-value? And does the test say that the flow of one year influences the flow of the next?

<details>
<summary>Answer</summary>

The observed order counts as one of the possible orders, so the p-value is $1/10{,}000$. It could not have been smaller with this number of shuffles. The null hypothesis was that all orders are equally likely, and that is rejected. The test does not say why. A change of the mean in 1899 is enough to explain the result, without any influence of one year on the next.

</details>

**3.** Somebody measures the carbon dioxide only every 12 months. What happens to the season? Somebody else measures it every 13 months. What does he see?

<details>
<summary>Answer</summary>

With 12 months between the samples every measurement falls in the same month. The season disappears completely, and nothing in the data hints at it.

With 13 months each sample moves one month ahead in the calendar: January, February of the next year, March of the year after. After 12 steps, which take $12\cdot13=156$ months or 13 years, the samples have passed through all months once. The plot shows a slow wave with a period of 13 years which does not exist.

</details>

**4.** To predict the flow of the Nile one year ahead, compare two rules on the years from 1881: "the same as last year" and "the mean of all years so far". The typical errors are 160 and 173. Since the yearly values jump around so much, why does the mean not win?

<details>
<summary>Answer</summary>

The mean of all years so far is an excellent forecast as long as the level stays where it is. After 1899 it was too high for decades, because it still contained the wet years. The value of last year is noisy, but it forgets the old level after one step. A compromise is better than both: the mean of the last ten years only has a typical error of 150.

</details>

**5.** A model predicts the unemployment of a quarter from the national product of the same quarter. On past data it is excellent. Why might it be useless as a forecast?

<details>
<summary>Answer</summary>

At the time when the forecast is needed, the national product of that quarter has not been published and must itself be predicted. The test on past data used information that nobody would have had. For an honest test, every input has to be replaced by the value that was known on the day of the forecast.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/time_series/foundations.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/time_series/time_series.ipynb).
