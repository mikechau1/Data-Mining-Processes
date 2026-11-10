# Modify — feature and transformation contract

**Status:** completed before model fitting. The original full-column split was revised after a post-whitelist duplicate audit; its source artifacts are preserved under `artifacts/sample/revisions/full_feature_grouping_v1/`.

## Prediction question and boundary

Estimate `PitNextLap` at the end of the supplied current lap. This is a modeling assumption for static synthetic rows, not a verified live-telemetry timing guarantee. The analysis does not predict optimal strategy, pit duration, race result or causal benefit.

## Frozen feature contract

| Input | Treatment | Rationale |
|---|---|---|
| `Compound` | Categorical, most-frequent imputation then one-hot | Current tyre state under the stated boundary |
| `LapNumber` | Numeric, median imputation then standardization | Supplied current-lap context |
| `Stint` | Numeric, median imputation then standardization | Supplied current stint count |
| `TyreLife` | Numeric, median imputation then standardization | Supplied current tyre-life value |
| `Position` | Numeric, median imputation then standardization | Supplied current position |
| `RaceProgress` | Numeric, median imputation then standardization | Supplied synthetic current-state value |
| `LapTime (s)` | Numeric, median imputation then standardization | Allowed only under end-of-current-lap prediction boundary |

`id` is metadata. `PitNextLap` is the label. `PitStop` is excluded because its timing and meaning are unresolved. `LapTime_Delta`, `Cumulative_Degradation` and `Position_Change` are excluded because their derivation and reference time are undocumented. `Driver`, `Race` and `Year` are excluded because the synthetic values do not prove real identity, event membership or chronology. The excluded list is stored in `artifacts/modify/feature_contract.json`.

## Partition correction before fitting

The first duplicate audit found **995 exact predictor groups crossing** the initial partitions after the excluded fields were removed. That showed that grouping on the full source vector did not protect the final model representation: two rows could differ only in an excluded column yet have identical model inputs. No classifier had been trained and no assessment outcome metrics had been computed at that point.

The protocol was versioned and rebuilt with `StratifiedGroupKFold`, grouping by a vectorized row hash of the seven approved features. The old contract, manifest and split files remain preserved in the v1 revision folder. In the revised split, **1,757 duplicate groups** are contained within partitions and **zero** exact approved-feature groups cross partitions. Hashing uses the pinned pandas runtime recorded in the source contract. The revised sizes are 263,484 train, 87,828 validation and 87,828 assessment rows.

Because the partitions changed, the training-only Explore notebook and Sample/Explore verifications were regenerated. Assessment labels were not examined for model tuning or feature selection.

## Preprocessing safeguards

The numeric median imputer and standard scaler, and categorical mode imputer and one-hot encoder (`handle_unknown='ignore'`), are packaged in a scikit-learn `Pipeline`/`ColumnTransformer`. Each is fitted only on its training fold. There are no missing training values in this snapshot, but the pipeline supports missing numeric or categorical values at inference. Natural prevalence is retained; the primary run uses no oversampling or class weights.

## Limitations and handoff

Feature timing is based on the stated end-of-current-lap assumption, not a source-level telemetry dictionary. The competition data is synthetic. Exact duplicate grouping does not address latent generator dependence, near-duplicates, or shifts in a real racing environment. The frozen contract and revised split were handed to Model before fitting.
