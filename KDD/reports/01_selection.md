# 1. Selection

## Objective and source

Discover interpretable NBA statistical playing-style groups for historical comparison. The analysis unit is one retained player-season. Select the [NBA Players stats since 1950 Kaggle dataset](https://www.kaggle.com/datasets/drgilermo/nba-players-stats), uploaded under `drgilermo`, rather than the game-level dataset used in CRISP-DM.

The downloaded archive contains `Seasons_Stats.csv`, `Players.csv`, and `player_data.csv`. The season table has 24,691 rows; 24,624 have nonmissing year and player values. There are 67 separator or missing-identity rows, and observed season-ending years run from 1950 through 2017. These are measured properties of the downloaded snapshot, not a claim that the data includes current NBA seasons.

## Relevant data

Use season-level playing time, shot attempts, rebounds, assists, steals, blocks and turnovers. Inventory biography files, but exclude them from the main clustering workflow: name-only biography joins can introduce identity errors, and physical measurements are outside the chosen performance-style definition.

The audit finds 2,112 repeated year/name groups, 2,123 `TOT` rows, and 27 groups with differing ages across the entire source period. These are audit signals, not counts of errors: team stints and aggregate season totals intentionally overlap, while same-name players can be distinct people. `blanl` and `blank2` are entirely empty columns.

## Population decision

Restrict the main cohort to season-ending years 1980–2017, so the selected feature set includes three-point attempts and a common collection of modern box-score fields. This cutoff is an analysis choice, supported by the availability audit, rather than a statement that playing conditions were identical over those seasons. Require at least 500 minutes, 20 games, and positive field-goal attempts after reconciliation. Evaluate 250- and 1,000-minute alternatives later.

## Outputs and limits

`artifacts/selection/` contains file hashes, row/column counts, column profiles, season coverage, season-level missingness, numeric summaries and repeated-key diagnostics. The raw archive and CSVs stay excluded from Git. Redistribution terms have not been independently verified. The initial plan was saved before feature preparation; the source SHA-256 values identify the actual snapshot used.

No supervised target exists. Recorded position is reserved for interpretation after clustering. The project does not predict future performance or infer career-level identity from a name.
