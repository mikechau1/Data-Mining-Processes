# Predicting NBA home wins with CRISP-DM

Prepared for CMPE255. Author/student verification pending. Current artifact status: six methodology drafts, locally executed analytical workflows and a locally tested historical demonstration. This is not a claim of assignment submission, public publication or completed external critique.

## Problem and approach

Estimate a home team's pregame win probability for an analyst preparing matchup previews. Use Nathan Lauga's NBA Games dataset from Kaggle. Define the information boundary as the end of the previous date; construct rolling team histories; compare probabilistic baselines and models chronologically; freeze one model before evaluating the latest complete regular season; deliver a historical replay interface.

## Methodology traceability

1. [Business Understanding](01_business_understanding.md): analyst scenario, requirements, acceptance criteria, assumptions, risks, costs and project plan. [Notebook](../notebooks/01_business_understanding.ipynb).
2. [Data Understanding](02_data_understanding.md): acquire the fingerprinted snapshot, describe five files, inspect training outcomes and verify quality. [Executed notebook](../notebooks/02_data_understanding.ipynb).
3. [Data Preparation](03_data_preparation.md): select regular-season games, quarantine conflicts, construct 19 prior-date predictors, preserve splits and document missingness. [Executed notebook](../notebooks/03_data_preparation.ipynb).
4. [Modeling](04_modeling.md): six candidates, three expanding season folds, separate validation, saved full pipelines and pre-test freeze. [Executed notebook](../notebooks/04_modeling.ipynb); retain outputs rather than rerunning selection against the opened test.
5. [Evaluation](05_evaluation.md): one locked final test, uncertainty, calibration, slices and business decision. [Executed notebook](../notebooks/05_evaluation.ipynb).
6. [Deployment](06_deployment.md): local Streamlit/CLI scoring, input and integrity checks, runbook, maintenance plan, model card and project review. [Deployment code](../deployment/app.py) and [deployment notebook](../notebooks/06_deployment.ipynb).

## Data and findings

The downloaded game file contains 26,651 rows spanning October 2003 to December 2022. There are 29 conflicting duplicate IDs and 99 missing-score preseason rows. After the documented regular-season, duplicate and partial-season exclusions, 22,738 games remain. Training contains 20,457 games, validation 1,051 and test 1,230.

The selected seven-leaf histogram boosting model, refitted on all 21,508 pre-test games, achieved final-test log loss 0.650748 versus baseline 0.693674, a 6.19% reduction. Accuracy was 63.74%, AUC 0.672266 and Brier score 0.228647. The prespecified paired week-cluster bootstrap gave a 95% interval of [0.021611, 0.064485] for absolute baseline-minus-model loss. This passes the proposed technical target under the stated uncertainty assumptions.

Calibration and slices qualify the conclusion. The 0.8–0.9 probability bin overpredicted home wins, and four team slices underperformed the baseline. This is a one-season historical result, not evidence of reliable current-season forecasts or betting profits. The analyst workflow has automated interaction tests but no human usability study.

## Reproducibility and artifacts

Use the project README and deployment runbook for commands. Each phase retains source code and reports; artifact directories contain checksums, manifests, contracts, scores, frozen metadata, predictions and execution evidence. The fitted model includes preprocessing. Raw/processed rows are regenerated rather than committed while licensing is unverified. Dependency locks record the verified Windows Python 3.14 environment; Colab setup must use compatible artifact-loading versions.

## Outstanding assignment work

- Student manually verifies code, sample features, metrics, deployment behavior and conclusions.
- Run notebooks in clean Google Colab and retain evidence.
- Obtain genuine Claude/GPT-5 critiques and multiple revisions for each section, retaining exact prompts, responses, actual model identities and versioned changes.
- Cross-check course slide-specific subtasks; the supplied slide contents were not accessible.
- Verify dataset terms, publish all permitted artifacts to GitHub, publish the Medium article, record/upload the video and add real links.
- Complete browser/human usability review and decide whether public hosting is needed.

The final technical decision is to demonstrate the original frozen model historically and preserve its limitations. New modeling requires new untouched evaluation data.
