# Introduction to Statistics

A gym with 4,000 members wants to replace the monthly fee by a price per visit. To set the price it has to know how often a member trains. A student stands at the door for a week, asks 160 people "How many times a week do you come?", and gets a mean of 2.9. So the gym expects about $4000\cdot2.9=11{,}600$ paid visits a week.

Then somebody looks at the turnstile. It counted 5,200.

Nobody lied, and nobody miscounted. Both numbers are right, but they answer different questions. This note is about the difference. It introduces the words that all other notes use, and two ways in which data can miss the truth: *variation*, which a larger sample reduces, and *bias*, which it does not.

## What the student saw

The gym is made up, so we can look behind the scenes. In an ordinary week the members behave like this:

| visits per week | 0 | 1 | 2 | 3 | 4 | 5 | total |
|---|--:|--:|--:|--:|--:|--:|--:|
| members | 1,600 | 1,000 | 600 | 400 | 200 | 200 | 4,000 |
| visits they make | 0 | 1,000 | 1,200 | 1,200 | 800 | 1,000 | 5,200 |

The mean number of visits per member is $5200/4000=1.3$. That is what the gym wanted to know.

The student never met a list of members, though. She met visits. Somebody who trains five times a week walks past her five times and has five chances to be asked. Somebody who comes once has one chance, and the 1,600 members who stay at home have none. The people at the door are distributed like the second row of the table, and their mean is

$$
\frac{1\cdot1000+2\cdot1200+3\cdot1200+4\cdot800+5\cdot1000}{5200}=\frac{15200}{5200}=2.92 .
$$

![Bar chart of visits per week among all members and among people met at the door; the door has no members with zero visits and many more with three to five](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/foundations/introduction_to_statistics_door.svg)

How far off the door is can be said in general. Let $N_x$ of the $N$ members come $x$ times a week, let $\mu$ be their mean and $\sigma^2$ the mean of the squared distances from $\mu$. At the door each $x$ appears $xN_x$ times, so the mean there is

$$
\frac{\sum x\cdot xN_x}{\sum xN_x}=\frac{\sum x^2N_x/N}{\sum xN_x/N}=\frac{\mu^2+\sigma^2}{\mu}=\mu+\frac{\sigma^2}{\mu} .
$$

The step in the middle uses $\sigma^2=\sum x^2N_x/N-\mu^2$. In the gym $\sigma^2=2.11$, and $1.3+2.11/1.3=2.92$ again. The door would tell the truth only if $\sigma^2$ were zero, that is, if everybody trained equally often. The more the members differ, the more it exaggerates.

You have met this effect. A bus that is late collects more passengers than one that is early, so most passengers sit in full buses while the company reports that the average bus is half empty.

## Population, sample, parameter, statistic

The *population* is everything the question is about: here the 4,000 members in an ordinary week. The *sample* is what was observed: 160 interviews. A number that describes the population is a *parameter*, and it is usually unknown. A number calculated from the sample is a *statistic*, and we use it to estimate the parameter. The notes keep them apart by their letters.

| | population | sample |
|---|---|---|
| mean | $\mu$ | $\bar x$ |
| standard deviation | $\sigma$ | $s$ |
| proportion | $p$ | $\hat p$ |

Describing the 160 answers, by a mean or a chart, is *descriptive statistics*. It claims nothing beyond these 160. Saying something about the 4,000 members on the strength of 160 answers is *inferential statistics*, and there the trouble starts.

The population belongs to the question and not to the data. If the gym asked "What does a typical person in the building look like?", because it wants to buy benches, the door would be the right place and 2.9 the right answer. Before trusting any mean, ask what one row of the data stands for. Here a row was meant to be a member and was in fact a visit.

It also helps to ask from which list the sample was drawn. Such a list is called a *sampling frame*. The gym's register may still hold people who left last year and miss those who joined yesterday. A sample can speak only for the people in its frame. A survey among gym members says nothing about people who never joined one, however many members are asked.

## Two kinds of error

The gym tries again. This time a computer draws ten names from the register, and the student phones them. The answers are

