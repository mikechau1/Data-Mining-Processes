# KDD: NBA player archetype discovery

Created 2026-11-09. Requestor: student. Delivery date: not supplied.
Status: source acquired; selection audit in progress.

## Research question

Can season-level NBA performance statistics reveal stable, interpretable playing-style groups that help a basketball analyst compare historically similar player-seasons?

The observation is a player-season, not a career or an individual team stint. Archetypes describe statistical similarity. They do not establish player quality, tactical interchangeability, or causal effects. This is unsupervised discovery: position is an interpretation aid, not a target or an input.

## KDD sequence and dependencies

1. Selection (3 hours): inventory and hash the Kaggle files; establish season coverage, missingness, duplicate keys and traded-player representation. Select an adequately measured population before clustering. Depends on source access, now confirmed by download.
2. Preprocessing (4 hours): remove separator rows; reconcile aggregate and team-stint records; quarantine ambiguous identities and invalid totals; apply and audit participation thresholds. Depends on the selection audit.
3. Transformation (3 hours): derive interpretable per-minute rates and shot mix; inspect missingness and redundancy; normalize within season to reduce era effects; save a feature contract. Depends on a unique eligible player-season table.
4. Data mining (4 hours): compare a prespecified small K-means range, examine alternative structure, and record random seeds, internal metrics and small-cluster warnings. Depends on frozen feature definitions.
5. Interpretation/evaluation (4 hours): inspect centroids and representative seasons; measure refit stability and sensitivity to participation thresholds; use position only after fitting. Reject unsupported archetype labels. Depends on model candidates.
6. Demonstration and delivery (6 hours): build a historical player-season similarity explorer; prepare a reproducible notebook, report, critique prompts, article and walkthrough drafts. Depends on evaluated clusters.

Base estimate: 24 student hours; 15% contingency: 3.6 hours; approximately 28 hours plus external review/publication delays. These are planning estimates, not execution evidence.

## Answerable sub-questions

- Which files, seasons and fields are actually present? File manifest and season coverage audit.
- Can each player-season be identified without double counting trades? Duplicate-key and TOT/stint audit.
- Which seasons support a common style feature set? Season-level missingness and availability checks.
- Do groups persist across seeds and resampling? Adjusted Rand agreement on a common reference population.
- Are results driven by playing time or era? Rate features, season normalization and threshold sensitivity.
- Can an analyst explain a group and inspect comparable seasons? Centroid profiles, representative records and a similarity demonstration.

## Risks and decisions

- Historical missingness (high probability, 2–4 hours): restrict the main cohort to a common-statistics era; do not impute unavailable historical statistics as zero.
- Trade double counting (high probability, 2–3 hours): prefer a verified TOT aggregate; reject ambiguous multi-stint groups without an aggregate rather than averaging percentages.
- Name collisions (medium probability, 2–4 hours): do not join biographies solely by name; quarantine ambiguous player-season keys. Names alone do not support career identity claims.
- Participation bias (high probability, 2 hours): report exclusions and compare alternate minute thresholds. Findings apply to retained players, not every NBA participant.
- Weak cluster separation (medium probability, 3–4 hours): report continuous/hybrid roles and uncertainty; do not force familiar basketball labels onto unsupported groups.
- Licensing and external deliverables (unknown delay): retain raw data locally; verify permissions before public redistribution. Real external critiques, student checks, clean Colab execution and publication require their own evidence.

## Scope

Use the selected `drgilermo/nba-players-stats` Kaggle snapshot. No live NBA integration, recruitment ranking, salary valuation or injury inference. Biography tables are inventoried but excluded from clustering and joins initially. Existing CRISP-DM files remain a separate completed student project.

## Reproducibility and acceptance

Save raw-file SHA-256 values, exclusion counts, feature definitions, dependency versions, seeds and generated outputs. Require unique player-season keys and finite model inputs. Inspect group size, silhouette, stability and basketball interpretation together; no single metric proves that true archetypes exist. Keep project execution distinct from independent student verification, external critique, Colab execution and public publication.
