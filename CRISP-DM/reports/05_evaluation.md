# Phase 5 — Evaluation

Date: 2026-11-09. Status: locked final-test evaluation executed locally. Student verification, clean Colab execution and genuine Claude/GPT-5 review/revision cycles remain pending. The model was neither retrained nor recalibrated using these results.

## 5.1 Evaluate results

### Frozen experiment and test integrity

Use the seven-leaf histogram boosting pipeline selected in Phase 4 and refitted on 21,508 pre-test games. The test contains 1,230 games from 2021-10-19 through 2022-04-10. Model, input, contract and manifest fingerprints are verified before prediction. IDs, dates, seasons and prior-date feature provenance must agree with the frozen manifests. The complete model binary remains unchanged after evaluation.

The baseline probability is 0.5901989957, calculated from all pre-test labels before testing. It remains constant throughout the test. The model uses daily replay: earlier test-date results may update subsequent historical team features, but the fitted estimator and preprocessing never update. This is not a forecast for an entire season made on opening day.

`evaluation_lock.json` records the original frozen inputs and first evaluation timestamp. `summary.json` fingerprints all result CSVs. Identical subsequent runs validate the input/result fingerprints and reuse the saved evaluation, rather than fitting or selecting another model. The modeling script now refuses to run after the test is opened. Saved Phase 4 notebook outputs describe the original pre-test experiment; do not use that notebook to tune against this test.

### Final-test performance

- Frozen model: log loss **0.650748**, Brier **0.228647**, ROC-AUC **0.672266**, accuracy **63.74%**.
- Pre-test frequency baseline: log loss **0.693674**, Brier **0.250216**, ROC-AUC **0.500000**, accuracy **54.39%**.
- Relative log-loss reduction: **6.19%**, exceeding the Phase 1 proposed 2% target.

The fixed 0.50 threshold yields 533 correctly predicted home wins and 251 correctly predicted away wins. There are 310 home-win predictions when the away team wins, and 136 away-win predictions when the home team wins. With home win as the positive class, precision is 63.23%, recall 79.67%, and F1 0.70503. Baseline F1 is 0.70458, illustrating why F1 alone is uninformative for this probability-focused objective.

### Prespecified uncertainty

The mean paired per-game loss improvement (baseline minus model) is **0.042926** natural-log units. Resampling entire ISO-calendar-week clusters with replacement, using 2,000 draws and seed 42, gives a percentile 95% interval of **[0.021611, 0.064485]**. There are 25 week clusters. Within each draw, both predictors use exactly the same sampled games, and the mean is weighted by the number of games in sampled weeks.

The interval is positive, satisfying the prespecified uncertainty criterion under this resampling design. It is not proof of universal superiority: 25 clusters is limited, adjacent weeks can remain dependent, and a one-season sample cannot establish performance in other eras. This interval describes this fixed-model historical experiment and does not incorporate uncertainty from every possible model-selection process or future dataset shift.

### Calibration and practical meaning

The weighted absolute gap across 10 fixed equal-width probability bins is approximately **0.0521** (5.21 percentage points). This is a bin-dependent descriptive statistic, not an individual-prediction error bound. Lower log loss and Brier score jointly reflect discrimination and calibration and do not establish perfect calibration.

For the 131 predictions in the 0.8–0.9 bin, the mean estimated home-win probability is 84.54%, but the observed home-win fraction is 73.28%. This is evidence of overconfidence in that bin for this season. The highest bin contains only 11 games and should not support strong calibration claims. Empty bins are recorded with zero counts and missing estimates rather than fabricated rates. Counts and exact bin values are preserved in `calibration_bins.csv`.

No calibration function, new threshold, extra feature or model configuration was fitted after inspecting test outcomes. Future calibration research requires a new development/evaluation protocol with fresh untouched data.

### Slice results

Each of seven calendar-month slices has lower average model loss than the baseline, but the improvement is uneven; October has 93 games and only 0.00739 loss reduction. This early-season pattern is consistent with limited histories but does not prove their causal role.

Four of 30 team slices have worse model log loss than the baseline. Each contains 82 games. A team slice means all games involving that team, with the **home-win label unchanged**, regardless of whether the named team is home or away. It is not the probability that the named team wins. Every game belongs to two team slices, so team results overlap and cannot be treated as independent tests. Slice comparisons are descriptive; no multiple-testing significance or team-specific acceptance claim is made. `slice_metrics.csv` preserves counts and exact values.

### Business success assessment

The technical probability-improvement target passes: at least 2% relative log-loss reduction, with a positive lower bootstrap interval bound. Input lineage and chronological checks passed. This supports proceeding to a clearly labeled historical matchup-preview demonstration.

Full business acceptance remains **incomplete**. The analyst workflow has not been deployed or tested for usability. There is no measured analyst-time saving, revenue benefit, current-season generalization or betting return. External critiques, student review, clean Colab execution, articles and videos are still outstanding. Technical success does not substitute for those deliverables.

## 5.2 Review the process

The six-phase traceability shows: Phase 1 defines the analyst decision and quantitative criterion; Phase 2 identifies snapshot coverage, duplicate conflicts and missing scores; Phase 3 constructs prior-date features with source provenance and behavioral tests; Phase 4 tunes only before the final test and serializes a complete pipeline; Phase 5 evaluates the original frozen artifact. Phase 6 is still pending.

Key safeguards: source fingerprints, disjoint exclusion counts, seasonal history resets, same-day atomic feature generation, schedule-aware quarantine gaps, explicit predictor whitelists, fold-local preprocessing, chronological folds, fixed model selection metric, and no random internal boosting holdout. Four preparation tests and three modeling tests passed earlier; evaluation adds independent arithmetic, calendar-week resampling and bin-boundary tests.

Remaining limitations: retrospective source revisions have unknown publication timestamps; the data's home designation may not capture actual home-court advantage in neutral-site games; injuries, roster changes and venue context are absent; validation is an atypical COVID-era season; quarantine removes some validation games; and human review/external critiques have not yet occurred. The checks are local automated evidence, not a claim of student manual verification or an external review approval.

No claim is made that this is an optimal model or a publishable research contribution. The modest, prespecified search is adequate to demonstrate the methodology and leaves room for future research using new data.

## 5.3 Determine next steps

Decision: **proceed to Phase 6 for a historical demonstration**, while retaining the original frozen model, threshold and test evaluation. Display the model's probability, matchup/date orientation, historical cutoff, training version and limitations. Reject unsupported future dates and invalid matchups. Do not present this snapshot as a current-season predictor.

Phase 6 must implement reproducible inference, user-facing input checks, monitoring and maintenance plans, student walkthrough checks, and a final project report. Article and video materials must use these actual results and explain calibration limitations. Publishing and hosting must accurately describe what has been built and tested.

For new modeling work, preserve this experiment and obtain a new untouched evaluation period. Do not use the test findings above to retune this frozen experiment. Obtain two genuine external critique/revision rounds per section using the saved prompts; record actual model identities and responses rather than fabricating review evidence.

Sources: [scikit-learn metric guidance](https://scikit-learn.org/stable/modules/model_evaluation.html) and [probability calibration](https://scikit-learn.org/stable/modules/calibration.html). The numerical findings are from `artifacts/phase05/` and the frozen local experiment, not documentation.
