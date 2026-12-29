# Bayes' Theorem

A test for a disease finds 95% of the sick people. Of the healthy ones it wrongly reports only 5%. You take part in a screening, and your result is positive. How likely is it that you are ill?

Many people answer 95%. The right answer depends on a number that has not been mentioned yet: how common the disease is. If 2% of the people in the screening have it, the probability is only 28%. (The test and all its numbers are made up, but real screening works like this.)

The 95% answers the question "how often is the test positive if I am ill?" We want to know "how often am I ill if the test is positive?" Bayes' theorem leads from one to the other.

## Count people

Imagine 1,000 people in the screening. 20 of them are ill, and the test finds 19 of these. The other 980 are healthy, and 5% of them, 49 people, get a false alarm.

![1,000 dots: 19 sick people with a positive test, one sick person who was missed, 49 healthy people with a positive test and 931 healthy people with a negative one. On the right, only the 68 positive ones, of whom 19 are sick](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/bayes_theorem_people.svg)

There are $19+49=68$ positive results. You are one of these 68, and 19 of them are ill. So the probability is

$$
P(\text{ill}\mid\text{positive})=\frac{19}{68}\approx0.279 .
$$

The test is good, but the healthy people are so many that even a small share of them outnumbers the sick. Counting an imagined crowd in this way is called using *natural frequencies*. It is the best way to explain the result to someone else, and it is a complete calculation, not a simplification.

A negative result is much clearer. There are $1+931=932$ of them, and one belongs to a sick person. The probability of disease has fallen from 2% to about 0.1%.

## The formula

Let $D$ be the event that a person is ill and $+$ a positive test. By the [multiplication rule](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/conditional_probability.md) the probability that both happen can be written in two ways, depending on where we start:

$$
P(D\mid+)\thinspace P(+)=P(D\cap+)=P(+\mid D)\thinspace P(D) .
$$

Divide by $P(+)$:

$$
P(D\mid+)=\frac{P(+\mid D)\thinspace P(D)}{P(+)} .
$$

That is Bayes' theorem. The probability $P(D)$ before the test is called the *prior*, and $P(D\mid+)$ is the *posterior*. The denominator is the share of positive tests among all people. It is usually not given, but the [law of total probability](https://github.com/djeada/Statistics-Notes/blob/main/notes/probability/total_probability.md) provides it, by adding the positive tests of the sick and of the healthy:

$$
P(+)=P(+\mid D)P(D)+P(+\mid D^c)P(D^c)=0.95\cdot0.02+0.05\cdot0.98=0.019+0.049=0.068 .
$$

The result is $0.019/0.068\approx0.279$. These are the 19 and the 68 people, divided by 1,000.

The two conditional probabilities have the same numerator and different denominators. $P(+\mid D)=19/20$ compares the 19 with all sick people, and $P(D\mid+)=19/68$ compares them with all positive people. The first one, the *sensitivity*, is a property of the test. The second is a property of the test and the crowd together. In machine learning the same two numbers are called [recall and precision](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/metrics.md).

## The prior matters

Now suppose that you did not go to a screening. You went to a doctor, with symptoms, and one in five patients who come with these symptoms has the disease. The test is the same, but the prior is 20% instead of 2%, and the posterior becomes

$$
\frac{0.95\cdot0.2}{0.95\cdot0.2+0.05\cdot0.8}=\frac{0.19}{0.23}\approx0.826 .
$$

![Probability after the test against the probability before it. One positive test lifts 2% to 28% and 20% to 83%, and two independent ones lift 2% to 88%](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/bayes_theorem_prior.svg)

The same piece of paper from the laboratory means "probably not" for one person and "probably" for another. That is not a weakness of the method. A positive result is evidence, and evidence changes what was known before. It cannot replace it.

## The odds form

The formula becomes simpler if we compare "ill" with "healthy" directly. Write Bayes' theorem for $D$ and for $D^c$ and divide one by the other. The awkward $P(+)$ cancels:

$$
\frac{P(D\mid+)}{P(D^c\mid+)}=\frac{P(D)}{P(D^c)}\cdot\frac{P(+\mid D)}{P(+\mid D^c)} .
$$

