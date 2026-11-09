# Uploaded competition snapshot

The user supplied `train.csv`, `test.csv` and `sample_submission.csv` on 2026-11-09. Source SHA256 hashes, measured row counts, schema profiles and frozen partitions are recorded under `artifacts/sample/`. Raw files stay excluded from Git.

The earlier unauthenticated download returned HTTP 401; that response remains historical acquisition evidence under `artifacts/acquisition/`. It is separate from the uploaded data. No credentials were used or shared.

Selected source: https://www.kaggle.com/competitions/playground-series-s6e5/data

Run `python SEMMA/src/sample_data.py` from the repository root to verify/reuse the frozen sampling outputs. Changes to source files or protocol are rejected; preserve the original experiment before creating a new version.
