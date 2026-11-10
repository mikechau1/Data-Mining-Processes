# External AI critique and revision evidence

**Status: required Claude/GPT-5 reviews remain pending.** This workspace has no connected critic tool. The prompts and this assistant's analysis are not represented as those external reviews. The world-renowned-author persona is role-play, not an assertion of real credentials.

Run two rounds for each phase (Sample, Explore, Modify, Model, Assess) and delivery. For every round, preserve the exact reviewed artifact versions and SHA-256 hashes, prompt, raw response, actual model/version/date, accepted and rejected findings with reasons, change log, revised version and verification evidence. Do not invent model identity, authority, scores, execution or responses.

## Stage prompts

- Sample: Round 1 and Round 2 prompts are below.
- [Explore prompts](02_explore_prompt.md)
- [Modify prompts](03_modify_prompts.md)
- [Model prompts](04_model_prompts.md)
- [Assess prompts](05_assess_prompts.md)
- [Delivery prompts](06_delivery_prompts.md)

## Sample round 1

Act as a world-renowned speaker, award-winning author and authority on SEMMA, sports analytics and principled statistical sampling. This is a review persona, not a claim of actual credentials. Identify your actual model/version.

Critique `reports/01_sample.md`, `reports/project_plan.md`, `src/sample_data.py`, `tests/test_sample_data.py`, and the v1/v2 sampling contracts, source profiles and manifests. Check population/estimand, synthetic-versus-real event semantics, source provenance, label/ID/schema validation, exact final-feature duplicate grouping, conflicting labels, stratification, partition revision timing, assessment integrity, unlabeled competition-test role and reproducibility. Separate unverified assumptions from measured facts. Return prioritized actionable findings and a 1–10 completeness score. Do not invent data statistics or claim execution you did not perform.

## Sample round 2

Using the same expert review persona, compare the exact original, your first critique, revision log and revised artifacts. Verify each resolution; identify regressions, unsupported claims, remaining omissions and any risk of adapting assessment after seeing scores. Give concrete remaining edits and a revised score. Preserve the real model identity and response.

## Separate student and Colab verification

External critique does not satisfy the student's manual verification or clean Colab requirements. Record those independently in `publication/submission_checklist.md` and the verification artifacts after they actually occur.
