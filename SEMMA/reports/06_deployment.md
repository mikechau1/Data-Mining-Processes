# Scoring demonstration and deployment handoff

The assignment asks for an operational artifact after SEMMA. This project supplies a local Streamlit demonstration and a batch CSV scorer using the frozen pipeline. This is the delivery step following SEMMA Assess; it is not an additional SEMMA phase.

## Interface

`deployment/app.py` requests the seven approved current-row inputs and displays the model's probability of `PitNextLap=1`. The screen identifies the synthetic-data limitation and the assumed end-of-current-lap boundary. `deployment/score.py` supports batch scoring and adds the probability, a descriptive 0.5 flag and a caution string. It checks the model SHA-256 against the frozen lock and rejects missing, unknown or out-of-range inputs.

Run locally from the repository root:

```powershell
& '.venv-win/Scripts/python.exe' -m streamlit run SEMMA/deployment/app.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false
```

Batch example:

```powershell
& '.venv-win/Scripts/python.exe' SEMMA/deployment/score.py --input SEMMA/deployment/example_input.csv --output SEMMA/deployment/example_scored.csv
```

## Verification

Four local scoring tests passed: deterministic probability range, missing-feature rejection, range validation and unknown-compound rejection. This test evidence does not equal a clean Colab execution, public hosting, or a human usability review.

## Operational requirements before real use

This demonstration is not approved for live race operations. A real service would first need representative, licensed, real-event data; verified feature timing; chronological/event-disjoint evaluation; strategy stakeholder review and cost-based thresholds; service security; monitoring for drift, calibration and subgroup failures; and an explicit rollback/retraining policy. The current artifact is local and educational only.
