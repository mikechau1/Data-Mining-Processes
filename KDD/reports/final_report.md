# NBA Player Archetype Discovery with KDD

Local case-study draft. External review and student verification remain pending.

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


---

# 2. Preprocessing

## Identity and trade reconciliation

Remove missing year/name records, strip Hall-of-Fame asterisks from display names, restrict the era, and check full statistical duplicates independently of the exported row index. Group records by season-ending year and normalized display name. Quarantine a group if age is missing or inconsistent, or the team is missing.

For a single unambiguous row, retain the row. For multiple rows, require exactly one `TOT` aggregate and distinct team values. Verify that aggregate games, minutes, and every selected count statistic equal the sums of the component stints. Keep the verified aggregate once. Quarantine conflicting aggregates or unsupported multi-stint groups instead of averaging percentages or double counting totals.

## Numeric and participation checks

Require finite, nonnegative games, minutes, age, and selected counts; reject three-point attempts greater than total field-goal attempts, games above 100, or minutes above 70 times games. These broad bounds screen implausible records, not every possible transcription error. Apply participation thresholds only after trade reconciliation. Do not fill unavailable statistics with zero.

## Observed exclusion accounting

The 24,691 original rows reconcile as: 67 missing-identity rows; 5,697 outside-era rows; zero exact duplicate statistical rows; 56 ambiguous-identity or aggregate-quarantine rows; 3,375 overlapping team-stint rows removed; zero additional invalid-numeric player-seasons; 4,167 player-seasons below participation criteria; and **11,329 eligible player-seasons**. The eligible cohort contains 1,914 distinct display names, which should not be interpreted as a verified count of unique people.

Counts are sequential and sum to the original row count. The quarantine includes every rejected group's rows and an explicit reason. Retained data must have a unique year/name key. Conservative quarantine loses some valid player-seasons; document that cost instead of presenting it as perfect identity resolution.

## Verification

Behavioral tests cover verified TOT handling, conflicting ages, inconsistent aggregate arithmetic, exact participation boundaries and negative totals. Processed data is reproducible from the local raw source and excluded from Git. Student inspection of representative source-to-output examples remains pending.


---

# 3. Transformation

## Statistical definition of style

Use nine features: field-goal attempts, free-throw attempts, offensive rebounds, defensive rebounds, assists, steals, blocks and turnovers per 36 minutes, plus three-point attempts divided by total field-goal attempts. For count X, the rate is `36 * X / MP`. Shot mix is `3PA / FGA`.

Rates reduce the dominance of total playing time. The feature set represents box-score activity and shot selection. It deliberately excludes names, teams, age, year, position, raw minutes, games, points, PER, win shares and VORP from model fitting. It does not measure off-ball movement, defensive coverage, screening quality, shot difficulty or team tactical systems. Per-minute rates are not adjusted for possessions, opponents or teammates.

## Clipping and era normalization

Clip each feature to the eligible cohort's 1st and 99th percentiles. Within each season, subtract the eligible-player mean of the clipped feature and divide by its population standard deviation. Use scale one for a constant feature, which then becomes zero after centering. Save all clipping limits and season means/scales in `artifacts/preparation/feature_contract.json`.

A value of +1 indicates activity one within-season standard deviation above the retained cohort's average after clipping. These are season-relative comparisons: equal feature values across eras do not imply equal raw production or modern tactical fit. Clipping limits are cohort-wide, so era effects are reduced rather than eliminated. Long-career players contribute multiple observations and therefore have more influence on the season-level discovery population.

## Validation and interpretation

Require finite transformed features and exact reconstruction from the saved contract. Save raw feature summaries and correlations to expose redundant dimensions; the chosen equal feature weights remain a modeling assumption. Rebounds and ball-activity dimensions can jointly influence the geometry. The bootstrap/refit check recomputes clipping and normalization to include preprocessing sensitivity.

PCA is used only to plot the nine-dimensional feature space in two dimensions. K-means uses all nine features. The first two components explain about 62.42% of variance; the display discards the rest and cannot establish clean separation.

This is retrospective exploratory discovery on the whole cohort. There is no predictive test set. Full-cohort normalization is consistent with this descriptive goal but does not support an untouched-test or unseen-season generalization claim.


---

# 4. Data mining

## Search protocol

Compare K-means with `k=3,...,8`, 20 initializations and random seed 42. Compare diagonal-covariance Gaussian mixtures over the same component counts with three initializations. Use the same deterministic 2,000-row sample for silhouette comparisons; compute Davies–Bouldin and Calinski–Harabasz scores on the whole eligible cohort. Check mixture convergence.

