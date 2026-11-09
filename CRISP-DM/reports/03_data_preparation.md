# Phase 3 — Data Preparation

Date: 2026-11-09. Status: feature construction and local behavioral tests executed; student verification, genuine Claude/GPT-5 critiques and clean Colab execution remain pending. This phase fits no predictive model and reports no held-out performance.

## 3.1 Select data

Use `games.csv` from the Phase 2 fingerprinted snapshot and the frozen game-ID manifests. Retain the 22,738 regular-season games defined by the existing exclusion protocol. Training has 20,457 rows, validation 1,051 and test 1,230. No partitions were reselected after feature construction.

The feature builder validates the source hash before loading. The exact partition-manifest hashes and raw-game checksum are recorded in `artifacts/phase03/feature_contract.json`. Original source rows stay unchanged. Current-game scores define labels and future historical updates only; they are excluded from the model input contract.

The separate schedule includes all unique regular-season games through season 2021, including 29 quarantined games. Before using those dates for rest calculations, the pipeline checks that date, season and both teams agree across duplicate copies. Disagreeing schedule metadata is a hard failure. Quarantined box-score values and outcomes do not enter performance histories.

## 3.2 Clean data

Apply the Phase 2 game-ID normalization, game-type scope, score completeness and duplicate quarantine rules. Explicitly cast season, scores, and binary outcomes; parse dates; preserve IDs as strings. Retained IDs must match the split manifests exactly, including dates and seasons. Missing data never becomes a zero score.

Histories reset each season to avoid assuming roster continuity. They contain only retained regular-season results, not preseason or postseason games. This deliberately sacrifices early-season information. A later sensitivity study may assess cross-season priors using training/validation data only, without changing the protected test boundary.

Keep valid extreme game results: no outcome-driven trimming, outlier removal, or full-dataset percentile capping is applied. Rest is capped at 14 full days as a fixed modeling design choice to limit long-gap influence; this threshold was not estimated from held-out outcomes. A back-to-back indicator distinguishes zero full rest days. Season-start rest is unknown, not zero.

Missing-history rules:

- Empty win history receives a fixed 0.5 rate, a neutral design prior that uses no labels from any period.
- Unknown scoring-history differences and season-start rest remain missing (`None`, serialized as blank CSV fields).
- Each side has an explicit no-history flag and prior-history count, so missing early-season form is distinguishable.
- Fold-local numeric imputation and scaling will be fitted inside the Phase 4 estimator pipeline. Do not compute those statistics on the prepared full dataset or fit once before cross-validation.

## 3.3 Construct data

For each team and season, replay game dates in increasing order. First construct features for every eligible game on date D using only dates earlier than D. Then update team result histories and the full schedule history for D. Thus same-day order cannot supply newly completed results to another prediction on D. No tipoff timestamps are available; the deliberately conservative boundary is the prior calendar date.

### Feature dictionary (19 predictors)

For each window W in {5, 10}, the following four predictors are home minus away differences over each team's last at most W retained games in the current season (8 total):

- `win_rate_diff_W`: mean win indicator difference; missing side uses the fixed 0.5 prior.
- `points_for_diff_W`: mean points-scored difference; missing if either side has no history.
- `points_against_diff_W`: mean points-allowed difference; missing if either side has no history.
- `margin_diff_W`: mean (points scored minus points allowed) difference; missing if either side has no history.

`season_win_rate_diff` compares all prior retained games in the current season, using 0.5 for an empty side (1 predictor).

For each side in {home, away}, the following five predictors describe context (10 total):

- `SIDE_history_count_10`: number of retained historical games, capped at 10, in games.
- `SIDE_no_history`: 1 if no retained result exists this season; otherwise 0.
- `SIDE_rest_days_capped14`: max 14 full days between scheduled games, calculated as calendar-date difference minus 1; missing at the first scheduled game of a season.
- `SIDE_back_to_back`: 1 if the previous scheduled game was yesterday, else 0. The accompanying missing-rest value distinguishes season starts.
- `SIDE_history_gap_count`: prior scheduled games minus retained prior results, in games. This flags incompleteness from quarantine rather than pretending observed form covers every game.

The exact whitelist is in `feature_contract.json`. Game ID, date, season, team IDs, target, and source-date provenance columns are metadata, never predictors. No numeric team-ID encoding or target encoding is used. Five- and ten-game windows are initial domain choices; no evidence of superior performance is claimed.

### Examples independently checked by tests

After A beats B 110–100, the next A-vs-B game's historical points-for difference is 10 and margin difference is 20: A's margin is +10 and B's is -10. A game two calendar dates later has one full day of rest. A missing intervening result still counts in the schedule for rest, and raises the history-gap count by one. These are synthetic hand-check fixtures, not claimed NBA observations.

## 3.4 Integrate data

Integrate each game's home and away season histories through explicit `(season, team ID)` keys. Integrate schedule provenance separately from result provenance. Avoid joining player box scores, standings, current team staff metadata or roster data: those add granularity and historical-availability risks without being needed for the first model.

Each output row records the latest contributing retained-result date and scheduled-game date for both sides. All nonempty source dates must precede the prediction date. Quarantined games never supply a result observation, but their consistent schedule metadata can supply rest context.

Sequential validation/test replay follows the Phase 1 protocol: earlier held-out-date results may update subsequent historical inputs after availability, while model parameters and preprocessing remain frozen. This evaluates a daily updating service, rather than predictions for an entire season made on its first day. Rolling aggregates must not be replaced by full-season summaries.

## 3.5 Format data

Write one row per eligible game to `data/processed/train_features.csv`, `validation_features.csv`, and `test_features.csv`, preserving chronological manifest order. These derivative datasets stay excluded from Git until redistribution terms are confirmed; the repository stores the complete regeneration code, data contract, hashes and audit summaries.

CSV blank fields mean missing numeric values. Phase 4 must select predictors using the explicit whitelist, convert those columns to numeric, convert blanks to missing values, and fit all learned preprocessing on eligible training folds. Labels are 1 for home wins, 0 otherwise. Do not use a broad 'all numeric columns' selector, which would include labels and identifiers.

## Verification and acceptance

The run produced 22,738 rows and 19 features. Exact partition membership, date/season agreement, finite nonmissing numeric values, retained-ID uniqueness, and prior-date provenance assertions passed. No fitted imputer, scaler or feature selection exists yet.

Four behavioral tests pass: independently computed histories and season reset; current/future outcome mutation invariance and prefix invariance; same-day input-order isolation; and quarantined-game rest/gap behavior. Mutation tests also confirm an earlier result affects a later feature, so the pipeline is not simply returning constant values.

These checks support temporal validity but cannot rule out retrospective source corrections or all source inaccuracies. Staff/venue changes, true availability timestamps, neutral-site contexts and unobserved injuries are still limitations. A real prospective service would need ingestion timestamps and current data.

Handoff to Phase 4: use the frozen partitions and feature contract; fit an imputer/scaler in each chronological training fold; compare a training-frequency baseline, logistic regression and a tree candidate; choose hyperparameters without final-test inspection. Save preprocessing together with the model. Required student hand verification and two genuine external critique rounds remain pending.
