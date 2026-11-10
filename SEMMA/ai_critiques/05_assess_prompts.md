# Assess — two external critique rounds (not yet run)

Use an actual Claude or GPT-5 session; the expert persona below is role-play. Preserve real model identity.

## Round 1

Act as a world-renowned speaker, award-winning author and authority on SEMMA, sports model evaluation and calibration. Review the frozen model lock, `src/assess_data.py`, `reports/05_assess.md`, `assessment_results.json`, `assessment_predictions.csv`, calibration figure and lock hashes. Check one-time assessment integrity, metrics for a 19.9% target, constant-prior baseline, threshold interpretation, paired exact-feature-group bootstrap, calibration gap, subgroup sizes, uncertainty claims, assessment leakage and synthetic-data limits. Identify mistakes and prioritized improvements, score 1–10, and do not invent calculations or independent execution.

## Round 2

Compare the exact first review packet and response with revisions and the locked assessment outputs. Verify each change, identify calculation or interpretation regressions, scrutinize the bootstrap assumptions and small WET slice, and suggest remaining corrections. Give a revised score. Do not propose post-assessment tuning as if it were confirmatory evaluation.

Store real prompts/responses, model/version/date, hashes, decisions and verification evidence in a versioned review folder. No external response is currently recorded.
