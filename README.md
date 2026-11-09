# Sports data science methodologies

Repository: [mikechau1/Data-Mining-Processes](https://github.com/mikechau1/Data-Mining-Processes).

Publication folders are intentionally excluded. Raw/processed datasets, virtual environments, credentials, request logs and caches are also excluded; notebooks/scripts reconstruct data locally. Fitted models, feature contracts, selection metadata, reports, figures, tests and execution evidence are included.

## Open in Google Colab

This repository is private; authorize Colab to access your GitHub account when needed. Saved notebook outputs document local execution. Clean Colab compatibility remains to be verified.

- [KDD: complete NBA player archetype workflow](https://colab.research.google.com/github/mikechau1/Data-Mining-Processes/blob/main/KDD/notebooks/nba_player_archetypes_kdd.ipynb)
- [CRISP-DM: Business Understanding](https://colab.research.google.com/github/mikechau1/Data-Mining-Processes/blob/main/CRISP-DM/notebooks/01_business_understanding.ipynb)
- [CRISP-DM: Data Understanding](https://colab.research.google.com/github/mikechau1/Data-Mining-Processes/blob/main/CRISP-DM/notebooks/02_data_understanding.ipynb)
- [CRISP-DM: Data Preparation](https://colab.research.google.com/github/mikechau1/Data-Mining-Processes/blob/main/CRISP-DM/notebooks/03_data_preparation.ipynb)
- [CRISP-DM: Modeling](https://colab.research.google.com/github/mikechau1/Data-Mining-Processes/blob/main/CRISP-DM/notebooks/04_modeling.ipynb)
- [CRISP-DM: Evaluation](https://colab.research.google.com/github/mikechau1/Data-Mining-Processes/blob/main/CRISP-DM/notebooks/05_evaluation.ipynb)
- [CRISP-DM: Deployment](https://colab.research.google.com/github/mikechau1/Data-Mining-Processes/blob/main/CRISP-DM/notebooks/06_deployment.ipynb)
- [SEMMA: Sample](https://colab.research.google.com/github/mikechau1/Data-Mining-Processes/blob/main/SEMMA/notebooks/01_sample.ipynb)
- [SEMMA: Explore](https://colab.research.google.com/github/mikechau1/Data-Mining-Processes/blob/main/SEMMA/notebooks/02_explore.ipynb)

CRISP-DM evaluation/deployment prompt for the original `CRISP-DM/models/frozen_model.joblib`, `CRISP-DM/artifacts/phase04/frozen_selection.json`, and `CRISP-DM/artifacts/phase03/feature_contract.json` when absent. Download these files from this repository and upload them when prompted. Preserve the original fitted artifact for the locked experiment. SEMMA requires the official competition CSVs; follow its notebook's acquisition instructions.

Three separate projects for CMPE255. Each project will provide a methodology report, reproducible Colab notebook, actual AI critique/revision evidence, saved artifacts, practical demonstration, Medium article, and video walkthrough.

- [CRISP-DM: NBA game winner prediction](CRISP-DM/README.md) — completed per student; retained implementation and verification artifacts are available in its folder.
- [SEMMA: F1 next-lap pit prediction](SEMMA/README.md) — Sample/Explore executed on uploaded F1 files; labeled partitions frozen and training figures saved. Modify/modeling/assessment pending.
- [KDD: NBA player archetypes](KDD/README.md) — active project: five-stage workflow, source audit, evaluated clustering, historical explorer and delivery drafts prepared.

CRISP-DM retains its locally executed notebooks, audit artifacts, fitted pipelines, locked evaluation and historical scoring demonstration. KDD is the current NBA player archetype project. Raw/processed data stays excluded from Git pending redistribution checks. Each project's checklist records its delivery evidence; the student's latest completion status takes precedence over older saved status notes.
