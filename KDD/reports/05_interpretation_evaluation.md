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
