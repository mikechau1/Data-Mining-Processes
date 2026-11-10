# Explore — training-only F1 data understanding

**Status:** executed on the corrected v2 training partition after the representation-level split audit. The exploratory script loads 263,484 training rows; it does not load validation labels, assessment rows or competition scoring data.

## Structure, types and missingness

The uploaded labeled source contains an ID, 14 candidate predictors and `PitNextLap`. Three fields are text (`Driver`, `Compound`, `Race`); other features parse as numeric. IDs remain metadata. Numeric storage does not make a field continuous, causally meaningful or available before a prediction.

Final training has **zero missing values**, and all numeric candidate values are finite. No rows trigger the initial range screens: lap number below one, negative tyre life, position outside 1–22, nonpositive lap time, race progress outside [0,1], stint below one or nonbinary `PitStop`. These are limited checks, not proof of physical realism or complete data coverage. Saved profiles and quantiles are in `artifacts/explore/`.

## Target prevalence and distributions

Training contains 52,429 pit rows (19.898%) and 211,055 non-pit rows. An always-non-pit guess would have 80.102% accuracy while missing all pit events. Class prevalence therefore motivates precision–recall and probability metrics in addition to ROC-AUC; it does not automatically require rebalancing. No oversampling, class weighting or threshold tuning occurred during Explore.

The plot [`02_training_exploration.png`](../figures/02_training_exploration.png) shows target counts, tyre-life distributions conditional on target, compound-specific target rates and race-progress interval rates. It visualizes training data only.

## Numeric associations

| Field | Pearson correlation with target |
|---|---:|
| `TyreLife` | 0.2726 |
| `LapNumber` | 0.2663 |
| `Stint` | 0.1986 |
| `RaceProgress` | 0.1850 |
| `Cumulative_Degradation` | −0.1698 |

The [`correlation plot`](../figures/02_training_correlations.png) and full Pearson/Spearman table are saved. Associations are descriptive and do not certify feature timing, direction of cause or model generalization.

## Synthetic context and grain

Training has 849 distinct `Driver` values, five `Compound` values, 26 `Race` labels and four `Year` values (2022–2025). A Year–Race combination has as many as **760** distinct driver labels. This is not a verified real starting grid. There are no repeated `(Year, Race, Driver, LapNumber)` groups in training, but that does not prove row independence. Do not construct lag features by sorting IDs or assume adjacent rows are adjacent laps.

## Prediction availability register

The working boundary is end of supplied current lap, predicting the next lap. This is an assumption rather than verified live-system timing.

- `id`: always exclude as metadata and do not infer chronology.
- `PitNextLap`: target; never an input.
- `PitStop`: exclude until its meaning and prediction-time availability are documented.
- `LapTime_Delta`, `Cumulative_Degradation`, `Position_Change`: exclude until derivation/reference timing is documented.
- `Driver`, `Race`, `Year`: exclude because synthetic descriptors do not establish real identity or event chronology.
- `Compound`, `LapNumber`, `Stint`, `TyreLife`, `Position`, `RaceProgress`: candidate current state under the stated boundary.
- `LapTime (s)`: include only under end-of-lap timing, since it represents a completed current-lap measurement.
- `Normalized_TyreLife`: absent from supplied data; do not reconstruct it using target or future information.

## Handoff to Modify

The conservative seven-field whitelist was frozen in `artifacts/modify/feature_contract.json`. A second duplicate audit found no exact approved-feature groups crossing the revised partitions. Numeric and categorical preprocessing is fitted within training folds, and natural target prevalence is retained. Source timing remains uncertain, so results are explicitly confined to the synthetic competition estimand.
