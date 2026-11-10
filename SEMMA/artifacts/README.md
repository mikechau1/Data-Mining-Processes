# SEMMA artifacts and Git tracking

Compact contracts, summary tables, model selection, fitted model, assessment metrics, figures and verification records belong in the repository. Raw and processed competition CSVs are excluded. The large row-level partition manifest and per-row prediction CSVs remain local because they are regenerable and disproportionately large; their exact source/split/model hashes are stored in the compact JSON contracts and lock files. Recreate them only from the user-supplied source snapshot and documented scripts.

The v1 partition backup is retained locally for audit; the v2 contract is the final feature-aware partition. Do not claim that ignored row-level CSVs are included in the remote repository.
