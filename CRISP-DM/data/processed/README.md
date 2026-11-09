# Generated modeling data

Run `python CRISP-DM/src/prepare_data.py` from the repository root after Phase 2 acquisition/audit. This regenerates the three split-specific feature CSVs. Raw and processed rows are excluded from Git pending license verification. The contract and lineage hashes are in `artifacts/phase03/feature_contract.json`.

Only `feature_columns` in that contract may enter a model. Treat blank numeric fields as missing and fit imputation/scaling inside training folds. Target, IDs, dates and provenance columns are metadata.
