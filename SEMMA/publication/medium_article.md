# Can We Predict an F1 Pit Stop One Lap Ahead? A SEMMA Case Study

*A reproducible walkthrough of synthetic Formula 1 pit-stop prediction, from sampling and feature review to held-out assessment.*

Formula 1 teams make pit decisions under pressure. A prediction model might help an analyst notice a lap situation that deserves a closer look—but only if the model uses information that would actually be available, and only if its results are evaluated on data it did not help select.

This project asks a narrow question: **given a supplied lap situation, how well can a model estimate whether a pit stop occurs on the next lap?** It does not try to choose an optimal strategy or claim that machine learning can improve race outcomes.

I used the SEMMA framework—**Sample, Explore, Modify, Model and Assess**—to organize the work. After assessment, I added a local scoring demonstration as a delivery artifact.

## The data is synthetic, and that changes the claim

The project uses the [Kaggle Playground Series S6E5 pit-stop dataset](https://www.kaggle.com/competitions/playground-series-s6e5/data). The uploaded snapshot contains 439,140 labeled training rows, 188,165 unlabeled competition-test rows and a sample-submission file. The target is `PitNextLap`.

Kaggle describes the competition dataset as synthetic and inspired by an F1 strategy dataset. So the rows are treated as synthetic examples—not verified driver–race–lap events. Any result below measures performance on this competition distribution. It does not establish real-race forecasting ability.

## Sample: reserve a fair assessment

I validated the three files’ IDs, labels and schemas, checked the test/submission ID order, and saved SHA-256 fingerprints for the source snapshot. I retained all labeled rows at their natural class frequency. The frozen partitions contain:

- **263,484 training rows**
- **87,828 validation rows**
- **87,828 internal assessment rows**

The target rate in training is **19.898%**. A model that always predicts “no pit” would still achieve about 80% accuracy while catching none of the pit events, so accuracy alone cannot tell the story.

The competition `test.csv` has no labels. I did not treat it as a test set for local model evaluation; the labeled internal assessment partition serves that purpose.

## Explore: look for patterns without overclaiming

The Explore analysis used the training partition for outcome-conditioned summaries and plots. It had no missing values, and no rows violated the initial range screens for fields such as lap number, tyre life, position, lap time or race progress.

The largest absolute Pearson associations with `PitNextLap` were `TyreLife` (0.272), `LapNumber` (0.266), `Stint` (0.197), `RaceProgress` (0.184) and `Cumulative_Degradation` (−0.170). These are descriptive same-row associations. They do not establish a cause, guarantee future availability or prove that a field is safe to use.

The supplied context also warned against reading the files as real event logs. Training contains 849 distinct driver labels and four year values. One Year–Race combination has as many as 760 distinct driver labels, which is not a plausible verified starting grid. I did not sort IDs or rows to invent lap chronology.

## Modify: define what “one lap ahead” means

I set a provisional prediction boundary at the **end of the supplied current lap**, estimating a pit stop on the next lap. The boundary is an assumption for this static synthetic dataset, not a verified live-telemetry guarantee.

The model uses seven fields: compound, lap number, stint, tyre life, position, race progress and completed current-lap time. It excludes the ID and target, and also excludes `PitStop` plus derived fields whose timing or definitions were undocumented. `Driver`, `Race` and `Year` were excluded because their synthetic labels do not prove real identities or event chronology.

A post-whitelist audit uncovered a subtle leakage risk: **995 identical seven-feature groups crossed the original partitions**, because excluded columns could differ even when all model inputs were identical. I stopped before fitting a model, preserved the original split as a revision, and rebuilt the partitions grouping by the final feature representation. The revised split contains 1,757 duplicate groups within partitions and zero exact approved-feature groups crossing partitions. Explore was rerun on the corrected training split.

Numeric imputation and scaling, plus categorical imputation and one-hot encoding, are fitted inside each training fold with a scikit-learn pipeline. No oversampling or class weights were used.

## Model: compare simple and flexible candidates

I compared a constant-prior baseline, regularized logistic regression and histogram gradient boosting. A three-fold, shuffled, group-aware cross-validation was run on training only. Validation selected the model by ROC-AUC, with average precision as a tie-breaker. The pipeline and feature contract were then frozen before assessment.

| Candidate | Training CV ROC-AUC (mean ± SD) | Validation ROC-AUC | Validation average precision |
|---|---:|---:|---:|
| Constant-prior baseline | 0.5000 ± 0.0000 | 0.5000 | 0.1990 |
| Logistic regression | 0.8327 ± 0.0004 | 0.8330 | 0.5385 |
| Histogram gradient boosting | **0.9066 ± 0.0010** | **0.9075** | **0.6992** |

The selected histogram gradient-boosting pipeline was refit on the combined training and validation rows. Accuracy at 0.5 is reported as a descriptive operating point only; I did not optimize a decision threshold.

## Assess: the model ranks these synthetic examples well

On the once-opened assessment partition of 87,828 labeled rows, the pit rate was 19.898%. The frozen model reached **ROC-AUC 0.9077** and **average precision 0.6960**, compared with ROC-AUC 0.5000 and average precision 0.1990 for the constant-prior baseline.

| Assessment metric | Histogram gradient boosting | Constant-prior baseline |
|---|---:|---:|
| ROC-AUC | **0.9077** | 0.5000 |
| Average precision | **0.6960** | 0.1990 |
| Log loss | **0.2971** | 0.4990 |
| Brier score | **0.0923** | 0.1594 |
| Accuracy at 0.5 | **0.8690** | 0.8010 |

Five hundred paired bootstrap replicates, resampling exact feature groups, gave a 95% ROC-AUC interval of **0.9054–0.9100**. The method accounts for repeated identical predictor vectors, but not unknown dependence from the synthetic data generator.

The ten-bin mean absolute calibration gap was 0.0193. In the highest-probability decile, the average prediction was 0.7068 and the observed pit rate was 0.7623, so the model underpredicted in that bin. At the unoptimized 0.5 cutoff, recall was 0.6044 and precision was 0.6969. A race team would need to define the costs of missed events and unnecessary alerts before choosing any action threshold.

![Assessment ROC, precision–recall and calibration plots](../figures/05_assessment.png)

## Delivery: a local scoring demonstration

The repository includes a Streamlit form and batch CSV scorer using the frozen model. The local UI validates its inputs, checks the model checksum and displays the synthetic-data limitation. Four scorer tests passed, and a local Streamlit app test submitted the form and returned a probability without an exception.

The demo is not public or production deployed. It is not connected to telemetry, has no service authentication or monitoring, and must not be used for live race decisions.

## What the results do—and do not—show

The model discriminates between positive and negative examples in this synthetic competition snapshot far better than the constant baseline. That is a useful result for an educational SEMMA project. It is not evidence of real F1 strategy value: event identity and chronology are unverified, prediction-time assumptions are provisional, and synthetic-generator dependence may remain.

The full project artifacts include [reports](../reports/), [executed notebooks](../notebooks/), [training and assessment figures](../figures/), [frozen model and metric files](../artifacts/) and the [local scoring demo](../deployment/). The project still needs independent Claude or GPT-5 critique rounds, student manual verification and a clean Google Colab run before those requirements can be called complete. A public repository URL can be added here after the submission repository is reviewed.

*Dataset: [Kaggle Playground Series S6E5](https://www.kaggle.com/competitions/playground-series-s6e5/data). Method: [SAS SEMMA overview](https://support.sas.com/documentation/cdl/en/emgsj/62040/HTML/default/a003307712.htm).*