$$
0,\ 1,\ 3,\ 0,\ 4,\ 1,\ 0,\ 2,\ 4,\ 0,\qquad \bar x=\frac{15}{10}=1.5 .
$$

That is not 1.3 either. Another ten names would give another mean. This is *sampling variation*: a random sample misses because of the luck of the draw, sometimes above and sometimes below.

To see both errors side by side, we let the computer repeat each survey 20,000 times, with 10, 40 and 160 people.

![Histograms of the means of simulated surveys for n = 10, 40 and 160: the means from the list gather around 1.3, those from the door around 2.9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/foundations/introduction_to_statistics_surveys.svg)

The surveys from the list are centred on the truth. With ten names a typical miss is 0.46, with 40 it is 0.23, with 160 it is 0.11. Four times as many people halve the error. The reason is the formula $\sigma/\sqrt n$, which the note on the [standard error](https://github.com/djeada/Statistics-Notes/blob/main/notes/sampling_and_sampling_distributions/standard_error_and_lln.md) derives.

The surveys at the door also get closer and closer together, but around 2.92. Their distance from the truth, $2.92-1.30=1.62$, is the same for every sample size. A systematic error of this kind is called *bias* (the note on [point estimation](https://github.com/djeada/Statistics-Notes/blob/main/notes/estimation/point_estimation.md) makes the word precise). A thousand interviews at the door would only make the gym surer of the wrong number.

So ten names from the list are worth more than any number of interviews at the door. And there is a second difference, which matters more in practice. The spread of a random sample can be judged from the sample itself, which is what [confidence intervals](https://github.com/djeada/Statistics-Notes/blob/main/notes/hypothesis_testing_and_confidence_intervals/confidence_intervals.md) do. The bias cannot. The 160 answers from the door look perfectly healthy, and only somebody who knows how they were collected can say what is wrong with them.

## Can a biased sample be repaired?

Sometimes, in part. We know that a person who comes $x$ times is $x$ times as likely to be met, so we can let each answer count $1/x$. The 5,200 visits then become

$$
\frac{1000}{1}+\frac{1200}{2}+\frac{1200}{3}+\frac{800}{4}+\frac{1000}{5}=2400
$$

people, and the corrected mean is $5200/2400=2.17$ visits per person.

This is better and still far from 1.3. The weights have restored the right proportions among those who come at all, but nobody can give a weight to a person who was never met. The 1,600 members at home are missing, and the door data do not even show that they exist. An adjustment can balance the groups that are in the sample. It cannot invent the ones that are not, and it needs to know how the sample came about.

## Where bias comes from

The door is a case of *sampling bias*: the way of sampling prefers some members to others. The random list avoids it but can still go wrong further on.

Suppose the student phones names from the register, and 80% of those who train pick up the phone and answer, but only 30% of those who never come. (Who likes to admit it?) On average the answers come from $0.8\cdot2400=1920$ out of every 2,400 active members and $0.3\cdot1600=480$ out of every 1,600 inactive ones. Their mean is $0.8\cdot5200/(1920+480)=1.73$ instead of 1.3. This is *non-response bias*. It can ruin a perfect random sample, which is why a survey should report how many people did not answer.

Those who do answer may give wrong answers. If people round their three visits up to four, the result is *measurement bias*, like that of a scale that always shows two kilograms too much. If they remember badly, and one group worse than the other, it is called *recall bias*. If the person who writes down the result hopes for a certain one, it is *observer bias*. *Blinding* helps against the last: the observer is not told who belongs to which group.

Some data have been filtered before anybody looks at them. The members of ten years' standing are those who did not cancel, and the companies in a book about success are those that still exist. Whoever studies only them falls for *survivorship bias*. In the same way, studies with a striking result are more likely to be printed than studies that found nothing. That is *publication bias*, and it makes the literature as a whole look more convincing than the research was. And finally there is the reader, who examines unwelcome results more strictly than welcome ones. This is *confirmation bias*, and no sampling plan protects from it.

## Ways to draw a sample

In a *simple random sample* every group of $n$ members has the same chance of being drawn. Nobody's judgement decides, so nobody's preference can enter. It takes a complete list and one line of code:

```python
import numpy as np

visits = np.repeat([0, 1, 2, 3, 4, 5], [1600, 1000, 600, 400, 200, 200])
rng = np.random.default_rng(1)
sample = rng.choice(visits, size=10, replace=False)
print(sample, sample.mean(), visits.mean())
```

```text
[0 1 3 0 4 1 0 2 4 0] 1.5 1.3
```

One can do better with some knowledge of the population. Say that 2,400 members have the basic contract and train 0.61 times a week on average, and 1,600 have the premium contract and train 2.34 times. A simple random sample of 40 may contain too many premium members by chance. A *stratified sample* rules that out: draw 24 from the basic group and 16 from the premium group, in proportion to their sizes. The typical miss drops from 0.23 to 0.19, as much as if we had phoned 61 people instead of 40. The gain is large here because the two groups differ a lot. If they were alike, it would be nothing.

Two other designs are chosen for convenience. A *systematic sample* takes every hundredth name after a random start. That is easy and usually fine, unless the list has a rhythm of its own: every seventh day in a diary is always a Sunday. A *cluster sample* draws whole groups, such as 5 of 50 branches of a chain, and asks people only there. It saves travelling and costs precision, because people of one branch resemble each other.

## Does the training plan work?

So far the gym only wanted to describe. Now it offers a training plan and asks whether the plan makes people come more often. Such a question compares two groups. The *explanatory variable* is the plan (yes or no), and the *response variable* is the number of visits.

Take eight members. Without the plan they would come 1, 2, 3, 4, 6, 8, 10 and 14 times in four weeks. The plan would add 2 visits for each of them. In real life nobody can know these numbers, since a person either has the plan or does not. We made them up in order to test the method.

First everybody may choose. The four keenest sign up. Afterwards those with the plan come $(8+10+12+16)/4=11.5$ times on average, and those without $(1+2+3+4)/4=2.5$ times. The difference is 9 visits, and only 2 of them are due to the plan. The other 7 were there before.

Keenness is a *confounder* here: it influences both who takes the plan and how often a person comes. In an *observational study*, where people or circumstances decide who gets what, one can compare people of equal keenness, if somebody has measured it. The confounders that nobody thought of remain. How far they can lead astray, up to a comparison that turns round completely, is shown in the course lesson on [Simpson's paradox](https://github.com/djeada/Statistics-Notes/blob/main/course/05-sampling-bias-and-simpson-s-paradox/theory.md).

In an *experiment* the researcher decides, and the best way to decide is by lot. There are 70 ways to give the plan to four of the eight members. The figure shows the difference between the groups for every one of them.

![Bar chart of the difference between the groups in all 70 assignments, centred on the true effect 2; the assignment in which the keenest four take the plan is the largest, 9](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/foundations/introduction_to_statistics_assignment.svg)

The average of the 70 differences is exactly 2, the true effect. A lottery does not know who is keen, so it favours neither group, and this holds for every confounder, known or unknown. But a single lottery can still miss badly: the differences run from $-5$ to 9, with a standard deviation of 3.1. That is the same lesson as before. Drawing lots removes the bias and leaves the variation, and variation is reduced by numbers. With 800 members of the same kind, 400 in each group, the standard deviation would be 0.29.

Two lotteries have now appeared, and they do different jobs. *Random sampling* decides who enters the study, and lets us speak about the population. *Random assignment* decides who gets the treatment, and lets us speak about causes. A trial with volunteers has the second without the first: the plan did help these people, but volunteers may not be like the others. A good opinion poll has the first without the second.

Even a randomized experiment can be spoiled if people drop out of one group more than out of the other, or if they do not follow the plan. Often it is not possible at all. Nobody may be made to smoke by lot, and experiments with people need their informed consent. Much of what we know about health therefore comes from observational studies, whose conclusions rest on more assumptions.

## What kind of data?

Data usually arrive as a table with a row for each unit and a column for each *variable*. Here are three rows of the register:

| member no. | contract | satisfied | visits | weight (kg) | postcode |
|--:|---|---|--:|--:|--:|
| 1041 | basic | hardly | 0 | 81.5 | 10115 |
| 1042 | premium | very | 3 | 64.0 | 80331 |
| 1043 | basic | fairly | 1 | 72.3 | 50667 |

What may be calculated depends on what a column means.

*Contract* is *categorical*: it names a group. The groups have no order, so the variable is called *nominal*. We can count them and give percentages. *Satisfied* is categorical too, but its answers have an order, hardly, fairly, very, which makes it *ordinal*. We may say that half of the members are at least fairly satisfied. We may not say that "very" is twice as good as "fairly", and writing 1, 2, 3 for the answers does not change that.

*Visits* and *weight* are *numerical*, because differences and sums make sense. Visits can be counted and are *discrete*. Weight can take any value in an interval and is *continuous*, even though the scale rounds it to 0.1 kg. Money is counted in cents but usually treated as continuous, since the steps are too small to matter.

*Postcode* and *member number* look numerical and are not. The mean of the three postcodes is 47037.7, which is nowhere. They are names made of digits.

Write the units and the meaning of a row next to the table. A column that mixes kilograms with pounds, or a table in which the same member appears once for each day, leads to wrong results without any error message. Rows that belong to the same person are also not independent of each other, and most formulas in these notes assume that they are.

How to summarize one column, once we have it, is the subject of the next note, on [descriptive statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/foundations/descriptive_statistics.md).

## Questions

**1.** A school offers four courses with 10, 10, 10 and 90 students, and nobody takes two of them. The school advertises an average course size of 30. A student paper asks all students for the size of their course. What mean does it find, and who is right?

<details>
<summary>Answer</summary>

The paper gets the answer 10 from 30 students and 90 from 90 students, so the mean is $(30\cdot10+90\cdot90)/120=70$. Both are right. The school averages over courses, the paper over students. For somebody who wants to know what lessons feel like, 70 is the better number. This is the gym door again: with $\mu=30$ and $\sigma^2=1200$ the formula gives $30+1200/30=70$.

</details>

**2.** On a news site 50,000 readers click on a poll, and 62% are for a new bridge. A random sample of 500 inhabitants gives 48%. Which number do you trust, and what can you say about its error?

<details>
<summary>Answer</summary>

The 48%. A random sample of 500 has a standard error of about $\sqrt{0.48\cdot0.52/500}=0.022$, so it is unlikely to be wrong by more than 4 or 5 percentage points. The error of the click poll cannot be calculated at all. It depends on who reads the site and who bothers to click, and 50,000 votes say nothing about that. The number of votes only makes the poll precise, not right.

</details>

**3.** Members who joined ten years ago train 3 times a week on average, new members 1.5 times. The manager concludes that people learn to love training over the years. What else could explain the numbers?

<details>
<summary>Answer</summary>

Those who joined ten years ago and trained rarely have mostly cancelled. The ones still in the register are the survivors, and they may have trained 3 times a week from the first day. To find out, one would have to follow the same people over time, including those who leave.

</details>

**4.** The gym draws 200 random names from the register, and then lets these 200 people decide whether they want the training plan. What can it learn from this, and what not?

<details>
<summary>Answer</summary>

It learns how many of all members would want the plan, because the 200 were sampled at random. It does not learn what the plan does, because the members assigned themselves. For that it would have to draw lots among those who are willing: half of them get the plan now, the other half later.

</details>

**5.** In the experiment with eight members, someone proposes to form four pairs of equally keen members, (1, 2), (3, 4), (6, 8) and (10, 14), and to toss a coin within each pair. Is that still a random assignment? What is gained?

<details>
<summary>Answer</summary>

Yes. Chance still decides, and the average over all 16 results is still 2. But the assignment in which the four keenest get the plan can no longer happen. The differences now run from 0 to 4 instead of from $-5$ to 9. This is the idea of the stratified sample, applied to an experiment. It is called *blocking*.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/foundations/introduction_to_statistics.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/foundations/introduction_to_statistics.ipynb).
