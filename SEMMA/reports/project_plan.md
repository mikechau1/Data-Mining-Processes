# SEMMA project plan — F1 next-lap pit prediction

Created 2026-11-09; updated after implementation. Dataset: Kaggle Playground Series S6E5, user-uploaded competition files. Source: `https://www.kaggle.com/competitions/playground-series-s6e5/data`.

## Question

How well can a probabilistic classifier rank next-lap pit likelihood for synthetic competition rows using a defensible current-lap feature set and a protected labeled assessment set?

## Phase status

1. **Sample — complete.** Validated source files, fingerprinted them and froze 60/20/20 group-aware partitions. A feature-representation audit exposed cross-split duplicate groups in v1; the protocol was revised before fitting and the old artifacts preserved.
2. **Explore — complete.** Re-executed training-only profiles, distributions, range screens, target relationships and synthetic-grain diagnostics on v2.
3. **Modify — complete.** Froze the seven-feature whitelist and fold-local preprocessors; no exact approved-feature duplicates cross the revised partitions.
4. **Model — complete.** Compared constant prior, logistic regression and histogram gradient boosting with 3-fold grouped CV; selected by validation ROC-AUC and froze the estimator before Assess.
5. **Assess — complete.** Opened the assessment once; measured discrimination, probability errors, calibration, compound slices and paired group-bootstrap intervals.
6. **Delivery — local artifact complete.** Streamlit UI and batch scorer implemented and tested locally. Public deployment, Colab, student checks, independent AI critique rounds, Medium publication and YouTube walkthrough remain outstanding.

## Frozen design choices

- **Unit/estimand:** one synthetic competition row; ranking similar-distribution rows, not verified real driver–race–lap sequences.
- **Boundary:** end of supplied current lap, predict next-lap pit; explicit assumption, not verified telemetry timing.
- **Features:** Compound, LapNumber, Stint, TyreLife, Position, RaceProgress, LapTime (s).
- **Excluded:** ID and label; PitStop and ambiguous derived fields; Driver/Race/Year synthetic identity descriptors.
- **Sampling:** five-fold shuffled `StratifiedGroupKFold`, seed 42; final feature-vector row hashes group exact duplicates.
- **Modeling:** natural class prevalence; fold-local median imputation/scaling and categorical imputation/one-hot encoding; no primary-run rebalancing.
- **Selection:** validation ROC-AUC; tie-break by average precision. The 0.5 display threshold is not tuned.
- **Assessment:** one-time final evaluation; exact-feature-group paired bootstrap; no post-assessment model edits.

## Remaining project dependencies

- Run and preserve two genuine Claude/GPT-5 critique and revision rounds for every methodology section. Templates are under `ai_critiques/`; no external model tool is connected in this workspace.
- Student manually reviews code, split rationale, outputs, figure annotations and interpretations.
- Upload the full project and needed data to Colab and run every notebook in a clean runtime; save evidence.
- Verify licensing/competition redistribution constraints before putting data in a public repository.
- Publish the Medium draft, record the walkthrough video, and add their real URLs.
