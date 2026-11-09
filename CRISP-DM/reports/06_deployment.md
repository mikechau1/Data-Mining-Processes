# Phase 6 — Deployment

Date: 2026-11-09. Status: local scoring service and Streamlit app implemented; automated service/UI tests and temporary HTTP smoke check passed. Public hosting, student usability checks, clean Colab execution and actual external review cycles are pending.

## 6.1 Plan deployment

Deliver a historical matchup-preview tool for the analyst scenario defined in Phase 1. Scope is the 1,230 held-out 2021–22 regular-season games. The frozen model was trained before those dates; rejecting earlier dates avoids presenting predictions for games already used to fit this model as honest pregame forecasts.

The deployment consists of `deployment/score.py`, a reusable scoring class and CLI, and `deployment/app.py`, its Streamlit front end. Both use the same complete fitted pipeline. This local Python path is sufficient for the academic deployment demonstration; public hosting is a separate incomplete deliverable rather than an implied production release.

Startup validates the frozen selection, model, feature contract, test features and manifest against recorded fingerprints. Optional team names come from the verified source snapshot. The app loads the pipeline once into a cached, lock-protected service. The service selects only contract-listed features in fixed order. Current-game outcomes remain excluded from the prediction vector.

Deployment procedure and pinned direct dependencies are in [the runbook](../deployment/README.md). Start the service on 127.0.0.1, open the app locally, select a supported date and matchup, inspect probabilities and source context, and optionally reveal the result. Stop the process after use. External hosting has not been configured or tested.

## 6.2 Plan monitoring and maintenance

The demonstration app records successful requests with time, game IDs, elapsed time and model fingerprint in an ignored local JSON-lines log. Artifact failures stop startup. Invalid CLI input is rejected rather than coerced into a fabricated matchup. The UI's selectors constrain requests to the supported catalog. There is no central alerting system, ongoing production availability measurement, or automated retraining.

The student is the intended owner of local operation, verification records and the human walkthrough. Proposed maintenance checks include startup integrity, scoring errors, request latency and environment drift. A one-second sustained latency trigger is a proposed demo threshold, not a measured SLA. For a future live service, add rejected-request/error logging, calibrated drift thresholds and delayed-label evaluation on new data.

Rollback means stopping the app and restoring matching original model, metadata, lock and generated feature files as a unit, then rerunning verification. The opened final test cannot serve as an optimization target for a replacement model. A future refresh requires a new versioned experiment and untouched evaluation period.

## 6.3 Produce final report

The [final project report](final_report.md) links all six methodology sections and executed notebooks. The [model card](../deployment/model_card.md) specifies intended use, input contract, results and limits. The Medium article draft (publication materials are kept locally and excluded from this repository) and video script (publication materials are kept locally and excluded from this repository) explain the actual experiment and artifact trail. They are drafts, not published URLs or recorded videos.

The repository also includes source hashes, profiles, conflict reports, split manifests, feature contract, temporal tests, CV scores, frozen model files, locked final predictions, calibration/slice artifacts and runtime verification evidence. Raw and processed datasets remain excluded from Git while redistribution terms are unverified; all code to regenerate them is included. GitHub publication itself is pending.

Actual Claude/GPT-5 critiques and multiple revisions remain outstanding for every section. The prompt files are ready, but no response, score or approval is invented. Student verification and a clean Colab run are also separate requirements that automated local execution cannot satisfy.

## 6.4 Review project

The experiment met its proposed probability-improvement target on one held-out season: 6.19% lower log loss than a pre-test frequency baseline, with a positive week-cluster bootstrap interval. Its practical limits are equally important: imperfect calibration, four weaker team slices, incomplete early-season histories, absent lineup/venue data, and retrospective-source uncertainty.

The main process lesson is that temporal availability governs the model design. Raw same-game box scores could answer the winner question trivially after the game; useful pregame features require explicit date-atomic histories and source provenance. Quarantine and separate schedule history prevent ambiguous statistics from silently entering form features while preserving known rest context.

The local app closes the implementation loop from the original analyst question to usable historical inference. It does not close the assignment's human review and publication loop. Final acceptance remains conditional on the student checking code/results, running Colab, conducting actual external critique/revision rounds, verifying licensing, publishing the repository and article, and recording/uploading the walkthrough.

## Validation and evidence

Four automated deployment tests passed: every one of 1,230 supported predictions matches locked evaluation within absolute tolerance 1e-12; invalid IDs/dates/matchups are rejected; a modified model is rejected before loading; and Streamlit AppTest passes date selection, matchup scoring and explicit result reveal. Both probabilities and cutoffs are checked. The test response does not expose the target field.

A temporary loopback Streamlit process returned HTTP 200 for health and root-page requests and was stopped afterward. A separate local preview was then started on 127.0.0.1:8501 and passed its health check. AppTest validates interaction behavior without a browser; no screenshot-based browser layout review or student usability test is claimed. The deployment notebook passed seven code cells in a fresh local kernel, with zero errors and all four deployment tests passing. Local evidence remains distinct from a clean Colab run.

Sources: [Streamlit AppTest](https://docs.streamlit.io/develop/api-reference/app-testing/st.testing.v1.apptest), [resource caching](https://docs.streamlit.io/develop/api-reference/caching-and-state/st.cache_resource), and [scikit-learn persistence guidance](https://scikit-learn.org/stable/model_persistence.html).