The ratio of a probability to its opposite is called the *odds*. The last factor is the *likelihood ratio*. It says how many times more often the result appears among the sick than among the healthy. So

$$
\text{odds after}=\text{odds before}\times\text{likelihood ratio} .
$$

For our test the likelihood ratio of a positive result is $0.95/0.05=19$. The odds before the test are $2:98$, or $1:49$. After it they are $19:49$, and as a probability this is $19/(19+49)=19/68$ again. For the patient with symptoms, $1:4$ becomes $19:4$, or $19/23$. A negative result has the ratio $0.05/0.95=1/19$, and $1:49$ becomes $1:931$.

![A scale of odds. From 2.0% before the test, one positive result leads to 27.9%, a second to 88.0%, and a negative one to 0.1%. All steps have the same length](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/bayes_theorem_odds.svg)

This form separates the two sources of knowledge. The prior odds belong to the person, the likelihood ratio belongs to the test. It also shows what makes evidence strong: not that the result is common among the sick, but that it is much *more* common there than among the healthy. A test that is positive for everybody finds 100% of the sick, has the ratio 1, and says nothing.

## A second test

You are positive, and the probability is 28%. The obvious thing to do is to test again. What if the second result is positive too?

What we know after the first test is simply the prior for the second. The odds $19:49$ are multiplied by 19 once more:

$$
\frac{19}{49}\cdot19=\frac{361}{49},\qquad P(D\mid+,+)=\frac{361}{361+49}\approx0.880 .
$$

In code, the posterior of one step is the prior of the next:

```python
def update(prior, if_ill, if_healthy):
    odds = prior / (1 - prior) * if_ill / if_healthy
    return odds / (1 + odds)


p = 0.02
for test in (1, 2, 3):
    p = update(p, 0.95, 0.05)
    print(test, round(p, 3))
```

```text
1 0.279
2 0.88
3 0.993
```

It does not matter whether the results are used one after the other or both at once, and in which order they come, because the factors are only multiplied.

There is an assumption hidden in the word "simply". We used 95% and 5% again for the second test, although a first result was already known. This is right only if the two results are *conditionally independent*: among the sick, the first result says nothing about the second, and the same among the healthy. The errors of the test have to be pure bad luck, new each time.

## When the tests are not independent

Often they are not. Suppose some healthy people carry a harmless substance to which the test reacts. It will react again tomorrow. Suppose also that in some sick people the test cannot work, now or later. To see what this does, let us say that four out of five errors are of this lasting kind and the fifth is chance. The test as a whole is as good as before, with 5% errors.

Take 10,000 people, of whom 9,800 are healthy. For 4% of them, 392, the test is always positive, and by chance another 98 are positive the first time. That makes the 490 false alarms we expect. All of them are tested again. The 392 are positive once more. The 98 had bad luck and will hardly have it twice: one of them is positive again. Of the 190 sick people with a positive first test, 188 are positive again. So

$$
P(D\mid+,+)\approx\frac{188}{188+393}\approx0.32 .
$$

Instead of 88% we have 32%. The second test has told us almost nothing new, since it repeats the first with its mistakes.

