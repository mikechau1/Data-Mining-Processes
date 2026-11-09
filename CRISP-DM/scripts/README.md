# Workflow helpers

Scripts resolve the CRISP-DM project root from their own location.

- `build_phase01_notebook.py` through `build_phase06_notebook.py` build phase notebooks from versioned reports/source. Builders clear saved outputs; use only when intentionally updating a notebook.
- `execute_phase02.py` through `execute_phase06.py` execute a notebook in a fresh local Jupyter kernel and record evidence.
- `verify_phase06.py` runs deployment tests and starts/stops an isolated local HTTP smoke server.
- `verify_structure.py` checks source syntax, all six notebook builders in memory, local documentation links, frozen artifact hashes and the full behavioral test suite. It does not retrain or overwrite saved notebooks.

Do not rerun Phase 4 model selection after opening the final test. Saved pre-test outputs remain part of the original experiment. Phase 5/6 verification uses the frozen artifact and cached evaluation.