Select among K-means candidates with no cluster below 2% of the population. Choose the smallest k within 0.01 of the highest sampled silhouette. Save the protocol before candidate fitting, then retain all candidate metrics. Gaussian mixtures offer an alternative shape assumption; their BIC values can be compared with one another, not with K-means inertia. The compact K-means solution is the primary interpretable demonstration model, not an algorithm chosen through an untouched benchmark.

## Results

Within this tested range, **k=3** wins with silhouette **0.20887**, Davies–Bouldin **1.57682**, and Calinski–Harabasz **3773.40**. Group sizes are 4,506, 3,625 and 3,198. K-means silhouette declines as k rises to eight. Gaussian-mixture silhouettes are lower; mixture BIC decreases across the tested range, reaching its lowest tested value at eight components. This disagreement reflects differing objectives and does not establish that three is a uniquely true number of basketball roles.

The primary solution sits at the lower search boundary. Counts below three were excluded by the initial goal of a multi-archetype summary; the project does not claim to have ruled out two broader groups or a continuous representation. The 2% size and 0.01 simplicity criteria are design choices, not universal statistical standards.

## Reproducible outputs

Save the candidate leaderboard, search protocol, fitted model, source/model fingerprints, assignments, centroid distances, raw median profiles, normalized centroids, position/season composition and representative seasons. Cluster numbers are arbitrary identifiers. Only local artifacts produced by this project should be loaded through joblib.

![Centroids and PCA view](../figures/archetype_profiles.png)


---

# 5. Interpretation and evaluation

## Interpreting the measured centroids

Group 0, 4,506 player-seasons: **rebounding and interior activity**. Above-average offensive/defensive rebounding and blocks; below-average three-point attempt share and assists. The nearest centroid example is LaPhonso Ellis's 1993 season. This is a profile description, not a claim that every member is a center or an elite defender.

Group 1, 3,625 player-seasons: **perimeter shot mix and low turnovers**. Above-average three-point attempt share and below-average rebounding, blocks, free-throw attempts and turnovers. James Anderson's 2014 season is the nearest centroid example. The data does not justify calling all members elite shooters: shooting efficiency was not a clustering input.

Group 2, 3,198 player-seasons: **playmaking and ball activity**. Above-average assists, steals, field-goal attempts, free-throw attempts and turnovers; below-average rebounding and blocks. Mike Conley's 2015 season is the nearest centroid example. This does not imply that every member has the same offensive role.

Representatives are nearest to centroids, not handpicked famous players. Recorded positions are summarized only after model fitting and offer context rather than ground-truth labels. Cluster identities are arbitrary; the names above describe this saved fit.

## Stability and threshold sensitivity

For ten refits, sample 80% of display-name groups, recompute clipping and within-season normalization on the retained seasons, fit K-means with different seeds, and compare assignments on seasons belonging to omitted display names. Grouping conservatively prevents a shared display name from straddling the refit and comparison populations. It is not perfect person-level linkage.

Median adjusted Rand agreement is **0.96577**, with minimum **0.94069**. Repeating preprocessing and fitting with 250- and 1,000-minute eligibility thresholds yields ARI **0.97650** and **0.93013**, respectively, on shared player-seasons. ARI is invariant to arbitrary cluster-label permutations. These measurements support reproducibility of this coarse partition under the tested perturbations. They are not independent proof that the roles are correct; the full-cohort fit remains the reference.

## Separation and boundary cases

Silhouette 0.20887 indicates modest separation in the selected space. Approximately **11.36%** of player-seasons have a relative centroid-distance margin below 0.10, computed as `(second_distance - nearest_distance) / second_distance`. This is a descriptive boundary flag, not a calibrated membership probability or hypothesis test. Stable groups can still have overlapping basketball meaning.

## Practical use and limits

The local explorer lets a user choose a retained player-season, inspect its group and season-relative profile, and retrieve nearest historical seasons in all nine dimensions. Exclude every season sharing the query display name; return at most one season per other display name. Smaller Euclidean distance means closer under these feature definitions, not higher player quality. Different groups are allowed among nearest comparisons because hard cluster boundaries should not prevent inspection of hybrid styles.

The snapshot ends in 2017. Findings exclude low-participation seasons and ambiguous records, omit many basketball skills, use unequal exposure to long careers, and are sensitive to the selected feature geometry. No live scouting or modern roster decision is validated. Missing current seasons are a scope limit rather than a broken freshness guarantee.

## Delivery status

Code, artifacts and report drafts are prepared and locally executed. Automated checks and notebook execution are documented separately. Independent student verification, clean Colab execution, genuine external AI critique/revisions, source-license checks, browser/human usability and public repository/article/video publication remain pending until their evidence exists.