![Probability of disease after two positive tests. It falls from 88% if no errors are repeated to 62% if 20% of them are, to 32% at 80% and to 28% if all are](https://github.com/djeada/Statistics-Notes/raw/refs/heads/main/assets/probability/bayes_theorem_dependence.svg)

Even if only one error in five is of the lasting kind, the probability drops to 62%. So multiplying likelihood ratios is a strong claim. Whenever errors tend to be repeated, it makes us too certain. A second test should be of a different type, with different reasons to fail.

Data can show which situation we have. Test all positive people again. With independent results $0.95\cdot19+0.05\cdot49\approx20.5$ out of 68 would be positive a second time, about 30%. In the second model it is 85%. The same question arises whenever several witnesses, sensors or web pages agree: have they come to it independently, or did they copy from each other?

## More than two explanations

The theorem works for any number of cases $B_1,\ldots,B_n$ that exclude each other and cover everything. Each case is weighted with its prior times the probability it gives to what we saw, and the weights are divided by their sum:

$$
P(B_i\mid A)=\frac{P(A\mid B_i)P(B_i)}{P(A\mid B_1)P(B_1)+\cdots+P(A\mid B_n)P(B_n)} .
$$

In the note on total probability, Anna is late with probability 5% on dry, 20% on rainy and 50% on snowy days. Today she was late. What was the weather?

| Weather | Before | Late in this weather | Product | After |
|---|--:|--:|--:|--:|
| dry | 60% | 5% | 0.03 | 21% |
| rain | 30% | 20% | 0.06 | 43% |
| snow | 10% | 50% | 0.05 | 36% |

Snow explains a delay best, but rain is more probable, because it is more common. If the cases are the possible values of an unknown parameter, the table becomes a whole curve. That is [Bayesian statistics](https://github.com/djeada/Statistics-Notes/blob/main/notes/extensions/bayesian_vs_frequentist.md).

## What to be careful about

The theorem itself is one line of algebra and cannot fail. What can fail are the numbers in it.

The prior must describe the people to whom the test is applied. The prevalence in the whole country is wrong for patients with symptoms, and also for people who volunteer. If the prior is uncertain, calculate with several values. If the answer does not change much, all is well. If it does, one has at least learned what has to be found out.

The likelihoods may not travel either. A sensitivity measured on severely ill hospital patients is often too high for people in an early stage. And a prior of exactly 0 or 1 can never be moved, because no factor changes odds of 0. Such a prior claims that no evidence whatsoever could be of interest. It should be kept for contradictions.

An alarm system faces the same trouble as our screening. The course lesson on [false alarms](https://github.com/djeada/Statistics-Notes/blob/main/course/29-false-alarms-and-detection-performance/theory.md) shows how to choose its threshold.

## Questions

**1.** A hypothetical test for BSE ("mad cow disease") is positive for 70% of the infected and 10% of the healthy cows. 2% of the cows are infected. What does a positive result mean? What prior would be needed to reach 50%?

<details>
<summary>Answer</summary>

The likelihood ratio is $0.7/0.1=7$, so $1:49$ becomes $7:49$, which is $1:7$. The probability is $1/8$, or 12.5%. To reach odds of $1:1$ the prior odds must be $1:7$, a prior of 12.5%. For the test in the text one needs $1:19$, or 5%.

</details>

**2.** Your first test is positive, the second (independent) one negative. How likely is the disease?

<details>
<summary>Answer</summary>

The factors are 19 and $1/19$, and their product is 1. We are back at 2%. The order makes no difference. That the two results cancel exactly is a special feature of this test, for which both error rates are 5%.

</details>

**3.** A crime has been committed in a town by one of 50,001 inhabitants, and nothing else is known. A trace at the scene matches a suspect who was found by chance. Only one person in 10,000 would match by accident. The prosecutor says: "The probability that he is innocent is 1 in 10,000." What is it?

<details>
<summary>Answer</summary>

The prosecutor has confused $P(\text{match}\mid\text{innocent})$ with $P(\text{innocent}\mid\text{match})$. Among the 50,000 innocent people we expect 5 matches, and the culprit matches too. The odds of guilt are $1:5$, and the probability of innocence is $5/6$, about 83%. With further independent evidence against the suspect this changes quickly, but it has to be named.

</details>

**4.** A scanner finds 99% of all bombs and gives a false alarm for one harmless bag in 1,000. One bag in a million contains a bomb. The alarm sounds. How likely is a bomb, and is the scanner useless?

<details>
<summary>Answer</summary>

The likelihood ratio is $0.99/0.001=990$, and the odds become about $990:1{,}000{,}000$. That is a probability of about 0.001. Practically every alarm is false. Still, the scanner has reduced the search from a million bags to about a thousand, which can be opened by hand. A weak posterior can be a good reason to look closer.

</details>

**5.** Is it possible that a positive test makes a disease *less* probable?

<details>
<summary>Answer</summary>

Yes, if the likelihood ratio is below 1, that is, if the result is more common among the healthy than among the sick. Then "positive" is just an unlucky name, and one should read the test the other way round. Whatever the numbers are, if one result raises the probability, the other one must lower it, because the prior is the average of the possible posteriors.

</details>

**Practice:** [exercises with solutions](https://github.com/djeada/Statistics-Notes/blob/main/exercises/probability/bayes_theorem.md) and a [notebook with experiments](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/probability/bayes_theorem.ipynb).
