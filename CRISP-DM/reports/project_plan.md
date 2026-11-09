# CRISP-DM analysis plan

Created 2026-11-09. Owner/requestor: student. Delivery date: not supplied. Status: Phase 1 drafted. Estimates are student effort, not measured execution times.

## Business question

Can historical pregame team information provide better NBA home-win probabilities than a simple historical home-win baseline for an analyst's matchup preview?

## Sequenced work and dependencies

1. Business Understanding — define user decision, success criteria, assumptions, and scope (3 hours). Output: Phase 1 report. Draft available; external review pending.
2. Data Understanding — acquire the selected Kaggle snapshot; inventory files, checksums, dates, labels, game types, nulls and duplicates (4 hours). Output: source manifest, data-quality report, and evidence for assumptions A1–A5. Acquisition is the next action.
3. Data Preparation — construct strictly prior-date features, freeze chronological partitions, audit joins and exclusion counts (6 hours). Output: feature dictionary, reproducible pipeline, split manifest, leakage checks. Requires Phase 2's schema and coverage findings.
4. Modeling — evaluate the historical baseline, logistic regression, and a tree candidate using only pre-test data (5 hours). Output: validation experiment log and frozen selection procedure. Requires validated features.
5. Evaluation — evaluate the frozen predictor once on the final period; assess calibration, uncertainty, slices, and business acceptance (4 hours). Output: final metric artifacts and go/no-go decision. Requires the frozen model and untouched test outcomes.
6. Deployment — implement historical replay scoring, validate inputs, save model/preprocessing metadata, and specify monitoring and maintenance ownership (4 hours). Output: usable demonstration and deployment guide.
7. Delivery — finish methodology report, genuine external critique cycles, clean Colab execution evidence, Medium draft, video script/recording, and repository link checks (8 hours).

Base estimate: 34 hours. Fifteen percent contingency: 5.1 hours. Total: approximately 39 hours, plus external access/publication delays. Revise after profiling. No calendar completion date is promised.

## Answerable sub-questions

- What dates and seasons does the snapshot cover? Inspect the game-date and season fields in `games.csv`; contents unknown until downloaded.
- What fraction of eligible games are home wins? Aggregate validated labels; available after Phase 2 filtering.
- Are outcomes reconstructible and unique? Check identifiers and score/label agreement; schema not yet verified.
- Does prior team performance improve validation log loss? Compare a fitted baseline and model on a frozen chronological validation set.
- Are final-test probabilities reliable across seasons and teams? Compute paired losses, calibration and sample-size-aware slices after model freeze.
- Can a user reproduce a historical prediction? Run a saved-pipeline historical replay and manually verify feature cutoffs.

## Milestones and evidence

M1: Phase 1 scope draft (available). M2: source files acquired and audit executed; Phase 2 draft available, student and external review pending. M3: chronological partitions frozen; 19 historical features built with cutoff assertions and four behavioral tests passing; Phase 3 draft available, student/external review pending. M4: six model configurations compared chronologically, seven-leaf boosting selected, complete pipeline refitted on pre-test data and saved; student/external review pending. M5: frozen final test evaluated and locked; technical criteria pass, calibration/slice limitations documented; student/external review pending. M6: local historical app implemented and tested, deployment notebook executed, report/article/video drafts prepared; public hosting, student verification, genuine critiques and publications remain pending.

## Scope boundaries

Live predictions, betting profitability, player-level injury modeling, causal coaching recommendations, and production service guarantees are outside the initial project. Other selected datasets belong to SEMMA and KDD and will not be silently substituted for this source.

## Manual verification responsibilities

The student must run all notebook cells in a clean Colab runtime, inspect a hand-computed historical feature example, confirm date boundaries and label semantics, independently recalculate a small set of metric examples, test invalid deployment inputs, and record outputs/screenshots. Agent checks support this process but do not satisfy a claim of student manual review.
