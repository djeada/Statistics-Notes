# Descriptive Statistics Quiz

Notes: [Introduction to Statistics](../notes/foundations/introduction_to_statistics.md), [Descriptive Statistics](../notes/foundations/descriptive_statistics.md), [Statistical Moments](../notes/random_variables_and_distributions/statistical_moments.md), [Standard Error and the LLN](../notes/sampling_and_sampling_distributions/standard_error_and_lln.md)

Questions about how data come about, about centre, spread, position and shape, and about the precision of a mean. All data are made up.

#### Q. A hospital table has four columns. For which of them does a **mean** make sense without further assumptions?

* [ ] Ward number
* [ ] Blood group, coded 1 to 4
* [ ] Pain, coded 1 (none) to 3 (severe)
* [x] Days in hospital

> **Explanation:** Days can be added and shared out. Ward numbers and codes for blood groups are names made of digits. Pain is ordinal: the order means something, but the step from 1 to 2 need not be as large as the step from 2 to 3, and a mean takes for granted that it is.

#### Q. Which variable is **ordinal**?

* [ ] Brand of the phone somebody owns
* [ ] Exact body weight in kilograms
* [ ] Country of birth
* [x] Satisfaction (low, medium, high)

> **Explanation:** Ordinal categories have a natural order but no fixed distance between levels. Brand and country are nominal (no order), and weight is a continuous numerical variable.

#### Q. To learn how often people in a city take the train, a student asks passengers **on trains**. What happens if she asks 2,000 people instead of 200?

* [ ] The result gets closer to the truth about the city
* [ ] The result scatters more, since more kinds of people are asked
* [x] The result scatters less, but around the same wrong value
* [ ] Nothing changes, because the sample is biased

> **Explanation:** People who travel often are met more often on trains, and those who never do are not met at all. A larger sample reduces the sampling variation and leaves this bias as it is. The student only becomes surer of a number that is too high.

#### Q. A railway says that its trains are 40% full on average. Its passengers say that they mostly sit in **crowded** trains. Who is right?

* [ ] The railway, because it counts all trains
* [ ] The passengers, because there are more of them than trains
* [ ] Neither, because the two statements contradict each other
* [x] Both, because most passengers sit in the full trains

> **Explanation:** The railway averages over trains, the passengers over people. If one train carries 90 people and another one 10, the mean per train is 50, but 90 of the 100 passengers experience the full one. The mean for a passenger is $0.9 \cdot 90 + 0.1 \cdot 10 = 82$.

#### Q. Survey A mails 10,000 questionnaires and gets 900 back. Survey B draws 400 people at random and reaches 380 of them. Which result deserves **more trust**?

* [x] Survey B, because nearly everybody who was drawn has answered
* [ ] Survey A, because 900 answers are more than 380
* [ ] Survey A, because it contacted 25 times as many people
* [ ] Survey B, because a small sample is easier to check

> **Explanation:** In survey A 91% did not answer, and those who did may differ from the others in just the point that is asked about. The size of this error cannot be calculated from the 900 answers. In survey B only 5% are missing, and the standard error, at most 2.6 percentage points for a share, describes nearly all of the uncertainty.

#### Q. Volunteers for a sleep study are found through a newspaper and then assigned **by lot** to a new or an old treatment. What does this design allow?

* [ ] Statements about how common sleep problems are in the city
* [ ] Transferring the size of the effect to all adults in the city
* [ ] Comparing the groups without considering chance
* [x] Attributing a difference between the groups to the treatment

> **Explanation:** Random assignment makes the groups alike apart from chance, so a clear difference comes from the treatment. Random sampling would be needed to speak about all adults, and volunteers may differ from them. The two lotteries do different jobs.

#### Q. People who take vitamin tablets live longer on average than people who do not. Which explanation is a **confounder**?

* [ ] The tablets contain more vitamins than the label says
* [ ] The study observed too few people for a precise comparison
* [x] People who care about their health take tablets and exercise
* [ ] Some people forgot to say that they take tablets

> **Explanation:** A confounder influences both the supposed cause and the result. Care for one's health leads to tablets and, by other ways, to a longer life, so the two go together even if the tablets do nothing. More data of the same kind would not remove this.

#### Q. For the data 2, 3, 3, 4, 48, what are the **mean** and **median**?

* [x] Mean 12, median 3
* [ ] Mean 3, median 12
* [ ] Mean 12, median 4
* [ ] Mean 3, median 3

> **Explanation:** The mean is $60/5 = 12$ and the median (third sorted value) is 3. The single value 48 drags the mean far above the four others, while the median would be the same if the last value were 5 or 5,000.

