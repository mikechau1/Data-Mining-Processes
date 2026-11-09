# Explore — Training-only F1 data understanding

Date: 2026-11-09. Status: actual uploaded competition files validated, partitions frozen and training exploration executed locally. No predictive model has been trained. Student verification, clean Colab execution and genuine Claude/GPT-5 critiques/revisions remain pending.

## Scope and protected data

Explore reads only `data/processed/train.csv`, after checking its fingerprint against the immutable sampling contract. The training partition has **263,484 rows**. Validation (87,828 rows) and labeled assessment (87,828 rows) are not loaded by the exploration script. Kaggle's 188,165-row unlabeled scoring file is not an assessment set.

Sample necessarily inspected the full labeled input for schema, label validity, duplicate grouping and partition construction. Explore's target-conditioned plots, correlations and grouped rates use training only. Source-level profiles are structural evidence, not permission to tune on held-out labels.

## Structure, types and missingness

The labeled source has 16 columns: `id`, 14 potential predictors, and `PitNextLap`. Three contextual fields are textual (`Driver`, `Compound`, `Race`); `Year`, `PitStop`, lap/stint/position and other measurements are numeric in the parsed source. IDs are string metadata. Numeric storage does not imply a continuous causal variable or pre-prediction availability.

Training has **zero missing values** across its columns, and all numeric candidate values are finite. No imputation is needed to repair this snapshot's training rows. A later inference pipeline may still require robust handling of missing/unseen values, fitted using training data only. Zero missingness does not establish complete telemetry coverage or absence of synthetic artifacts.

`training_profile.csv` records types, counts, cardinality and missingness. `numeric_summary.csv` records quantiles, mean, standard deviation and extrema. No valid extremes have been dropped, capped or relabeled during Explore.

## Target analysis

Training contains **52,429 next-lap pit rows**, a rate of **19.898%**; the remaining **80.102%** are non-pit rows. Thus an always-non-pit classifier could achieve about 80% training accuracy without finding any pit events. Accuracy alone is unsuitable evidence of success.

Keep competition ROC-AUC as the primary ranking metric, with average precision, log loss, Brier score, calibration, precision and recall as complementary assessment. There is no automatic need to rebalance a roughly one-in-five target. Any comparison of weights or thresholds must happen within development data, with natural assessment prevalence preserved. No SMOTE or synthetic oversampling has been applied.

## Distributions and relationships

`02_training_exploration.png` shows outcome counts, conditional tyre-life densities, compound-specific pit rates and race-progress interval rates. `02_training_correlations.png` shows numeric associations, including the target, while excluding IDs. These are same-row descriptive relationships, not fitted-model performance or causal explanations.

The largest absolute Pearson associations with `PitNextLap` are TyreLife (0.2721), LapNumber (0.2660), Stint (0.1973), RaceProgress (0.1843) and Cumulative_Degradation (0.1696). These are moderate marginal relationships; they do not establish that the fields were available at the prediction boundary, that their effects are monotonic, or that a model will generalize. Signed Pearson and rank correlations are retained in `training_target_correlations.csv`.

Grouped target rates are retained for Driver, Compound, Race, Year and PitStop, with counts. High-cardinality or sparse categories can show unstable rates by chance. Do not encode these full-training target averages outside a model-training fold or select categories using assessment outcomes. No hypothesis-test significance or multiple-comparison claim is made.

## Synthetic grain and dependence audit

Training contains **851 Driver values**, **5 Compound values**, **26 Race values**, and **4 Year values (2022–2025)**. A single Year–Race combination contains as many as **774 distinct Driver values**. Those combinations cannot be treated as a verified real F1 starting grid. Source `Year` values do not by themselves establish that sorting synthetic IDs or rows reconstructs a real time series.

There are no repeated `(Year, Race, Driver, LapNumber)` groups in training. Combined with the synthetic context and high driver cardinality, this cautions against building next-row lags or a purported continuous lap history. It does not prove independence of the generative process. Save `race_year_context.csv` as measured evidence; do not claim a prospective real-event holdout.

The current primary estimand remains independent synthetic competition rows from a similar distribution. Sample froze exact-feature-group partitions rather than claiming race-disjoint or chronological validation. A separate race/year stress test could address a different generalization question, but must be designed before assessment opens.

## Range and anomaly checks

Training has zero rows flagged by these initial rules: LapNumber below 1; negative TyreLife; Position outside 1–22; nonpositive lap time; RaceProgress outside [0,1]; Stint below 1; and nonbinary PitStop. These rules are screening heuristics, not an exhaustive guarantee of physically realistic data. For example, valid ranges cannot resolve synthetic identity semantics or whether a derived field uses future information.

The full labeled source has no exact duplicate complete feature vectors and no conflicting labels for identical complete vectors under Sample's canonical grouping. After Modify drops fields, audit newly identical predictor vectors before fitting; the original guarantee does not automatically extend to a reduced representation.

## Prediction boundary and leakage register

The proposed boundary is **the end of the supplied current lap**, with a target for the next lap. This is an explicit modeling assumption for static competition rows, not verified live telemetry availability.

- `id`: metadata; always exclude from predictors and inferred chronology.
- `PitNextLap`: target; never an input.
- `PitStop`: timing/meaning not independently resolved from the selected source description. Exclude from the initial conservative model until its relation to the prediction boundary is justified.
- Driver/Race/Year: synthetic contextual descriptors, not proof of real identity or event grouping. Decide encoding and generalization claims explicitly.
- Compound/LapNumber/Stint/TyreLife/Position: candidate current-state fields under the stated boundary; require documented assumptions, range handling and no future reconstruction.
- `LapTime (s)`: observable only after current-lap completion under the proposed boundary; do not describe this as a before-current-lap input.
- `LapTime_Delta`, `Cumulative_Degradation`, `Position_Change`: derivations/reference points are unresolved. Correlation cannot certify timing. Hold them out of the initial conservative whitelist pending a defensible derivation review.
- `RaceProgress`: treat as a supplied current-state synthetic value, not a license to infer actual future race length without qualification.
- `Normalized_TyreLife`: absent from the uploaded schema, consistent with the competition description that it was removed because prediction would be trivial. Do not reconstruct it from external future-label information.

The original dataset link could not be resolved during research. That leaves derivation timing unresolved; no invented source dictionary is used. Conservative exclusions limit claims and may reduce leaderboard performance, which is acceptable for a principled methodology project.

## Handoff to Modify

Define a predictor/availability contract, retain natural target prevalence, fit numeric/categorical preprocessing within training folds, handle unseen categories, and add only current-row deterministic transformations with explicit assumptions. Check reduced-whitelist duplicate overlap and freeze any design changes before fitting or assessment access. No model, tuned threshold, feature importance or test score has been produced in Explore.

Sources: [selected competition data description](https://www.kaggle.com/competitions/playground-series-s6e5/data) for the task/synthetic-data context and [SAS SEMMA overview](https://support.sas.com/documentation/cdl/en/emgsj/62040/HTML/default/a003307712.htm) for the methodology. All numeric findings above are computed from the uploaded snapshot's frozen training partition, not copied from external notebooks.
