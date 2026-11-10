# Sports data science methodologies

Three separate CMPE255 sports data science projects demonstrate how different methodologies guide an analysis from a well-scoped question through findings and a practical demonstration. Each methodology uses its own dataset and problem type.

| Methodology | Project and question | Dataset | Medium article | YouTube video |
|---|---|---|---|---|
| CRISP-DM | [NBA game winner prediction](CRISP-DM/README.md) · Estimate pregame home-win probabilities from prior game history. | [NBA Games](https://www.kaggle.com/datasets/nathanlauga/nba-games) | [Article draft](CRISP-DM/publication/medium_article.md) | Not published yet · [video script](CRISP-DM/publication/video_script.md) |
| SEMMA | [F1 next-lap pit prediction](SEMMA/README.md) · Classify whether a row is labeled as a pit stop on the next lap. | [Kaggle Playground Series S6E5](https://www.kaggle.com/competitions/playground-series-s6e5/data) | [Article draft](SEMMA/publication/medium_article.md) | Not published yet · [video script](SEMMA/publication/video_script.md) |
| KDD | [NBA player archetype discovery](KDD/README.md) · Discover broad statistical styles among historical player-seasons. | [NBA Players Stats Since 1950](https://www.kaggle.com/datasets/drgilermo/nba-players-stats) | [Article draft](KDD/publication/medium_article.md) | Not published yet · [video script](KDD/publication/video_script.md) |

The Medium articles are local drafts, and no YouTube video URLs are recorded yet. Each project also has a consolidated [CRISP-DM](CRISP-DM/notebooks/video_walkthrough.ipynb), [SEMMA](SEMMA/notebooks/video_walkthrough.ipynb), or [KDD](KDD/notebooks/video_walkthrough.ipynb) walkthrough notebook with presenter cues. The walkthrough notebooks contain saved outputs from separate phase or stage runs; combined sequential execution is not claimed.

## What each project demonstrates

- **CRISP-DM** — Business Understanding, Data Understanding, Data Preparation, Modeling, Evaluation and Deployment. It builds strictly historical pregame features and evaluates a frozen NBA home-win model on a chronological holdout. Its local demonstration is for historical matchup replay, not current-season prediction.
- **SEMMA** — Sample, Explore, Modify, Model and Assess. It compares models using an explicit seven-feature prediction boundary and an untouched assessment partition. The Kaggle competition rows are synthetic, so the results do not establish real-race forecasting or pit strategy value. A local scoring demo follows the five SEMMA stages as a delivery artifact.
- **KDD** — Selection, Preprocessing, Transformation, Data Mining, and Interpretation/Evaluation. It reconciles player-season records, creates season-relative statistical features, and clusters historical NBA seasons into broad profiles. These exploratory clusters are not player rankings or validated scouting recommendations.

## Project materials

Each methodology folder contains its phase or stage reports, notebook(s), analysis artifacts, publication drafts, and a project README. Deployment or scoring demonstrations are included where applicable. Review each project's submission checklist for what has been completed and what still needs student verification or publication.

## Project status

- [CRISP-DM: NBA game winner prediction](CRISP-DM/README.md) — locally executed notebooks, audit artifacts, fitted pipelines, locked evaluation and historical scoring demonstration are in the project folder.
- [SEMMA: F1 next-lap pit prediction](SEMMA/README.md) — five stages, final notebooks, locked assessment and local scoring demo completed on the uploaded synthetic competition data. Independent Claude/GPT-5 critiques, student review and clean Colab execution remain pending.
- [KDD: NBA player archetype discovery](KDD/README.md) — five-stage workflow, source audit, evaluated clustering, historical explorer and delivery drafts prepared. Student verification and clean Colab execution remain to be documented.

Raw and processed data stay excluded from Git pending redistribution checks. Each project's checklist records its delivery evidence; the student's latest completion status takes precedence over older saved status notes.