#### Q. You know only the number of households and one summary of their incomes, and you need to recover the **total income**. Which summary must it be?

* [x] Mean
* [ ] Median
* [ ] Mode
* [ ] Interquartile range

> **Explanation:** Total $= n \times \bar{x}$, so only the mean gives back the sum. The median is often better for a typical household when incomes are skewed, but it does not determine the total.

#### Q. In a company the mean salary is 4,100 and the median salary is 3,200. What does this **suggest**?

* [ ] Most employees earn more than 4,100
* [ ] The salaries are roughly symmetric around 3,650
* [x] A few salaries are much higher than the others
* [ ] One of the two numbers was calculated wrongly

> **Explanation:** Half of the employees earn at most 3,200. High salaries pull the mean up and leave the median where it is, so more than half earn less than the mean. This is the usual picture for incomes.

#### Q. Group A has 10 pupils with a mean of 80 points, group B has 30 pupils with a mean of 60 points. What is the mean of **all 40 pupils**?

* [ ] 62.5
* [x] 65
* [ ] 70
* [ ] 75

> **Explanation:** Each group counts by its size: $(10 \cdot 80 + 30 \cdot 60)/40 = 2{,}600/40 = 65$. The mean of the two means, 70, treats 10 pupils like 30. The value 75 has the weights the wrong way round.

#### Q. A fund gains 60% in the first year and loses 50% in the second. What constant change per year gives the **same final value**?

* [ ] A gain of 5%
* [ ] A loss of 5%
* [ ] A loss of 10%
* [x] A loss of 10.6%

> **Explanation:** Growth multiplies: $1.6 \cdot 0.5 = 0.8$, so a fifth of the money is gone. The factor per year is the geometric mean $\sqrt{0.8} = 0.894$. The arithmetic mean of the changes, a gain of 5%, hides the loss, and two losses of 10% would leave 0.81.

#### Q. A car drives 60 km at 60 km/h and the same way back at 120 km/h. What is its **average speed**?

* [x] 80 km/h
* [ ] 85 km/h
* [ ] 90 km/h
* [ ] 100 km/h

> **Explanation:** The trip takes $1 + 0.5 = 1.5$ hours for 120 km, and $120/1.5 = 80$. The mean of the two speeds, 90, would be right if the car had driven at each speed for the same time. Here the slow half takes twice as long.

#### Q. You must describe the values 1, 2, 3, 4, 20 by one number and pay the **absolute distance** from it to each value. Which number is cheapest?

* [x] 3
* [ ] 4
* [ ] 6
* [ ] 10.5

> **Explanation:** The median makes the sum of the distances as small as possible: $2 + 1 + 0 + 1 + 17 = 21$. The mean, 6, costs 28. It is the best choice if you pay the squared distances, and then the 20 has a much larger say.

#### Q. The waiting times in a clinic have a histogram with **two humps**, at 10 and at 60 minutes, and the mean is 35 minutes. What is the best next step?

* [ ] Report the mean, since it lies in the middle between both humps
* [x] Look for two groups, such as with and without appointment
* [ ] Choose wider bins until only one hump is left
* [ ] Remove the smaller hump as a collection of outliers

> **Explanation:** Hardly anybody waits 35 minutes, so the mean describes nobody. Two humps usually mean that two kinds of cases are mixed, and each deserves its own summary. Wider bins only hide what the data show.

#### Q. What is the **population standard deviation** of the data 2, 4, 4, 4, 5, 5, 7, 9?

* [ ] 4.0
* [x] 2.0
* [ ] 2.14
* [ ] 5.0

> **Explanation:** The mean is 5 and the squared deviations sum to $9+1+1+1+0+0+4+16 = 32$. Divided by $n = 8$ this gives the variance 4, so $\sigma = 2$. Division by $n - 1 = 7$ gives the sample standard deviation $s = 2.14$.

#### Q. Why does the **sample variance** divide by $n - 1$ instead of $n$?

* [ ] To make the variance less sensitive to outliers
* [x] To be right on average for the population variance
* [ ] To convert the variance into the original units
* [ ] To make the variance equal to the squared mean

> **Explanation:** The distances are measured from $\bar{x}$ and not from the unknown $\mu$. No number is closer to the sample, in squares, than $\bar{x}$, so the sum of squares comes out too small by $\sigma^2$ on average. Dividing by $n - 1$ corrects this, and $E[s^2] = \sigma^2$.

