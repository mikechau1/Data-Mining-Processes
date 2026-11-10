# Model — two external critique rounds (not yet run)

Use an actual Claude or GPT-5 session. The requested expert persona is role-play, not a claim of actual credentials.

## Round 1

Act as a world-renowned speaker, award-winning author and authority on SEMMA, predictive modeling and imbalanced classification. State your actual model/version. Review `reports/04_model.md`, `src/model_data.py`, `artifacts/model/model_plan.json`, `cross_validation_metrics.csv`, `validation_metrics.csv`, `model_lock.json`, feature/sampling contracts and executed notebook. Check leakage, grouping, fold-local preprocessing, estimator assumptions, selection rule, baseline, metric choice, variance presentation, class weighting decision, calibration claims, final refit and whether assessment remained sealed. Provide prioritized evidence-based corrections and score 1–10. Do not fabricate results or execution.

## Round 2

Compare the original review packet, first critique, revised code/report and validation artifacts. Verify resolutions and detect new risks or unsupported claims. Check that model selection is based only on the declared validation rule and the assessment lock predates scoring. Give remaining edits and a revised score. State anything you did not independently execute.

Store exact versions, hashes, responses, model identity/date, changes and checks under a versioned review folder. No external response is currently recorded.
