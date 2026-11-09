# Structure cleanup

Analysis modules moved to `src/`, workflow helpers to `scripts/`, behavioral tests to `tests/`, and environment locks to `requirements/`. Deployment code, data, fitted models and scientific artifact locations remain stable. The root README is now a concise navigation and command guide.

Updated project-root resolution, direct-test imports, notebook-builder inputs, execution-helper outputs, documentation commands/links and the deployment manifest. Notebook prose paths were updated while historical outputs were retained. The deployment notebook was regenerated and re-executed so it materializes tests into the new `tests/` folder. Obsolete root Python caches were removed.

Verification: 14 behavioral tests passed; six notebook builders were exercised in memory; Python syntax, saved notebook schemas and local Markdown link targets passed; frozen model/contract/selection/evaluation hashes stayed unchanged. The updated deployment notebook passed seven code cells with zero errors. The local app health endpoint continued to return HTTP 200.

No model retraining, final-test reselection or scientific-result changes occurred. Original human/Colab/external-critique/publication requirements remain pending.
