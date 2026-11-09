# Sample — F1 next-lap pit prediction

Date: 2026-11-09. Status: uploaded competition files validated and actual labeled partitions frozen. Source hashes, schema profiles and manifests are saved. No predictive model has been trained. Student, Colab and genuine external review remain pending; synthetic fixture tests remain separate from actual data analysis.

## Question and intended use

Estimate the probability of `PitNextLap=1` for a supplied synthetic F1 competition row using only features available at the declared prediction boundary. The intended demonstration is an analyst reviewing a lap's pit likelihood. Predicting a recorded pit decision is not estimating the optimal pit lap, pit duration, tyre choice, race-time benefit or a causal intervention.

The project follows SAS's Sample, Explore, Modify, Model and Assess sequence. A scoring demonstration is an additional assignment delivery step after assessment. [SAS methodology reference](https://support.sas.com/documentation/cdl/en/emgsj/62040/HTML/default/a003307712.htm).

## Source and access

Selected source: [Kaggle Playground Series S6E5, Predicting F1 Pit Stops](https://www.kaggle.com/competitions/playground-series-s6e5/data). The official description identifies `train.csv` with target `PitNextLap`, unlabeled `test.csv`, and `sample_submission.csv`. It describes synthetic data inspired by an F1 strategy dataset and says `Normalized_TyreLife` was deliberately removed because it makes prediction trivial. The data page lists CC BY 4.0; competition access/redistribution conditions still need checking against the downloaded snapshot and applicable rules.

The initial public download returned HTTP 401; that response remains historical acquisition evidence. The user subsequently supplied the three CSVs in `SEMMA/data/raw/`. They passed structural validation, with source fingerprints recorded in `artifacts/sample/sampling_contract.json`. The actual snapshot has 439,140 labeled rows, 188,165 unlabeled scoring rows and 188,165 matching sample-submission IDs. The code does not independently authenticate a local file against Kaggle; source provenance relies on the user-supplied selected competition files and recorded hashes. No credentials were read or shared. [Kaggle API documentation](https://www.kaggle.com/docs/api).

Do not substitute a different F1 dataset, a public submission file, a generated example or another participant's model predictions for the selected competition data. Such substitutions would change the project and invalidate source claims.

## Population, unit and sampling objectives

The primary population is the competition's synthetic data-generating distribution. The operational unit is one provided synthetic row representing an F1 lap situation. This is not yet a verified real driver-race-lap event. The actual schema has 14 candidate predictors, plus ID and target. Year values cover 2022?2025; synthetic identity fields do not establish real event chronology. The Explore audit documents their cardinality and unresolved feature timing.

Use all valid labeled rows rather than discarding rare pit observations to balance classes. The full 439,140 labeled rows are partitioned; no majority-class downsampling is applied. If later prototyping needs a smaller training sample, create and document it from training only; do not reduce or rebalance assessment data to improve scores.

## Input validation before partitioning

`src/sample_data.py` checks that all three official files exist and are nonempty; IDs are present, unique within each file, and disjoint between labeled/unlabeled sets; training has both binary target classes with no missing labels; competition test has no target; predictor schemas agree; and sample-submission IDs/order match competition test exactly.

Unexpected `Normalized_TyreLife` is a hard stop for snapshot inspection. Other feature names are inventoried but are not automatically approved for modeling. In particular, the timing/meaning of any pit-status field must be checked before it enters the predictor whitelist. Do not infer feature availability just because a column predicts the target well.

Source SHA256 hashes and profiles were saved after successful actual validation. All three files have unique nonmissing IDs, labeled/scoring IDs are disjoint, train/test feature schemas agree, labels contain only 0/1, and sample-submission IDs/order match the scoring file. `Normalized_TyreLife` is absent. There are no exact complete-feature duplicate groups or conflicting-label groups in the labeled source.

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

## Actual frozen outputs and current status

The saved partitions contain **263,484 training rows**, **87,828 validation rows**, and **87,828 labeled assessment rows**. All 439,140 labeled rows are assigned exactly once. Training has **52,429 pit rows (19.898%)**. Assessment prevalence/performance has not been explored. The sampling contract fingerprints source files, partition manifest, generated data and profiles. Identical reruns reuse verified outputs; changed source/protocol/output fingerprints fail.

`artifacts/sample/partition_manifest.csv` contains ID, split and feature-group hash. `data/processed/` contains split-specific rows and remains ignored by Git. The separate unlabeled competition test is unchanged and is not used for local assessment metrics. No resampling, imputation, model fitting or threshold tuning occurred.

Five synthetic behavioral tests passed before acquisition; the actual source audit and split freeze now supply additional real-data evidence. The initial pre-upload report is preserved under `reports/revisions/`; this update is source-driven revision, not a claimed Claude/GPT-5 critique round.

Continue with training-only Explore and the prediction-boundary review. Student manual verification, clean Colab execution and two genuine external critique/revision rounds remain pending.