#### Q. Elephants in a herd weigh 5,000 kg with a standard deviation of 400 kg. Mice in a cage weigh 20 g with a standard deviation of 3 g. Which group varies more, **relative to its mean**?

* [ ] The elephants, because 400 kg is much more than 3 g
* [ ] The elephants, because their variance is larger
* [x] The mice, with 15% against 8%
* [ ] Neither, because the units are different

> **Explanation:** The coefficient of variation $s/\bar{x}$ has no unit: $400/5000 = 0.08$ and $3/20 = 0.15$. It makes sense for quantities with a true zero, such as weights, but not for temperatures in degrees Celsius.

#### Q. Temperatures have a standard deviation of 5 degrees Celsius. What is it in degrees **Fahrenheit** (multiply by 1.8 and add 32)?

* [ ] 5
* [x] 9
* [ ] 37
* [ ] 41

> **Explanation:** Adding 32 moves all values and their mean by the same amount, so the distances from the mean stay the same. The factor 1.8 stretches them: $1.8 \cdot 5 = 9$. The variance grows by the factor $1.8^2 = 3.24$.

#### Q. With the usual convention, which puts the smallest value at 0% and the largest at 100%, what is the **IQR** of 3, 5, 5, 5, 8, 10, 10, 10, 14?

* [ ] 11
* [x] 5
* [ ] 8
* [ ] 3

> **Explanation:** With $n = 9$, $Q_1$ sits at position $1 + 8 \cdot 0.25 = 3$, giving 5, and $Q_3$ at position $1 + 8 \cdot 0.75 = 7$, giving 10. So the IQR is $10 - 5 = 5$. The range is 11. Other conventions exist, and for few values they can differ clearly.

#### Q. The largest of 100 different values is typed with **one zero too many**. Which number does not change?

* [ ] The mean
* [ ] The standard deviation
* [ ] The range
* [x] The interquartile range

> **Explanation:** The quartiles depend on the values around the 25th and the 75th place, and the largest value stays the largest. The range depends on nothing but the two extremes, and the standard deviation squares the enormous distance.

#### Q. In a boxplot the box reaches from 20 to 30. The two largest values are 44 and 50. What is drawn at the **upper end**, with the usual rule of 1.5 IQR?

* [x] A whisker up to 44, and a point at 50
* [ ] A whisker up to 50
* [ ] A whisker up to 45, and a point at 50
* [ ] A whisker up to 44, and nothing beyond it

> **Explanation:** The fence lies at $30 + 1.5 \cdot 10 = 45$. The whisker ends at the last value inside the fence, not at the fence itself, and 50 is shown as a single point. Such a point asks for a closer look. It is not a proof of a mistake.

#### Q. Mia scored 62 of 100 points and was at the **90th percentile**. What does that mean?

* [ ] She solved 90% of the problems
* [x] About 90% of the participants scored no higher than she did
* [ ] About 10% of the participants scored lower than she did
* [ ] Her score is 90% of the best score

> **Explanation:** A percentile describes a place in the order, not a share of the points. In a hard test 62 points can be a top result. The percentile alone does not say how far the next ones are away.

#### Q. In a table of delivery times, 60% of the values are below 30 minutes and 80% are below 40 minutes. What can you say about the **75th percentile**?

* [ ] It is exactly 37.5 minutes
* [ ] It lies above 40 minutes
* [ ] Nothing, because the single values are missing
* [x] It lies between 30 and 40 minutes

> **Explanation:** The cumulative share passes 75% somewhere in the class from 30 to 40. The value $30 + 10 \cdot 15/20 = 37.5$ assumes that the values are spread evenly within the class, which is a reasonable estimate and not a fact.

#### Q. In a sample of 8 values, one was typed as 1,000 times its true size. You flag all values **more than 3 standard deviations** from the mean. What happens?

* [ ] The wrong value is flagged, since it is so extreme
* [ ] All eight values are flagged, since the mean has moved
* [x] Nothing is flagged, since the standard deviation grows as well
* [ ] The seven good values are flagged, since they are far from the mean

> **Explanation:** The wrong value inflates the yardstick by which it is measured. In a sample of $n$ values no z-score can exceed $(n-1)/\sqrt{n}$, and for $n = 8$ this is 2.47. The rule can never flag anything here. Rules based on the median and the median absolute deviation, or on the quartiles, do not have this weakness.

#### Q. In a histogram of ages, the class from 20 to 30 has 40 people and the class from 30 to 50 has 60 people. Which bar must be **higher**?

