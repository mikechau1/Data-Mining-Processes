# NBA game winner prediction ? CRISP-DM

A historical matchup study using [Nathan Lauga's NBA Games dataset](https://www.kaggle.com/datasets/nathanlauga/nba-games). Start with the [final report](reports/final_report.md), or use the single [video walkthrough notebook](notebooks/video_walkthrough.ipynb) to present all six phases in sequence. The [local app](http://127.0.0.1:8501) is available while its server is running.

Six phase drafts and implementation artifacts are prepared. Local analysis, evaluation and deployment checks passed. Student verification, clean Colab runs, genuine external critique/revisions and publications remain pending; see the [submission checklist](publication/submission_checklist.md).

## Folder guide

```text
CRISP-DM/
  README.md
  src/             Audit, preparation, modeling, evaluation and plotting
  scripts/         Notebook builders, execution helpers and service verification
  tests/           Temporal, modeling, evaluation and deployment tests
  notebooks/       Six phase notebooks with saved local outputs
  reports/         Phase reports, project plan and final report
  deployment/      Streamlit app, scorer, runbook and model card
  requirements/    Verified local environment locks
  ai_critiques/    Review prompts and evidence/revision protocol
  publication/     Medium draft, video script and submission checklist
  artifacts/       Phase-organized manifests, scores and verification evidence
  figures/         Generated analytical figures
  models/          Original fitted pipelines
  data/
    raw/           Downloaded source files (ignored)
    processed/     Regenerated features (ignored)
```

## Phase reports

1. [Business Understanding](reports/01_business_understanding.md)
2. [Data Understanding](reports/02_data_understanding.md)
3. [Data Preparation](reports/03_data_preparation.md)
4. [Modeling](reports/04_modeling.md)
5. [Evaluation](reports/05_evaluation.md)
6. [Deployment](reports/06_deployment.md)

The [model card](deployment/model_card.md) explains intended use and limits. The [runbook](deployment/README.md) covers startup, artifacts and maintenance.

## Run from the repository root

```powershell
# Start the local historical interface.
& '.venv-win/Scripts/python.exe' -m streamlit run CRISP-DM/deployment/app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false

# Score a supported game.
& '.venv-win/Scripts/python.exe' CRISP-DM/deployment/score.py --game-id 0022100001

# Run all behavioral tests.
& '.venv-win/Scripts/python.exe' -m unittest discover -s CRISP-DM/tests -p 'test_*.py' -v

# Check the service/UI and a temporary local HTTP server.
& '.venv-win/Scripts/python.exe' CRISP-DM/scripts/verify_phase06.py
```

To regenerate profiles/features after source acquisition, run `python CRISP-DM/src/audit_data.py` and `python CRISP-DM/src/prepare_data.py`. Open phase notebooks in Colab for their self-contained workflows. Evaluation/deployment require the original frozen model, selection metadata and contract.

Builders/execution helpers live under `scripts/`. Rebuilding clears notebook outputs: use builders deliberately and re-execute only the affected notebook. Existing outputs are historical verification evidence. Environment locks live under `requirements/`; direct app dependencies are in `deployment/requirements.txt`.

## Frozen experiment

Final test: 1,230 games; model log loss **0.65075**, baseline **0.69367**, relative reduction **6.19%**, accuracy **63.74%**, ROC-AUC **0.67227**. The paired week-cluster interval for absolute loss improvement is [0.02161, 0.06449]. Calibration gaps and weaker team slices remain documented.

The final test is opened. `src/model_data.py` refuses further modeling in this experiment; retain Phase 4's pre-test outputs. `src/evaluate_model.py` verifies and reuses locked results. New tuning needs a separate experiment and untouched data. Folder reorganization does not change the frozen model or scientific results.

Raw/processed data, request logs and Python caches are excluded from Git. Licensing and course-slide cross-checks remain pending. Medium/video files are drafts; no public publication or hosting is claimed.
