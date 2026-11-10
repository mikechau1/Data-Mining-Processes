# Sample — F1 next-lap pit prediction

**Status:** completed on the user-supplied competition CSVs. The final partition contract is version 2; the original split and contract remain preserved under `artifacts/sample/revisions/full_feature_grouping_v1/`.

## Question and intended use

Estimate `PitNextLap=1` for a supplied synthetic competition row using an explicit end-of-current-lap prediction boundary. This is not prediction of an optimal pit lap, pit duration, tyre choice, race-time benefit or causal intervention. SEMMA's Sample, Explore, Modify, Model and Assess stages are followed; local scoring is an additional assignment deliverable. [SAS SEMMA overview](https://support.sas.com/documentation/cdl/en/emgsj/62040/HTML/default/a003307712.htm).

## Source and provenance

Selected source: [Kaggle Playground Series S6E5, Predicting F1 Pit Stops](https://www.kaggle.com/competitions/playground-series-s6e5/data). Kaggle describes the data as synthetic and inspired by an F1 strategy dataset. User-provided files in `data/raw/` contain 439,140 labeled rows, 188,165 unlabeled competition-test rows and 188,165 matching sample-submission IDs. SHA-256 fingerprints and structural profiles are in `artifacts/sample/`. The local files are not independently authenticated against Kaggle; provenance is the selected competition and user-provided snapshot.

The initial unauthenticated download returned HTTP 401. The user supplied the selected CSVs afterward; no credentials were read or shared. Competition access and redistribution rules should be checked before public release.

## Validation and target

IDs are nonmissing and unique within each file; labeled and scoring IDs are disjoint; train and test predictors agree; the target contains both classes and only 0/1; and sample-submission IDs and order match competition test. `Normalized_TyreLife` is absent, consistent with the competition description that it was removed because it made prediction trivial.

The target is `PitNextLap`. The unit is one provided synthetic row, not a verified real driver–race–lap event. The estimand is ranking rows from a similar synthetic generation distribution. The Kaggle test file is unlabeled and is not used for local assessment metrics.

## Frozen partition protocol

The final protocol uses shuffled, target-stratified, five-fold `StratifiedGroupKFold` (seed 42): fold 0 assessment, fold 1 validation and folds 2–4 training. Rows are grouped by a vectorized row hash of the **seven final modeling features**: `Compound`, `LapNumber`, `Stint`, `TyreLife`, `Position`, `RaceProgress` and `LapTime (s)`. Hashing uses the pinned pandas version recorded in the contract. This keeps identical predictor representations together even if excluded source fields differ.

The final split is 263,484 training, 87,828 validation and 87,828 assessment rows. Training has 52,429 positive rows (19.898%). Natural prevalence is retained, with no downsampling or oversampling. A constant model would reach about 80.1% accuracy while identifying no pit events, motivating ROC-AUC and average precision as ranking metrics, alongside log loss, Brier score and calibration.

## Why the split changed

The original grouping used the complete observed feature vector. Once Modify defined a reduced modeling whitelist, an exact duplicate audit found **995 identical approved-feature groups crossing partitions**. Two rows could differ on excluded fields yet be identical inputs to the model. Before fitting any model or opening assessment outcome metrics, the protocol was versioned and the data repartitioned using the final whitelist. In v2, 1,757 exact groups occur within partitions and zero cross partition boundaries. All v1 contracts, manifests and split CSVs are retained in the revision folder; training-only Explore was rerun on v2.

## Reproducibility and limitations

The official source snapshot hashes, partition manifest, sampling contract, counts and versions are saved in `artifacts/sample/`. `src/sample_data.py` checks the source and output hashes and refuses silent drift. The notebook and five synthetic-fixture sampling tests executed locally. Fixtures test mechanics only; they are not F1 data. Student verification, clean Colab execution and genuine Claude/GPT-5 critique rounds remain pending.

Exact feature grouping guards against exact duplicates only. It does not establish independent rows, block near-duplicates or identify latent synthetic event dependence. The dataset does not verify real event chronology. These limitations constrain the estimand and generalization claims.
