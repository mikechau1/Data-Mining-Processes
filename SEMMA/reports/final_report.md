# SEMMA final report — F1 next-lap pit prediction

## Executive summary

This project follows Sample, Explore, Modify, Model and Assess to estimate whether a synthetic F1 competition row is labeled as a next-lap pit event. The final feature-aware split has 263,484 training, 87,828 validation and 87,828 assessment rows. After a pre-model audit discovered identical reduced feature vectors across the original splits, the data was repartitioned by the frozen seven-feature representation; original files were retained for traceability.

Histogram gradient boosting was selected from a constant-prior baseline, logistic regression and gradient-boosting candidates. It achieved **0.9077 ROC-AUC** (95% exact-feature-group bootstrap interval 0.9054–0.9100), **0.6960 average precision**, **0.2971 log loss** and **0.0923 Brier score** on the held-out assessment split. This supports strong discrimination within the selected synthetic data distribution. It does not support real-race deployment, optimal-strategy recommendations or causal effects.

## Problem and estimand

The prediction target is `PitNextLap`; the provisional boundary is the end of the supplied current lap. The estimand is ranking independent synthetic competition rows from a similar generation distribution. Source fields do not establish real event or chronological identities. The project is not a pit-strategy optimizer.

## Method and evidence

| SEMMA phase | Deliverable | Status |
|---|---|---|
| Sample | Validated files, source hashes, group-aware split contract | Completed; versioned correction saved |
| Explore | Training-only profiles, target relationships, synthetic-grain audit and figures | Completed on final split |
| Modify | Prediction-boundary feature contract and fold-local preprocessing | Completed and frozen before training |
| Model | Three candidates, three-fold grouped CV, validation selection and frozen pipeline | Completed |
| Assess | One-time held-out evaluation, bootstrap interval, calibration and compound slices | Completed |
| Delivery | Local Streamlit and batch scorer | Implemented and locally exercised |

Modeling retained natural target prevalence and did not resample or weight classes. Preprocessing is inside scikit-learn pipelines. The reserved assessment partition was not used for feature or model selection. See the phase reports and `artifacts/` for measured results, code and hashes.

## Limitations

- The source is synthetic, with unverified real-world identity, event and time semantics.
- Prediction availability is an explicit assumption; ambiguous and derived fields were excluded.
- The exact-feature-group bootstrap does not model latent dependence induced by the generator.
- The highest-probability calibration decile underpredicted its observed event rate (0.7068 predicted versus 0.7623 observed).
- Compound slices differ; the WET slice has only 268 rows and is not a stable performance estimate.
- A 0.5 display cutoff is not an operational threshold, and intervention costs were not supplied.
- Public deployment, real telemetry integration, monitoring and retraining are out of scope.

## Reproducibility and outstanding coursework evidence

The code, frozen split manifests, source fingerprints, reports, artifacts, notebooks, model and local demo are stored under `SEMMA/`. Local fresh-kernel execution and scorer checks are recorded. **Independent Claude/GPT-5 critique and revision evidence, student manual verification and clean Google Colab execution remain pending.** There is no Medium publication URL or YouTube recording yet. These are not represented as complete.
