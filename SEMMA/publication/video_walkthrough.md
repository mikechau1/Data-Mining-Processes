# YouTube walkthrough script — SEMMA F1 pit prediction

**Target length:** 8–12 minutes. **Recording status:** not recorded. This is a speaking outline; only report actions actually visible in the final recording.

## 0:00–0:45 — Question and scope

Introduce the Kaggle synthetic dataset and the target `PitNextLap`. State the prediction boundary (end of current supplied lap) and explain that this project estimates a synthetic label; it does not choose an optimal strategy or validate live race use.

## 0:45–2:00 — Sample

Show source file validation and the frozen split counts: 263,484 train, 87,828 validation, 87,828 assessment. Explain that Kaggle's `test.csv` is unlabeled. Show the v1-to-v2 change log: 995 duplicate approved-feature groups crossed the original split, so the project stopped before modeling, preserved v1 and regrouped on final model inputs.

## 2:00–3:15 — Explore

Open `notebooks/02_explore.ipynb` and show target prevalence (19.898%), no missing training values, key distributions and the synthetic identity diagnostic. Clarify that correlations are descriptive and not feature-availability proof.

## 3:15–4:30 — Modify

Show `artifacts/modify/feature_contract.json`: seven included current-row fields and exclusions for ID/target, unresolved `PitStop`, ambiguous derived fields and synthetic identity labels. Explain that preprocessing is inside the model pipeline and exact whitelisted duplicates are grouped.

## 4:30–6:00 — Model

Show the three candidate models, group-aware CV and validation table. Explain why accuracy can mislead with a roughly 20% positive class and why histogram gradient boosting was selected by validation ROC-AUC. Show the model lock and its hash before showing assessment results.

## 6:00–7:30 — Assess

Show `notebooks/05_assess.ipynb` and the held-out metrics: ROC-AUC 0.9077, average precision 0.6960, log loss 0.2971 and Brier 0.0923. Discuss the 95% group-bootstrap ROC-AUC interval 0.9054–0.9100, highest-decile underprediction and small WET slice. State that exact-duplicate group bootstrap does not address unknown generator dependence.

## 7:30–8:30 — Local scoring demo

Launch the Streamlit app, enter a sample current-lap row and show the probability. Point out the synthetic-data notice, checksum validation and local-only status. Do not present it as a production or real-race recommendation.

## 8:30–9:30 — Reproducibility and remaining review

Show the phase reports, executed notebooks, model/assessment artifacts and Medium article draft in `SEMMA/`. Disclose that actual Claude/GPT-5 critique rounds, student manual verification, clean Colab execution, publication and video evidence are still pending. Add the real GitHub and Medium URLs only after those actions are actually complete.
