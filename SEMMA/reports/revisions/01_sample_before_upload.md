# Sample — F1 next-lap pit prediction

Date: 2026-11-09. Status: methodology draft and executable sampling pipeline prepared. Actual competition files have not been acquired. No row counts, class rates, frozen partitions, models or measured F1 results are claimed. Synthetic unit-test fixtures validate code mechanics only.

## Question and intended use

Estimate the probability of `PitNextLap=1` for a supplied synthetic F1 competition row using only features available at the declared prediction boundary. The intended demonstration is an analyst reviewing a lap's pit likelihood. Predicting a recorded pit decision is not estimating the optimal pit lap, pit duration, tyre choice, race-time benefit or a causal intervention.

The project follows SAS's Sample, Explore, Modify, Model and Assess sequence. A scoring demonstration is an additional assignment delivery step after assessment. [SAS methodology reference](https://support.sas.com/documentation/cdl/en/emgsj/62040/HTML/default/a003307712.htm).

## Source and access

Selected source: [Kaggle Playground Series S6E5, Predicting F1 Pit Stops](https://www.kaggle.com/competitions/playground-series-s6e5/data). The official description identifies `train.csv` with target `PitNextLap`, unlabeled `test.csv`, and `sample_submission.csv`. It describes synthetic data inspired by an F1 strategy dataset and says `Normalized_TyreLife` was deliberately removed because it makes prediction trivial. The data page lists CC BY 4.0; competition access/redistribution conditions still need checking against the downloaded snapshot and applicable rules.

The public download attempt returned HTTP 401 with `Unauthenticated`; its response is retained as acquisition evidence. No account token was used. Use the official competition download after signing in and satisfying any required access/rules steps, then place the three official CSVs in `SEMMA/data/raw/`. Do not paste credentials into notebooks or chat. [Kaggle API documentation](https://www.kaggle.com/docs/api).

Do not substitute a different F1 dataset, a public submission file, a generated example or another participant's model predictions for the selected competition data. Such substitutions would change the project and invalidate source claims.

## Population, unit and sampling objectives

The primary population is the competition's synthetic data-generating distribution. The operational unit is one provided synthetic row representing an F1 lap situation. This is not yet a verified real driver-race-lap event. Actual schema, event identity, years, duplicates and feature timing need direct inspection before real-race claims are possible.

Use all valid labeled rows rather than discarding rare pit observations to balance classes. The data volume and CPU requirements will be measured after acquisition. If later prototyping needs a smaller training sample, create and document it from training only; do not reduce or rebalance assessment data to improve scores.

## Input validation before partitioning

`src/sample_data.py` checks that all three official files exist and are nonempty; IDs are present, unique within each file, and disjoint between labeled/unlabeled sets; training has both binary target classes with no missing labels; competition test has no target; predictor schemas agree; and sample-submission IDs/order match competition test exactly.

Unexpected `Normalized_TyreLife` is a hard stop for snapshot inspection. Other feature names are inventoried but are not automatically approved for modeling. In particular, the timing/meaning of any pit-status field must be checked before it enters the predictor whitelist. Do not infer feature availability just because a column predicts the target well.

Source SHA256 hashes, inferred dtypes, missingness and cardinality will be saved only after actual validation. The current lack of source files is not a zero-row dataset or a successful audit.

## Reproducible partition protocol

The initial design uses five shuffled, target-stratified, feature-group-disjoint folds (seed 42). Fold 0 becomes the sealed internal assessment set, fold 1 becomes validation, and folds 2–4 become training, approximately 20%/20%/60%. Group constraints mean exact percentages and perfect class balance are not guaranteed.

Group by SHA256 of the canonical complete observed feature vector, excluding `id` and `PitNextLap`. This keeps rows with identical observed predictors in the same partition even if they have different IDs or conflicting labels. Conflicting-label groups are counted and retained together, rather than arbitrarily selecting the most convenient label. This protects against exact feature duplicates; it does not protect against all near duplicates or latent race/event dependence.

After Modify selects a smaller predictor whitelist, check whether dropping fields creates newly identical vectors across partitions. If that overlap materially compromises the intended evaluation, document a revised grouping protocol before fitting any model or opening assessment. Do not claim the initial full-vector grouping solves every later representation's duplicate risk.

The protocol is appropriate for the stated same-distribution synthetic-row estimand, subject to direct data review. It is not a chronological validation claim. If files provide verifiable real event identities or expose temporal dependence, record a revised design before model fitting; a race/year or future-period holdout may be needed for a separate generalization question. Never invent chronology by sorting synthetic IDs or assuming adjacent rows are adjacent laps.

Use `StratifiedGroupKFold` to approximate class balance subject to group integrity. Save the exact IDs, group hashes, source fingerprints, split row counts, versions and output hashes. Reruns must match the original source/protocol/output fingerprints. Changes require preserving the old experiment and explicitly versioning a new one. [scikit-learn reference](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.StratifiedGroupKFold.html).

The Kaggle `test.csv` is **unlabeled scoring data**, not the internal assessment set. Do not report accuracy/AUC on it without actual withheld labels or claim leaderboard results without a real submission response. Its IDs are metadata, never predictors. External submission is not needed to validate the locally reserved labeled assessment.

## Target and learning safeguards

Stratification uses labels only to construct the split. Training target prevalence is then reported; assessment labels are sealed against exploratory feature selection. All target-conditioned EDA is training-only. No imputer, scaler, category encoder, class weight, resampling method or classifier is fitted at Sample.

Competition ROC-AUC will be the primary ranking metric; average precision, log loss, Brier score and calibration will complement it. We will measure actual imbalance before deciding on weights. Plain accuracy cannot establish success. Any class balancing belongs inside training folds, and any operational threshold must be selected from validation, never assessment. Class weighting can change probability calibration and is not automatically required.

Proposed academic technical target for later review: exceed a constant-prior baseline on held-out ROC-AUC by at least 0.05 and provide a positive paired uncertainty interval, while reporting probability errors honestly. This is a design proposal, not an instructor requirement or a measured result. It must be frozen before modeling and revised only with an explicit rationale before assessment opens.

## Expected outputs and current status

On actual official files, the pipeline will write a sampling contract, partition manifest, column profiles and split-specific CSVs. Raw/processed rows remain ignored by Git. Assessment is reserved for Assess; official unlabeled test is reserved for scoring.

Completed now: source research, access attempt, scope/protocol draft, source validator, group-aware partition code and synthetic behavioral tests. Pending: official files, actual audit, split freeze, training prevalence and data-informed review of the sampling assumptions. The notebook explicitly prints a data-access status and skips real sampling if files are absent; it never fabricates results.

Student manual verification, clean Colab execution and two genuine Claude/GPT-5 critique/revision rounds remain pending. The expert persona is a prompting device; actual reviewer identities and responses must be preserved.
