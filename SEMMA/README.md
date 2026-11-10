# SEMMA — Formula 1 next-lap pit prediction

Selected source: [Kaggle Playground Series S6E5 — Predicting F1 Pit Stops](https://www.kaggle.com/competitions/playground-series-s6e5/data). The target is `PitNextLap`. This project follows Sample, Explore, Modify, Model and Assess, then adds a local scoring demonstration.

## Status

All five SEMMA stages and the local scoring demonstration have been implemented and executed locally using the uploaded CSVs. The final representation-aware split has 263,484 training, 87,828 validation and 87,828 assessment rows. The frozen histogram-gradient-boosting model achieved assessment ROC-AUC 0.9077 and average precision 0.6960. These results apply to synthetic competition rows, not real-race forecasting.

Independent Claude/GPT-5 critiques and revisions, student manual verification, clean Colab execution, public article publication and YouTube recording remain pending. See the [final report](reports/final_report.md) and [submission checklist](publication/submission_checklist.md).

## Start here

- [Final report](reports/final_report.md)
- [Sample](reports/01_sample.md) · [Explore](reports/02_explore.md) · [Modify](reports/03_modify.md) · [Model](reports/04_model.md) · [Assess](reports/05_assess.md) · [Scoring demo](reports/06_deployment.md)
- [Medium article draft](publication/medium_article.md)
- [Executed notebooks](notebooks/)
- [Local scoring app and batch scorer](deployment/README.md)
- [Project plan](reports/project_plan.md)
- [Single video walkthrough notebook](notebooks/video_walkthrough.ipynb) — all five SEMMA stages plus the scoring demo, with presenter cues.

## Uploaded source files

The user supplied `train.csv`, `test.csv` and `sample_submission.csv` in `data/raw/`. Source fingerprints, schema profiles, partition manifests and contracts are recorded under `artifacts/`. Raw and processed data are ignored by Git. Do not commit Kaggle credentials or private data. Review the dataset license and competition redistribution terms before publishing any data.

## Reproduce locally from repository root

```powershell
& '.venv-win/Scripts/python.exe' SEMMA/src/sample_data.py
& '.venv-win/Scripts/python.exe' SEMMA/src/explore_data.py
& '.venv-win/Scripts/python.exe' SEMMA/src/modify_data.py
& '.venv-win/Scripts/python.exe' SEMMA/src/model_data.py
& '.venv-win/Scripts/python.exe' SEMMA/src/assess_data.py
& '.venv-win/Scripts/python.exe' -m unittest SEMMA.tests.test_deployment -v
```

The frozen assessment script refuses to score again after the first run. Reuse its saved result rather than retuning against it. `model_data.py` will also need versioned artifacts if you intentionally start a new experiment.

Run the local Streamlit demo:

```powershell
& '.venv-win/Scripts/python.exe' -m streamlit run SEMMA/deployment/app.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false
```

## Folder guide

```text
SEMMA/
  src/             Sampling, exploration, model selection and assessment
  scripts/         Notebook builders, verifiers and split revision records
  tests/           Synthetic sampling fixtures and scorer validation
  notebooks/       Six locally executed methodology/delivery notebooks
  reports/         Phase reports, final report and project plan
  requirements/    Direct runtime package pins
  ai_critiques/    Prompts and evidence protocol; actual external reviews pending
  publication/     Medium draft, video materials and checklist
  deployment/      Streamlit form and batch scoring CLI
  artifacts/       Source, split, model, assessment and verification evidence
  data/raw/        User-supplied source CSVs, ignored by Git
  data/processed/  Frozen split CSVs, ignored by Git
  figures/         Training-only exploration and assessment plots
```

The unlabeled Kaggle `test.csv` is reserved for scoring/submission. It is not the local assessment set and has no labels for local performance calculations. The assessment partition is the held-out labeled dataset used exactly once after model selection was frozen.
