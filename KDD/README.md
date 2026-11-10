# KDD: NBA player archetype discovery

Discover historical statistical styles in the [NBA Players stats since 1950 dataset](https://www.kaggle.com/datasets/drgilermo/nba-players-stats). Start with the [case-study report](reports/final_report.md) and the single [video walkthrough notebook](notebooks/video_walkthrough.ipynb), which adds presenter cues to the complete KDD notebook.

## Five KDD stages

1. [Selection](reports/01_selection.md): source inventory, identity risks, era and participation scope.
2. [Preprocessing](reports/02_preprocessing.md): trade aggregates, ambiguous identities and exclusions.
3. [Transformation](reports/03_transformation.md): nine rate/shot-mix features, clipping and season normalization.
4. [Data mining](reports/04_data_mining.md): clustering comparison and recorded selection criteria.
5. [Interpretation/evaluation](reports/05_interpretation_evaluation.md): profiles, stability, sensitivity and limits.

The main cohort has 11,329 player-seasons from 1980–2017 with at least 500 minutes and 20 games. The tested K-means range selects three broad groups. Silhouette is 0.20887; median grouped-refit ARI is 0.96577. Separation is modest even though the partition is stable under the tested perturbations. These are overlapping statistical style summaries.

## Local commands

From the shared repository root:

```powershell
& '.venv-win/Scripts/python.exe' KDD/scripts/download_data.py
& '.venv-win/Scripts/python.exe' KDD/scripts/run_pipeline.py
& '.venv-win/Scripts/python.exe' -m unittest discover -s KDD/tests -p 'test_*.py' -v
& '.venv-win/Scripts/python.exe' KDD/src/explorer.py --player 'Michael Jordan' --year 1996
& '.venv-win/Scripts/python.exe' -m streamlit run KDD/app.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false
```

The explorer is available at [localhost:8502](http://127.0.0.1:8502) only while its server is running. Public hosting is not claimed. For a new environment install `requirements.txt`; notebook tooling additionally requires `nbformat`, `nbclient`, `ipykernel` and `jupyter_client`.

## Notebook and reproducibility

Upload the notebook to Colab and run all cells. It embeds the Python source, acquires data and verifies the analyzed source fingerprint. Network access and compatible dependencies are required. If Kaggle changes its snapshot, inspect the new source before changing the fingerprint or retaining old report claims. Clean Colab execution remains pending.

`scripts/build_notebook.py` embeds current source/report snapshots and clears saved outputs. Use intentionally, then execute with `scripts/execute_notebook.py` to save fresh local outputs/runtime evidence. Refitting this exploratory KDD project does not modify CRISP-DM.

`src/` contains the analysis and explorer service; `scripts/` contains acquisition/notebook helpers; `tests/` contains behavioral tests. `artifacts/selection/`, `artifacts/preparation/` and `artifacts/mining/` hold measured diagnostics. `models/` stores the fitted bundle; `figures/` holds the centroid/PCA figure. Raw/processed data stays local and excluded from Git.

Review the [submission checklist](publication/submission_checklist.md). Student verification, clean Colab, actual external critiques/revisions, licensing, browser/human usability and public publications require separate evidence.
