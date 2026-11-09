# SEMMA — Formula 1 next-lap pit prediction

Selected source: [Kaggle Playground S6E5 — Predicting F1 Pit Stops](https://www.kaggle.com/competitions/playground-series-s6e5/data). Predict `PitNextLap`, following Sample, Explore, Modify, Model and Assess, then an operational scoring demonstration.

## Current status

**Sample and Explore are implemented and locally executed on the uploaded competition CSVs.** The 439,140 labeled rows are frozen into 263,484 training, 87,828 validation and 87,828 assessment rows. The separate competition test has 188,165 unlabeled scoring rows. Training pit prevalence is 19.898%. No model has been trained; Modify, Model, Assess and deployment remain pending.

Start with the [Sample report](reports/01_sample.md), [Explore report](reports/02_explore.md), and [project plan](reports/project_plan.md). Saved actual-data outputs are in the [Sample notebook](notebooks/01_sample.ipynb) and [Explore notebook](notebooks/02_explore.ipynb). Synthetic behavioral tests remain separate from real-data findings.

## Uploaded source files

The user supplied these selected competition files in `SEMMA/data/raw/` on 2026-11-09:

- `train.csv`
- `test.csv`
- `sample_submission.csv`

Do not share credentials in chat or commit them. The earlier failed HTTP response is retained separately as historical evidence under `artifacts/acquisition/`. Uploaded source hashes, actual schema profiles and exact partitions are recorded under `artifacts/sample/`. [Kaggle API documentation](https://www.kaggle.com/docs/api).

## Run from the repository root

```powershell
# Verify/reuse the frozen source and partitions.
& '.venv-win/Scripts/python.exe' SEMMA/src/sample_data.py

# Run training-only exploration.
& '.venv-win/Scripts/python.exe' SEMMA/src/explore_data.py

# Verify Sample and Explore notebooks.
& '.venv-win/Scripts/python.exe' SEMMA/scripts/verify_sample.py
& '.venv-win/Scripts/python.exe' SEMMA/scripts/verify_explore.py
```

Use the shared local environment or install `requirements/runtime.txt` in a separate compatible environment. No NBA source files or models are reused.

## Folder guide

```text
SEMMA/
  src/             Sampling and training-only exploration
  scripts/         Notebook builder and verifier
  tests/           Synthetic behavioral tests
  notebooks/       Executed Sample and Explore notebooks
  reports/         Sample/Explore reports and five-stage plan
  requirements/    Direct runtime versions
  ai_critiques/    Real-review prompts and revision evidence protocol
  publication/     Publication status; article/video drafts pending later stages
  artifacts/       Access-attempt and code-verification evidence
  data/raw/        Uploaded source files, ignored by Git
  data/processed/  Frozen train/validation/assessment rows, ignored by Git
  figures/         Training-only EDA figures
```

The proposed internal split is approximately 60% training, 20% validation and 20% labeled assessment, stratified while keeping identical full-feature vectors together. It addresses the synthetic competition distribution, not unseen real races. Real-event grouping/timing assumptions must be inspected before modeling. Kaggle's unlabeled `test.csv` is reserved for scoring, not local accuracy/AUC calculation.

Local verification: five sampling tests passed; Sample ran four code cells and Explore ran five, all without errors. Figures were checked visually. Training has no missing values or initial range flags, but its synthetic Driver/Race/Year combinations are not verified real race identities. See Explore for conservative availability assumptions. Student verification, clean Colab runs, genuine critique/revisions, modeling/assessment, publications and deployment remain pending.
