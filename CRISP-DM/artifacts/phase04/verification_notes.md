# Phase 4 verification

Executed 2026-11-09 in a fresh local Windows Jupyter kernel (Python 3.14.7, scikit-learn 1.9.1). All six notebook code cells completed with zero errors. Three independent tests passed: known metric arithmetic, prediction-time preprocessing immutability, and rejection of final-test loading. Complete runtime evidence is in `execution_evidence.json`; package versions are in the project-root `requirements/phase04-lock.txt`.

All 18 chronological CV fits and three train-only family fits completed. Nonconvergence is treated as an error. Manifest identity, feature-source date, probability range and serialized-prediction checks passed. A second fresh-kernel execution reproduced the model selection and reported metrics. The validation comparison/reliability figure was visually inspected for readable axes, legend, source caption and layout.

Seven-leaf boosting was selected by validation log loss and refitted on 21,508 pre-test games. The complete pipeline and its fingerprint are stored, alongside the evaluation protocol frozen before final testing. Phase 4 opens only train and validation feature files; no final-test score was computed.

Limitations: validation was used for family selection, so its performance is not an unbiased final generalization estimate. COVID-era validation conditions, quarantined games, historical data revisions and team dependence remain relevant. Student manual verification, actual Claude/GPT-5 critiques/revisions and a clean Colab run remain pending.
