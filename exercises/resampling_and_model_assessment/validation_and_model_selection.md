# Validation and Model Selection: Exercises

These problems belong to the note [Validation and Model Selection](https://github.com/djeada/Statistics-Notes/blob/main/notes/resampling_and_model_assessment/validation_and_model_selection.md). There is also a [notebook](https://github.com/djeada/Statistics-Notes/blob/main/notebooks/resampling_and_model_assessment/validation_and_model_selection.ipynb).

## 1. Three numbers

The data are 3, 5 and 10, and the model predicts the mean for everybody. Calculate the training error (MSE) and the leave-one-out error, first directly and then with the leverage. Suppose the values scatter with the variance $\sigma^2$. What are the expected values of the two errors?

<details>
<summary>Solution</summary>

The mean is 6, the residuals are $-3,-1,4$, and the training error is $26/3=8.67$.

Without the 3 the mean of the others is 7.5, and the error is $-4.5$. Without the 5 it is $5-6.5=-1.5$, and without the 10 it is $10-4=6$. The mean of the squares is $(20.25+2.25+36)/3=19.5$. With the leverage $\frac13$ each residual is divided by $1-\frac13$, that is, multiplied by 1.5, which gives the same three errors.

The training error is $\sigma^2(1-\frac13)=\frac23\sigma^2$ on average. The leave-one-out error is $\left(\frac32\right)^2=\frac94$ times as large, on average $\frac32\sigma^2$. This is exactly right for a mean of *two* values, $\sigma^2(1+\frac12)$, and slightly too high for our mean of three, $\sigma^2(1+\frac13)$. Cross-validation judges a model with a little less data than the final one has.

</details>

## 2. Two models and three criteria

For 50 observations a regression with 3 coefficients has $\mathrm{SSE}=120$, and one with 6 coefficients, which contains the first, has 104. Calculate AIC, AICc and BIC with $-2\log L=n\log(\mathrm{SSE}/n)$, up to a constant. Which model does each criterion choose? What would you do?

<details>
<summary>Solution</summary>

With the variance the models have $k=4$ and $k=7$ parameters. The first parts are $50\log2.40=43.8$ and $50\log2.08=36.6$.

| | AIC | AICc | BIC |
|---|--:|--:|--:|
| 3 coefficients | 51.8 | 52.7 | 59.4 |
| 6 coefficients | 50.6 | 53.3 | 64.0 |

AIC prefers the larger model, AICc the smaller one by a narrow margin, and BIC clearly the smaller one, since each parameter costs $\log50=3.91$ instead of 2.

For AIC three more coefficients pay if they lower $n\log\mathrm{SSE}$ by more than 6, here to an SSE below $120\thinspace e^{-6/50}=106.4$. The 104 is just beyond that. So the data do not decide. If the three extra variables cost money to measure, leave them out. If the purpose is prediction and they come for free, either model will do.

</details>

## 3. Six elections in a row

Sixty-four people each predict the winners of six close elections by tossing a coin. How many of them do you expect to get all six right? How likely is it that at least one does? A newspaper interviews this person about the seventh election. What has this to do with choosing a model?

<details>
<summary>Solution</summary>

Each person has the probability $(1/2)^6=1/64$, so we expect one. At least one appears with probability $1-(63/64)^{64}=0.635$.

The "expert" will be right about the seventh election with probability 1/2, like everybody else. The six successes are real, but they are the reason why this person was chosen and so do not count as evidence.

With models it is the same. The score of the best of 64 candidates contains the luck that made it the best. The seventh election is the test set, a new and fair trial.

</details>

## 4. The same five folds

Two models were compared with the same five folds. The errors (MSE) were

| Fold | 1 | 2 | 3 | 4 | 5 |
|---|--:|--:|--:|--:|--:|
| Simple | 4.1 | 5.0 | 3.9 | 5.4 | 4.6 |
| Complicated | 4.0 | 4.7 | 3.8 | 5.2 | 4.3 |

The standard error of the second mean is about 0.25. "The difference is smaller than one standard error, so the models are equally good." Is this conclusion right?

<details>
<summary>Solution</summary>

The means are 4.6 and 4.4, and the difference of 0.2 is indeed less than 0.25. But the 0.25 describes how much the *folds* differ. Fold 4 is difficult for both models and fold 3 easy for both. Since both were judged on the same folds, the differences are what matters: 0.1, 0.3, 0.1, 0.2, 0.3. The complicated model is better in every fold, and the differences have a standard error of only 0.045.

So the complicated model is probably a little better. This does not mean that one has to take it. The rule of taking the simplest model within one standard error is a preference for simplicity and not a test of equality. Whether 4% less squared error is worth the additional complexity depends on the use.

</details>

## 5. Leak or no leak?

Decide for each case. (a) All incomes are replaced by their logarithms before the data are divided. (b) A model that predicts whether a patient has pneumonia uses, among others, the variable "received antibiotics". (c) Photos of 300 birds are divided at random, and some birds were photographed several times within a minute. (d) After cross-validation the final model is fitted once more to all data.

<details>
<summary>Solution</summary>

(a) No leak. The logarithm of one income does not depend on the other rows. Nothing has been *learned* from the data.

(b) A leak, and one that no division can repair. The antibiotics were given because a doctor had already suspected pneumonia. In the data the variable predicts splendidly, and at the moment when the model is needed it is not known yet.

(c) A leak. Two nearly identical photos may lie on both sides of the division. All photos of one bird belong in the same fold.

(d) No leak, and good practice. The score belongs to the recipe, and the recipe with a little more data will be about as good or slightly better.

</details>

## 6. Sales of tomorrow

A shop wants to predict tomorrow's sales. A model uses the sales of the days before and after in its training data to estimate a level for each week. With random folds of days the RMSE is 5, and when it is trained on the past only and tested on the following days it is 12 (invented). Which number should the shop expect? Does this show that the model is bad?

<details>
<summary>Solution</summary>

The shop should expect about 12. With random folds the held-out Wednesday lies between a Tuesday and a Thursday from the training data. The model only has to fill a gap. Tomorrow has no Thursday beside it.

The 5 is a correct answer to another question: how well can a missing day in the past be filled in?

Whether 12 is good or bad cannot be said without a baseline on the same days, for instance the sales of the same weekday one week before. If that has an RMSE of 20, the model is useful. If it has 11, the shop needs no model. The division must imitate the use, and the baseline must be judged with the same division.

</details>

## 7. Always wrong

Ten of 20 people are ill. A model without any predictor assigns everybody to the class that is more frequent in the training data. What accuracy does leave-one-out report? What is the true accuracy, and what do you learn from this?

<details>
<summary>Solution</summary>

Leave out an ill person. Among the other 19 there are 9 ill and 10 healthy ones, so the model says "healthy" and is wrong. Leave out a healthy person, and it says "ill" and is wrong again. The reported accuracy is 0%, although any fixed answer is right for 50% of new people.

The held-out person and the training data are not independent. What is taken out is missing on the other side, so they are pushed in opposite directions. For most models this is a tiny effect, but a model that has learned nothing feels it fully.

One remedy is to use *stratified* folds, in which each class has the same share everywhere. Then neither class is ever pushed below the other by the division itself.

</details>
