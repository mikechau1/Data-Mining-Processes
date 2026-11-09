# SEMMA project plan

Created 2026-11-09. Owner/requestor: student. Deadline and paid-compute budget: not supplied. Status: user supplied source files; actual Sample partitions frozen and training-only Explore executed. Use the existing local Python environment for initial tests.

## Analysis question

How well can a probabilistic classifier rank next-lap pit likelihood for synthetic F1 competition rows, using defensible current-lap inputs and a protected labeled assessment set?

## Ordered work and dependencies

1. **Sample (4 hours):** acquire official train/test/submission files, fingerprint them, validate identity/schema/labels, inspect sampling assumptions and freeze labeled partitions. Initial unauthenticated access returned HTTP 401; subsequent user-uploaded CSVs validated, fingerprinted and partitioned.
2. **Explore (4 hours):** training-only target balance, missingness, distributions, categorical cardinality, anomalies, dependencies and feature-timing inventory. Output report and training figures. Executed on 263,484 frozen training rows; figures and profiles saved.
3. **Modify (5 hours):** whitelist available predictors; exclude IDs, target and future/ambiguous fields; define fold-local numeric/categorical pipelines and conservative features. Output feature contract and leakage tests. Requires schema/timing findings.
4. **Model (6 hours):** baseline, logistic regression and tree-based model; modest group-aware CV inside training, separate validation, saved pipelines and frozen selection. Record ROC-AUC, average precision, probability losses and versions. Requires validated inputs.
5. **Assess (4 hours):** open labeled assessment once after freeze; quantify performance, uncertainty, calibration and slices; decide practical limits. Resampling unit must match the observed data structure; define it before assessment opens.
6. **Delivery (7 hours):** local scoring demonstration, report/model card, clean Colab evidence, actual external critiques/revisions, Medium draft/publication and video walkthrough. Public links are not claimed in advance.

Planning estimate: 30 hours plus 15% buffer (4.5 hours), approximately 35 hours of student effort, excluding external access/publication delays. These are planning estimates, not measured agent runtime. Revise after seeing actual files.

## Answerable sub-questions and data dependencies

- What is the actual schema and row grain? Header/ID inspection of official CSVs; verified locally in the source profiles.
- Which observed fields exist at the prediction boundary? Source documentation plus direct value/relationship checks; unknown until acquisition.
- How common are next-lap pits in training? Count validated training labels after split; measured at 19.898% in frozen training.
- Do duplicate predictor vectors cross evaluation boundaries? Canonical group hash audit and saved manifest; zero complete-feature duplicate groups in the actual labeled source; algorithm also tested on synthetic fixtures.
- Which model best ranks new synthetic rows? Fixed training CV and validation comparison; not started.
- Are probabilities calibrated and useful? One untouched labeled assessment after selection; not started.

## Risks and contingencies

- Data access: resolved through user-provided official CSVs; fingerprints saved. For a new snapshot, use official authenticated download; do not bypass access controls or silently substitute another dataset.
- Synthetic event dependence: unknown. Inspect identity/year/race semantics before fitting; narrow claims or add a separately specified group/temporal holdout if warranted.
- Target-derived fields: material validity risk. Audit timing, exclude ambiguous fields until justified, and prohibit next-row/next-lap target reconstruction.
- Class imbalance: unmeasured. Prefer informative metrics; compare weights within folds if needed; preserve natural assessment prevalence.
- Runtime cost: unknown. Start with CPU baselines and small fixed search; training-only subsamples may support prototypes.
- External critique and student verification: separate pending dependencies. Preserve real prompts, model identities, source versions, responses and revisions.

## Out of scope

Optimal pit strategy, real-time race control, causal tyre-performance effects, pit-stop duration and claims of current-season performance. Do not reuse the NBA CRISP-DM data/model for this distinct project.
