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
