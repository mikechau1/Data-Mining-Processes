# Phase 1 — Business Understanding

Version: 1.0. Date: 2026-11-09. Status: draft for student and external AI review. No experimental findings are asserted. The analyst persona below is an explicit project scenario, not an interviewed stakeholder or an NBA client.

## 1.1 Determine business objectives

### Background and stakeholders

A sports analyst preparing a matchup preview needs an interpretable estimate of uncertainty about a game's outcome. A consistent historical model can supply an initial home-win probability for review and comparison with a simple baseline. It cannot establish causal effects of coaching decisions or guarantee an individual game's result.

The student is the project owner and accountable verifier. The hypothetical analyst is the intended end user. The instructor evaluates methodological completeness. The AI assistant supports implementation and writing; an actual Claude or GPT-5 session must supply the assignment's external critiques. No commercial sponsor, steering committee, financial commitment, or stakeholder interview is claimed.

### Business objective and workflow

Produce a reproducible, auditable matchup preview using only information available before the game date. The analyst selects an eligible historical matchup, views both teams' win probabilities and recent historical context, and decides how to describe the matchup's uncertainty in a preview. A probability of 0.60 means an estimated 60% home-win chance, not a guarantee or a betting recommendation.

The first deployment replays games in the dataset. It must display the data cutoff and reject requests beyond supported history rather than imply access to current rosters, injuries, or schedules.

### Business success criteria

Proposed academic acceptance criteria, set before modeling:

- Every displayed prediction has a matchup, game date, source-data cutoff, model version, and explicit home/away orientation.
- An analyst can obtain and interpret a historical prediction using the documented workflow. The student will record a walkthrough and a small manual usability check; usability is currently untested.
- Held-out chronological evaluation reports whether probabilities improve on a historical home-win baseline. If they do not, deliver an honest negative result and retain the baseline as the recommended predictor.
- The full pipeline runs from documented source acquisition through saved outputs in a clean Colab session, with evidence recorded by the student.
- All six CRISP-DM phases and required deliverables are traceable, including limitations, critique responses, and monitoring responsibilities.

There is no estimated revenue or return on investment: this dataset and scenario do not supply adoption, analyst-time, or financial-outcome evidence.

## 1.2 Assess the situation

### Resources and inventory

The selected Kaggle data card describes `games.csv`, `games_details.csv`, `players.csv`, `ranking.csv`, and `teams.csv`. Local files, their versions, row counts, dates, license terms, and schemas still require inspection. Use `games.csv` as the initial dependency; `teams.csv` may provide display labels. Player and ranking tables are optional and should be added only when their historical availability and join semantics are established.

Tools: Python and Google Colab, with pandas, scikit-learn, matplotlib, and joblib planned. A lightweight Streamlit demonstration is an option for deployment. A CPU-first workflow keeps the project feasible on a free runtime. Package versions will be recorded after a successful clean run rather than guessed in advance.

### Requirements and constraints

- The unit of analysis is one completed NBA game; the proposed label is 1 for a home win and 0 for an away win. Verify the actual label field and agreement with final scores in Phase 2.
- Intended scope is regular-season games. Verify whether season type can be reliably identified; if it cannot, document a mixed-game scope and update the protocol before modeling. Do not silently call all rows regular-season games.
- Dates without reliable tipoff times require a conservative cutoff: features for date D may use outcomes only from dates strictly earlier than D. Same-day results are excluded even if a row sort places them first.
- Missing injury reports, lineup availability, travel context, and market odds limit the questions we can answer. Team IDs describe franchise identity but do not establish roster continuity.
- Record data version, download date, checksums, exclusions, and source attribution. Verify redistribution terms before committing raw files to GitHub.
- No deadline or paid compute budget has been supplied. Effort estimates in the plan are provisional planning estimates.

### Assumptions to verify

A1: Game identifiers and team/date fields allow unique matchups. A2: Final scores and labels are mutually consistent. A3: There is enough dated history for chronological validation and a substantial untouched test period. A4: Historical features can be reconstructed without later information. A5: The downloaded snapshot has sufficient season coverage. Phase 2 must record a pass, failure, or scope change for each assumption.

### Risks, contingencies, and costs

- Outcome leakage: high likelihood without controls; invalidates evaluation. Exclude current-game outcomes, shift historical aggregates, and audit contributing dates. Rebuild features if any violation appears.
- Snapshot ambiguity or partial seasons: medium likelihood; may require 2–4 extra hours. Measure coverage before choosing boundaries; use an explicit date holdout if complete seasons are unavailable.
- Game-type ambiguity: medium likelihood; may require 2–4 hours. Verify source metadata; otherwise narrow claims to the identifiable scope.
- Historical drift and unusual seasons: medium likelihood; reduces transportability. Report results by season and document disrupted or neutral-site contexts when identifiable. Restrict demo claims to historical replay.
- Colab/runtime or dependency failures: medium likelihood; allow 2–4 hours. Keep CPU baselines and save intermediate artifacts with versions.
- External critic access: unresolved dependency. Prepare exact prompts and source versions; obtain genuine responses before claiming this assignment requirement is complete.

