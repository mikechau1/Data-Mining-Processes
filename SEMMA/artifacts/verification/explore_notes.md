# Actual-data verification

The user supplied the three selected competition CSVs. Their observed row counts are 439,140 labeled rows and 188,165 scoring/submission rows. Structural checks passed and source hashes are recorded in the sampling contract. The data was not substituted with fixtures or external predictions.

Frozen partitions: 263,484 training, 87,828 validation, 87,828 labeled assessment. Exact full-feature duplicate groups: zero. Training contains 52,429 pit rows (19.898%). Assessment target relationships and scores have not been explored.

Sample executed four code cells and Explore executed five in fresh local Jupyter kernels, with zero errors. Five synthetic sampling tests also passed. Training counts agree between Sample and Explore artifacts. The exploration code verifies its training fingerprint and does not load validation, assessment or competition scoring files.

Both training figures were visually checked for readable axes, legends, units and source captions. Initial training range checks and missingness checks found no flagged values. Synthetic identity cardinalities prevent a claim of verified real-driver/race chronology. Feature timing remains a documented modeling assumption, with ambiguous fields deferred from the initial conservative whitelist.

This is local automated evidence, not student manual verification, a clean Colab run or a genuine Claude/GPT-5 critique. Those requirements remain pending. The original pre-upload Sample draft and earlier HTTP 401 evidence are retained as history rather than current blockers.
