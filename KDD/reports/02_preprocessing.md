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