Primary costs are student review time, runtime use, and possibly external AI access. Benefits are a reusable workflow and methodological learning; neither monetary benefits nor time savings have been measured.

### Terminology

Pregame cutoff: latest eligible source date. Home-win probability: model estimate for the team designated home in the source. Baseline: a simple predictor fitted only to past training data. Calibration: agreement between predicted probabilities and observed frequencies. Leakage: use of information unavailable at prediction time. Historical replay: reconstructing a past prediction under a declared information boundary.

## 1.3 Determine data mining goals

### Technical problem and inputs

Estimate P(home win | information before the game date) as a binary probabilistic classification problem. Candidate predictors are differences in prior win rates, rolling scoring/allowed-scoring averages, historical point differential, and rest days. These are proposed features, not demonstrated signals. Evaluate short and longer rolling windows using training/validation data only.

Current-game scores, shooting statistics, player box scores, game status revealing completion, and same-day end-of-day rankings cannot be model inputs for that game. Outcome columns may be used to define labels and to construct strictly lagged histories for later games. The feature pipeline must maintain this distinction.

### Baselines and model selection

Compare a constant training home-win-frequency probability, an always-home classification baseline, and logistic regression. Consider a tree-based model only after the simple pipeline passes leakage and chronological validation checks. The always-home baseline evaluates classification accuracy; it is not used as a probability baseline with probabilities exactly 0 or 1 for log loss.

### Validation protocol

Inspect coverage first, then freeze exact train, validation, and final-test boundaries in a versioned configuration. Preferred design: reserve the latest complete season as final test, the preceding complete season for validation, and earlier history for training; use expanding chronological folds within pre-test data if feasible. Never randomly mix later games into earlier training folds.

Do not inspect final-test performance while choosing algorithms, rolling windows, calibration methods, or thresholds. After freezing the procedure, optionally refit on all pre-test data and evaluate the test once. During sequential test replay, prior test-date outcomes may update historical team features after they would have become available; model parameters remain frozen. This evaluates daily updating and must be described explicitly. All test games on the same date use the same prior-date information boundary.

Fit learned preprocessing and calibration only on eligible training data. Use 0.50 as the default class threshold; any alternative must be selected before final testing. Early-season games with insufficient history receive documented training-derived fallback values and missing-history indicators; investigate a warm-up sensitivity analysis.

### Data mining success criteria

Primary metric: log loss, compared with the training-frequency probability baseline on identical held-out games. Proposed useful-improvement target: at least a 2% relative reduction, calculated as (baseline loss - model loss) / baseline loss. This threshold is an academic design choice, not a measured result or an instructor requirement.

Report Brier score, calibration curves, ROC-AUC, accuracy, and confusion matrix as complementary diagnostics. Examine season and team slices with sample sizes. Report uncertainty for paired loss differences using date/week blocks rather than treating every game as independent; the resampling design and its limitations must be documented before final testing. Improvement with an interval crossing zero is inconclusive, even if the point estimate passes 2%.

Technical validity requires zero identified feature-cutoff violations, explicit exclusion counts, consistent training/inference transformations, and reproducible outputs. A valid, unsuccessful model remains an acceptable scientific finding; do not alter the target after observing test results.

## 1.4 Produce the project plan

See [the sequenced plan](project_plan.md). Phase 1 exits when the student reviews this scope, assumptions and metrics are explicit, and genuine external critique/revision evidence is recorded. Phase 2 may begin acquisition and profiling while those reviews are pending, but Phase 1 must not be marked externally reviewed.

Initial technique assessment: tabular probabilistic classification fits the available game-summary structure; interpretable baselines precede complexity. Historical validation takes priority over optimizing a random-split score. Deep learning and live feeds are outside the initial scope.

## Sources and verification status

- [Selected Kaggle data card](https://www.kaggle.com/datasets/nathanlauga/nba-games): source selection and advertised file roles; actual file contents unverified.
- [IBM: determining business objectives](https://www.ibm.com/docs/en/spss-modeler/19.0.0?topic=understanding-determining-business-objectives): business goals and acceptance criteria.
- [IBM CRISP-DM guide](https://www.ibm.com/docs/en/SS3RA7_19.0.0/pdf/ModelerCRISPDM.pdf): methodology reference for the four Business Understanding task groups.
- [Course slides](https://docs.google.com/presentation/d/1NozxdUtcAWOBq-VVkrJwy5mK4EHAjR1vhhbF50APS8c/edit): supplied by the assignment; retrieval failed, so alignment with slide-specific subtasks remains pending.

All numerical targets, stakeholder scenarios, design decisions, and effort estimates above are project proposals, not facts derived from the source pages.
