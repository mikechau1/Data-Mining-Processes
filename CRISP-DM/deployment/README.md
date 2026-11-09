# Run NBA Matchup Replay

This is a local Streamlit demonstration of the original frozen model on the held-out 2021–22 regular-season games. It is not a live NBA service. The interface shows pregame probabilities, prior-date context, and an optional historical result reveal.

## Start on this Windows workspace

From the repository root:

```powershell
& '.venv-win/Scripts/python.exe' -m streamlit run CRISP-DM/deployment/app.py --server.address 127.0.0.1 --server.port 8501 --server.headless true --browser.gatherUsageStats false
```

Open http://127.0.0.1:8501. Stop the foreground process with Ctrl+C. Public hosting has not been configured.

For a separate environment, install `deployment/requirements.txt`, acquire the fingerprinted source and regenerate the audit/features using the prior-phase notebooks. Preserve the original frozen selection and feature-contract bytes: their fingerprints are part of the artifact contract. The original model uses scikit-learn 1.9.1; do not silently load it under a different version.

Required runtime files are the frozen model, Phase 4 selection metadata, Phase 3 contract, Phase 5 evaluation lock, Phase 2 test manifest, and regenerated `data/processed/test_features.csv`. Team names are optional display labels from the fingerprinted `teams.csv`; without it the app uses IDs. Model loading accepts only the project's original fingerprinted artifact. Do not replace it with an untrusted joblib file.

## Command-line example

```powershell
& '.venv-win/Scripts/python.exe' CRISP-DM/deployment/score.py --game-id 0022100001
```

This returns the original Brooklyn-at-Milwaukee matchup, approximately 60.47% home-win probability, the 2021-10-18 information cutoff, 2021-05-16 training end, and the model fingerprint. This opening-day prediction has no same-season result history and is labeled accordingly in the app. It is an estimated probability, not a guarantee.

Only catalogued held-out games are supported. Invalid IDs, reversed/nonexistent matchups, future dates and dates from the model's training period are rejected. The interface selects valid dates and games rather than asking users to provide model features.

## Verification

`python CRISP-DM/scripts/verify_phase06.py` runs four service/UI tests plus a temporary loopback HTTP check, then stops the temporary server. Evidence is in `artifacts/phase06/verification.json`. Streamlit AppTest exercises interaction behavior; a browser screenshot review and student usability walkthrough have not been performed.

`notebooks/06_deployment.ipynb` reconstructs prerequisites, verifies the frozen scorer and runs interaction tests. It does not publicly host Streamlit inside Colab. Run the local app for a human walkthrough.

## Monitoring and maintenance

Successful scoring requests append timestamps, game IDs, model version and elapsed time to `artifacts/phase06/requests.jsonl`. This local runtime log is excluded from Git. No personal user data is requested. Invalid CLI requests return a nonzero exit and an actionable error; Streamlit selectors avoid unsupported requests. Startup fingerprint failures stop serving. There is no deployed central logging or alert service.

For the demonstration, the student owns restart, artifact integrity checks, and recording the walkthrough. At each start, verify the model/selection/contract/test fingerprints. Check the local request log and console errors during a demo session; restart from the verified environment if serving fails. A proposed operational alert is any fingerprint failure, repeated scoring errors, or sustained request latency above one second. That threshold is a proposed maintenance rule, not a measured SLA or installed alert.

For a future live service, log rejected requests and errors centrally, monitor latency percentiles and availability, monitor missing-history rates and probability distribution shifts, and evaluate log loss/calibration when delayed labels arrive. Define thresholds on new development data, not this opened test. Current features and snapshot do not authorize live predictions.

## Rollback and updates

If integrity or inference checks fail, stop the app; restore the original versioned model, contract, evaluation lock and matching generated data together, rerun verification, and restart. Do not mix artifacts from different runs. Keep the evaluated model unchanged. Any new model requires a separate experiment, data snapshot and untouched evaluation period. No automatic retraining is configured.

Before external hosting, verify source redistribution terms and package the required generated files privately as appropriate. No data-license verification or public-hosting claim is implied by local execution.
