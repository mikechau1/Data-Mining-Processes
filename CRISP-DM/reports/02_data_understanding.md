# Phase 2 — Data Understanding

Date: 2026-11-09. Status: local source audit executed; student manual verification, clean Colab run, and actual Claude/GPT-5 critique cycles pending. No model has been trained. Reproduce the audit with `python CRISP-DM/src/audit_data.py` from the repository root.

## 2.1 Collect initial data

Downloaded the selected [Nathan Lauga NBA Games dataset](https://www.kaggle.com/datasets/nathanlauga/nba-games) through Kaggle's public dataset download endpoint. The archive contains all five advertised CSV files. Preserve the archive fingerprint and per-file checksums in `artifacts/phase02/summary.json` and `file_manifest.csv`. The retrieval date is 2026-11-09; this does not mean games are current to that date. A Kaggle version number and redistribution license have not been independently verified, so the archive hash identifies the actual snapshot and raw data stays excluded from Git.

Collection succeeded without an account credential. CSVs are read as strings initially to preserve semantics; numeric parseability is profiled separately. Game IDs in the source have lost leading zeros and are normalized with left padding to ten digits. The archived source is preserved unchanged.

## 2.2 Describe data

`games.csv` contains 26,651 rows and 21 columns, spanning 2003-10-05 through 2022-12-22 and season labels 2003–2022. Season labels denote starting years. This coverage is measured from the actual download, rather than inferred from the data-card headline.

`games_details.csv` contains player/game box scores, `players.csv` contains player/team/season records, `ranking.csv` contains dated standings, and `teams.csv` supplies team descriptions. Exact file sizes, row counts and column counts are recorded in `file_manifest.csv`. Missingness, cardinality, and numeric parseability for every column in every file are in `column_profiles.csv`. Numeric parseability does not imply a continuous variable: game/team/player identifiers are categorical keys.

The modeling grain is one game. Candidate identifying fields are `GAME_ID`, `GAME_DATE_EST`, `SEASON`, `HOME_TEAM_ID`, and `VISITOR_TEAM_ID`. `HOME_TEAM_WINS` is the binary outcome. `PTS_*`, shooting percentages, assists, and rebounds are same-game outcomes and must not enter same-game prediction features. `GAME_STATUS_TEXT` is `Final` throughout the snapshot; it is not a useful pregame predictor.

Game-type inference uses normalized prefixes: `001` preseason (1,774 rows), `002` regular season (23,273), `004` playoffs (1,591), and `005` play-in (13). This is an explicit domain convention, not a season-type field supplied by the CSV. An [NBA API project discussion](https://github.com/swar/nba_api/issues/220) documents the convention; an [official NBA game page](https://www.nba.com/game/bkn-vs-mil-0022100001) provides a spot check for a `00221` regular-season opener. This spot check is not exhaustive external verification of every row.

## 2.3 Explore data

### Freeze the evaluation boundary first

Structural coverage and integrity checks use the full snapshot. Target summaries and analytical plots use training games only. No final-test target rate, correlation, feature relationship, or model score has been inspected or reported. Full-file integrity checks necessarily read labels to verify their consistency with scores; this is distinct from using held-out outcomes to select predictors.

Frozen partitions are stored as explicit game-ID/date manifests:

- Train: season labels 2003–2019, 20,457 games, 2003-10-28 to 2020-08-14.
- Validation: season label 2020, 1,051 games after quarantine, 2020-12-22 to 2021-05-16.
- Final test: season label 2021, 1,230 games, 2021-10-19 to 2022-04-10.

The 2022 season is incomplete in this snapshot, so its 477 regular-season games are excluded from this experiment. No random split is used. The COVID-era validation season is atypical and loses 29 unique games to quarantine; expanding pre-validation temporal folds and a documented sensitivity analysis will be important during modeling. Do not move boundaries after seeing test performance.

### Training observations

Training has 12,124 home wins in 20,457 games, a home-win rate of 59.27%. An always-home classifier is therefore a stronger accuracy reference than a balanced coin guess. The probability baseline will use the training frequency, not an asserted 100% chance of home victory. This is a training observation, not test accuracy or evidence that home designation causes victory.

`training_descriptive_statistics.csv` summarizes scores, shooting percentages and rebounds; `training_target_by_season.csv` describes the home-win rate by season. Notebook plots visualize training outcome balance and seasonal variation. Same-game score summaries describe the source; they are not proposed predictors. Their predictive role is restricted to strictly lagged historical aggregates built in Phase 3.

Hypotheses for later testing: recent team strength may add signal beyond home designation; recent scoring and defensive performance may help; rest differences may matter. None is established by this audit. Bivariate exploration of these hypotheses requires the lagged feature pipeline and must remain within training data.

## 2.4 Verify data quality

- 26,622 distinct game IDs appear in 26,651 rows. There are 29 duplicate ID groups, each with two differing rows, all in season 2020. `duplicate_conflicts.csv` names the fields that differ. These are conflicting records, not harmless exact duplicates.
- Conservative protocol: quarantine both rows of each conflicting ID (58 raw regular-season rows, representing 29 games). Do not guess which box score is correct. Preserve a record for possible later external reconciliation.
- 99 rows lack final scores; all are preseason games in season 2003. They are already excluded by the regular-season scope. Do not convert these blanks to zero or treat their labels as validated results.
- For rows with scores, there are zero score/label disagreements or tied scores. There are zero invalid binary labels, same-team matchups, or disagreements between the redundant home/away team IDs.
- The exclusion accounting is disjoint: 3,378 non-regular rows, 58 conflicting duplicate rows, 477 partial-season regular rows, and 22,738 eligible rows sum to 26,651. Missing-score rows are counted diagnostically rather than subtracted a second time.
- Strict date parsing, unique retained IDs, and chronological non-overlap checks pass in the executable audit. These checks do not establish that every value in every source table is factually correct.

Blank player statistics may represent non-participation, and blank historical metadata may reflect unavailable information. Missingness mechanisms cannot be classified as MCAR/MAR/MNAR from the CSV alone. Player box scores and standings are deferred from the initial model, so speculative imputation or many-to-many joins are unnecessary at this stage.

## Phase 1 assumption resolution and handoff

A1: identifiers exist but require normalization and duplicate quarantine; retained game IDs are unique. A2: score/label agreement passes for scored rows. A3: chronological partitions are feasible. A4: strictly pregame reconstruction remains to be implemented and tested in Phase 3. A5: coverage supports a complete 2021–22 final test, with partial 2022–23 excluded.

Phase 3 will construct regular-season team histories with prior-date cutoffs, keep all games on a date at the same information boundary, preserve partition membership, and define missing-history fallbacks. It must evaluate quarantined-game gaps and ensure training/inference transformations match. Standings, static roster tables, and player box scores are excluded initially to limit availability and join risks.

## Review and verification status

This is a locally computed Phase 2 draft, not an externally approved final report. Student hand checks should verify a normalized ID, a duplicate conflict, a scored label, an exclusion count, and the split boundaries. Use the critique protocol for two actual review/revision rounds, retaining original responses. Required publications and deployment are later deliverables.
