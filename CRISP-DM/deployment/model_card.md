# Model card — NBA historical home-win probabilities

Model: seven-leaf histogram gradient boosting, 150 iterations, learning rate 0.05, L2 regularization 10, seed 42. Median imputation is included in the serialized pipeline. Version: `cf5655a8abc1f2f436b53102939730fe3205416214878a61ea235f68d3bae00f`.

Intended user: an analyst learning from historical matchup probabilities. Intended use: replay the held-out 2021–22 regular-season schedule with prior-date team performance features. Unsupported uses: current-season predictions, betting profitability claims, lineup/injury effects, causal strategy recommendations, and arbitrary hypothetical matchups.

Source: Nathan Lauga's selected Kaggle NBA Games snapshot, downloaded 2026-11-09. See Phase 2 fingerprints for exact identity. Training includes 21,508 retained pre-test games through 2021-05-16; final evaluation covers 1,230 games from 2021-10-19 to 2022-04-10.

Inputs: the explicit 19-predictor contract, based on five-/ten-game form differences, seasonal win-rate differences, history availability, schedule-derived rest and quarantine gaps. Historical state updates only after all games on a date have received their features. Season histories reset. Neither current-game outcomes nor identities/provenance columns enter the classifier.

Outputs: home- and away-win probabilities summing to one, historical cutoff, training end, source context and model fingerprint. There is no individual confidence interval or guarantee. Binary diagnostics use threshold 0.50.

Final test: log loss 0.650748 (baseline 0.693674), Brier 0.228647, AUC 0.672266, accuracy 63.74%. Relative loss improvement is 6.19%. The paired ISO-week bootstrap interval for baseline-minus-model loss is [0.021611, 0.064485], conditional on the documented resampling assumptions. Calibration is imperfect: the 0.8–0.9 bin averages 84.54% predicted probability and 73.28% observed home wins.

Limits: historical and potentially retrospectively revised data; missing injuries/rosters/venue context; neutral-site home designation; quarantined conflicting records; atypical COVID-era validation; sparse high-probability bins; overlapping team slices and residual temporal dependence. Four team slices underperformed the baseline. These outcomes do not establish uniform reliability or current-season transportability.

Integrity: verify frozen hashes before loading. Do not load arbitrary pickle/joblib uploads. Runtime versions are recorded in the Phase 4/6 dependency locks. Local tests establish saved-prediction parity and basic interaction behavior; human usability and clean Colab verification remain pending. Claude/GPT-5 review responses have not been obtained. Public deployment, publications, and video recording are not claimed.
