# Modify — two external critique rounds (not yet run)

Use an actual Claude or GPT-5 session. Attach the exact file versions named below. Preserve the full response and model identity; the persona is role-play and does not assert actual credentials.

## Round 1

Act as a world-renowned speaker, award-winning author and authority on SEMMA and leakage-aware sports analytics. This is a review persona only; state your real model/version. Critique `reports/03_modify.md`, `src/modify_data.py`, `artifacts/modify/feature_contract.json`, `artifacts/modify/reduced_duplicate_audit.json`, `artifacts/modify/partition_revision.json` and the v1 backup. Check prediction-boundary logic, exclusion rationale, imputation/encoding, fold-local fitting, group-hash collision/version risks, the discovered 995 cross-partition duplicate groups, whether the resplit occurred before fitting/assessment, and remaining duplicate/latent dependence risks. Identify factual/code errors and unsupported claims; give prioritized corrections and a 1–10 score. Do not invent execution or domain documentation.

## Round 2

Compare the exact initial Modify version, your first response, the revision/diff and current artifacts. Verify each proposed fix from evidence. Look for new problems, especially hash behavior and pandas version pinning, correct final split integrity and claims about end-of-lap availability. Give remaining concrete edits and a revised 1–10 score. Do not claim independent execution unless you performed it.

Save exact prompt, response, model/version/date, reviewed hashes, accepted/rejected recommendations with reasons, and verification output in a new versioned subfolder. No external response is currently recorded.
