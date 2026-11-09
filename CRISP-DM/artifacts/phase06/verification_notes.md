# Phase 6 verification

Local verification on 2026-11-09 passed four tests: parity for every one of 1,230 frozen evaluation predictions (absolute tolerance 1e-12); invalid/unsupported input rejection; modified-model rejection before deserialization; and Streamlit AppTest date selection, prediction display and explicit result reveal. Both probabilities sum to one, returned cutoffs precede the game date, and scoring responses do not include the target.

A temporary loopback server returned HTTP 200 for health and root and was stopped afterward. A separate local preview was then started on 127.0.0.1:8501; its health endpoint returned `ok`, HTTP 200. This is local hosting only, and availability depends on the preview process remaining running.

The deployment notebook executed all seven code cells in a fresh local Jupyter kernel with zero errors and reran the four deployment checks. It reused the original fixed-model evaluation, without model refitting. `notebook_execution.json` records the runtime; `verification.json` records the separate service/HTTP checks; `test_output.txt` contains actual test output. The full local dependency lock is `requirements/phase06-lock.txt` at the project root.

Limits: AppTest verifies behavior without a browser; browser screenshot review and human usability have not occurred. The clean Colab/upload branch has not been exercised. Actual Claude/GPT-5 critique/revision evidence, student verification, license/slide cross-checks and public repository/article/video publication remain pending. Drafts and scripts are not evidence of publication or recording.
