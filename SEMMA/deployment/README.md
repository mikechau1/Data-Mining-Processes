# SEMMA local scoring demonstration

Install `../requirements/runtime.txt` plus Streamlit, then from the repository root run:

```powershell
& '.venv-win/Scripts/python.exe' -m streamlit run SEMMA/deployment/app.py --server.address 127.0.0.1 --server.port 8502 --server.headless true --browser.gatherUsageStats false
```

The interface accepts the seven frozen feature fields and reports the frozen model's probability. `score.py` also supports batch CSV input/output:

```powershell
& '.venv-win/Scripts/python.exe' SEMMA/deployment/score.py --input SEMMA/deployment/example_input.csv --output SEMMA/deployment/example_scored.csv
```

The model checksum is checked against the pre-assessment lock. Inputs must have valid numeric ranges and a recognized compound. The app explains the synthetic-data limitation on screen. It is a local demonstration; no public deployment, access control, production monitoring or real telemetry integration has been completed.