* [x] The first one, because it has more people per year of age
* [ ] The second one, because it stands for more people
* [ ] The second one, because its class is wider
* [ ] Both have the same height, because the areas must be equal

> **Explanation:** With unequal classes the area stands for the count. The heights are $40/10 = 4$ and $60/20 = 3$ people per year. A second bar of height 60 would make the class look three times as important as the first.

#### Q. You want to compare the delivery times of **12 shops** with several hundred deliveries each. Which picture shows most?

* [ ] One histogram of all deliveries together
* [ ] A pie chart with one slice for each shop
* [ ] A bar chart of the 12 means
* [x] Twelve boxplots side by side

> **Explanation:** Boxplots on a common scale show centre, spread and values far out for each shop at a glance. The bars would hide whether a shop is always slow or only sometimes. For a handful of values per shop, one would simply draw all of them.

#### Q. Which data are most likely **skewed to the left**?

* [ ] Yearly incomes in a city
* [x] Marks in an easy test (100 is the best)
* [ ] Waiting times for a taxi
* [ ] Body heights of the adult men in a city

> **Explanation:** Most marks pile up near the maximum, and a few weak ones form a tail on the left. Incomes and waiting times have a wall at zero and a long tail on the right. Heights of adult men are nearly symmetric.

#### Q. In a game you win 1 euro with probability 0.99 and lose 99 euros with probability 0.01. What are the **mean and the skewness** of the result?

* [ ] Mean positive, skewness positive
* [ ] Mean positive, skewness negative
* [x] Mean 0, skewness negative
* [ ] Mean 0, skewness positive

> **Explanation:** The mean is $0.99 \cdot 1 - 0.01 \cdot 99 = 0$. The rare large loss dominates the average of the cubes, so the skewness is negative, here $-9.85$. Somebody who watches 50 rounds will often see only wins and believe that the game is a gift.

#### Q. A distribution has **excess kurtosis** well above zero. What does this indicate compared with a normal distribution of the same standard deviation?

* [x] It has heavier tails: values far out are more common
* [ ] It is skewed to the left
* [ ] It has lighter tails: values far out are less common
* [ ] It has a sharper peak and no values far out

> **Explanation:** The kurtosis is the average fourth power of the z-scores, and there the values far out dominate. A normal distribution has kurtosis 3, which is excess kurtosis 0. Programs differ in which of the two they report.

#### Q. A machine cuts bars that are 2 mm **too long on average**, with a standard deviation of 1.5 mm. What is the root mean squared deviation from the wanted length?

* [ ] 0.5 mm
* [ ] 1.5 mm
* [x] 2.5 mm
* [ ] 3.5 mm

> **Explanation:** $E[(X-a)^2] = \sigma^2 + (\mu - a)^2 = 2.25 + 4 = 6.25$, and the root is 2.5. Scatter and offset add up by their squares. Adjusting the machine removes the offset, and then 1.5 mm remain.

#### Q. A bakery weighs 36 loaves and reports "500 g, **standard error** 2 g". What do the 2 g describe?

* [ ] How much a single loaf typically deviates from 500 g
* [x] How much a mean of 36 loaves typically misses the true mean
* [ ] The difference between the heaviest and the lightest loaf
* [ ] The largest error that the mean can have

> **Explanation:** The standard error is $\sigma/\sqrt{n}$. The single loaves scatter much more, with a standard deviation of $2 \cdot \sqrt{36} = 12$ g. A report should always say which of the two numbers stands behind the plus-minus sign.

#### Q. A mean of 50 independent measurements has a standard error of 6. How many measurements are needed **in total** for a standard error of 2?

* [ ] 100
* [ ] 150
* [x] 450
* [ ] 1,350

> **Explanation:** The standard error falls with $\sqrt{n}$, so a third of it takes nine times as many values, $9 \cdot 50 = 450$. The first measurements are the most valuable ones, and each further digit of precision costs a hundred times the effort.

#### Q. Study A tests 300 pupils drawn from all schools of a country. Study B tests 300 pupils from **ten complete classes**. The pupils' scores scatter equally. Which mean is more precise?

* [x] That of study A, because classmates resemble each other
* [ ] That of study B, because complete classes leave nobody out
* [ ] Both are equally precise, because both have 300 pupils
* [ ] It depends on the size of the country

> **Explanation:** The formula $\sigma/\sqrt{n}$ needs independent values. Pupils of one class share a teacher and a neighbourhood, so each further classmate adds less new information. If the correlation within a class is 0.2, the variance of the mean is $1 + 29 \cdot 0.2 = 6.8$ times as large as for independent pupils.
