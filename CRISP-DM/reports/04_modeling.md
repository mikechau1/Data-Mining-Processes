# Phase 4 — Modeling

Date: 2026-11-09. Status: local chronological experiment executed; external Claude/GPT-5 critique rounds, student verification and clean Colab execution pending. All reported performance is cross-validation or validation performance. The final test is not evaluated in this phase.

## 4.1 Select modeling techniques

The task is binary probabilistic prediction of home wins using the 19 Phase 3 predictors. Compare a historical-frequency baseline, regularized logistic regression, and histogram gradient boosting. Logistic regression provides a relatively simple linear relationship in log odds; boosting permits nonlinear effects and interactions. Neither estimates causal effects or guarantees a game's winner.

All candidates use the explicit predictor whitelist. Metadata, team IDs, labels and source dates cannot enter the estimator. A median imputer is inside every pipeline; logistic regression additionally includes StandardScaler. Both are fitted only on the current training subset. The tree model uses imputation for consistent input handling without scaling. Unknown early-season values remain distinguishable via the Phase 3 flags.

Six prespecified configurations:

- Baseline: DummyClassifier(strategy='prior'), giving the current training home-win frequency.
- Logistic regression: C in {0.01, 0.1, 1.0}, lbfgs solver, maximum 2,000 iterations.
- Histogram boosting: max_leaf_nodes in {7, 15}; learning_rate=0.05, max_iter=150, l2_regularization=10, random_state=42, and early_stopping=False.

No class balancing is applied: the target is calibrated probability under the observed sampling distribution, and training imbalance is moderate. No post-hoc calibration or threshold search is performed. The class threshold remains 0.5.

## 4.2 Generate test design

This task defines the modeling assessment design; it does not authorize repeated final-test tuning. Exact settings are saved before fits in `artifacts/phase04/search_protocol.json`; changed protocols fail on rerun unless treated as a new versioned experiment.

Use three expanding season folds within the original training partition: validation seasons 2017, 2018 and 2019, each trained on all earlier seasons. Explicit season masks avoid splitting a calendar date between training and validation. `fold_boundaries.csv` records counts and chronological boundaries. Each whole pipeline is rebuilt for every fit. Pooled per-game log loss across the three held-out fold seasons selects the best configuration within each model family. Equal scores are resolved deterministically by candidate name. The search is deliberately small (18 CV fits) to limit repeated adaptation and CPU requirements.

Fit each family winner on the original training partition, then compare the three winners on the separate 2020–21 validation season (1,051 retained games). Choose the lowest validation log loss. Accuracy, AUC, Brier score and reliability plots are diagnostics, not alternate selection criteria. This selection makes validation performance optimistic as an estimate of final generalization; the untouched 2021–22 test will answer that question later.

Historical team features may update from earlier validation dates under the frozen daily-replay policy. Estimator weights and preprocessing stay fixed throughout validation. The same policy will apply to the final test. The atypical COVID-era validation season and quarantine gaps limit generalizability.

## 4.3 Build models

The experiment completed all 18 expanding-fold fits and three full-training family comparisons. Convergence warnings are treated as errors, so a silently nonconverged logistic model cannot enter the leaderboard. One CPU thread limits resource use. Seeds, versions, parameter settings, hashes and experiment scores are saved.

Cross-validation selected C=0.01 for logistic regression and seven leaves for boosting. Pooled CV log losses were 0.68253 for the frequency baseline, 0.62813 for the chosen logistic configuration and 0.62443 for seven-leaf boosting. Fold-specific variability is available in `cv_fold_scores.csv`; pooled AUC mixes seasons and should not be mistaken for a single model's within-season discrimination. In particular, a frequency baseline can have non-0.5 pooled AUC because its fitted prior changes across folds.

## 4.4 Assess models

On the separate validation season:

- Historical frequency: log loss 0.69474; Brier 0.25074; ROC-AUC 0.50000; accuracy 54.23%.
- Logistic regression, C=0.01: log loss 0.66185; Brier 0.23298; ROC-AUC 0.66123; accuracy 61.47%.
- Seven-leaf histogram boosting: log loss 0.65116; Brier 0.22970; ROC-AUC 0.67198; accuracy 61.66%.

Boosting is selected by the prespecified log-loss rule. Its validation loss is approximately 6.27% lower than the training-frequency baseline. This exceeds the proposed 2% improvement target on validation only; it is not the final acceptance result and does not establish statistical significance. Reliability-bin values, particularly sparse edge bins, have sampling uncertainty. No calibration correction was fitted after inspecting this plot.

The complete training-only fitted candidate is saved as `models/validation_candidate.joblib`. After selection, the same fixed configuration is refitted on all 21,508 pre-test games (training plus validation), ending 2021-05-16, and saved as `models/frozen_model.joblib`. The preprocessing and classifier are serialized together. The code verifies loaded-model predictions agree with the pre-save pipeline. Predictions on validation made by the train-only candidate are retained; no validation performance is reported for the refitted model that has seen validation labels.

`frozen_selection.json` records the selected configuration, threshold, feature order, source/input/model hashes, dependency versions and the pre-test baseline probability. It also freezes Phase 5's evaluation protocol before testing: log loss as primary metric, paired ISO-calendar-week cluster bootstrap (2,000 draws, seed 42), descriptive team/month slices, 10 fixed calibration bins, and no test-driven retuning. A confidence interval crossing zero means improvement is inconclusive. Week clusters do not eliminate all longer-range dependence.

## Verification, limitations and handoff

Independent behavioral checks verify hand-calculated log loss/Brier/AUC/accuracy, that extreme prediction rows cannot change fitted imputer/scaler statistics, and that the Phase 4 loader rejects the test partition. Real-data checks verify manifest identities, prior-date provenance, finite probabilities, and serialized prediction equivalence.

The final-test feature file is never opened by `src/model_data.py`. Earlier phases constructed test features under daily replay; Phase 4 reads only train and validation features. Protect the final test until Phase 5. Do not tune the model, recalibrate it, or move split boundaries based on its results.

Sources: [scikit-learn pipelines](https://scikit-learn.org/stable/modules/compose.html) and [histogram boosting API](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingClassifier.html). Numeric results above come from the saved local experiment, not documentation. Student checks should independently reconstruct a baseline loss example, inspect fold ordering and preprocessing scope, and verify saved-model inference. Actual external critique/revision evidence remains pending.
