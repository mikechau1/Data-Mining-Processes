# External critique and revision evidence

Status: no Claude/GPT-5 critique has been obtained. The current assistant's drafting or checks must not be attributed to another model. Two critique rounds per section are the working plan, not an exact count mandated by the assignment.

For each phase, save the exact reviewed version, prompt, raw response, model name as displayed by the service, date, and a revision mapping each finding to an accepted change or reasoned rejection. Preserve earlier versions. Redact credentials only; do not invent responses, scores, model identities, or execution evidence.

For Phase 1, copy the report as `phase01_v1.md` before the first review. Save `phase01_round1_prompt.md`, `phase01_round1_response.md`, the revised `phase01_v2.md`, then equivalent round-2 evidence and a final version. These files are created only when those events actually happen.

## Round 1 prompt

Act as a world-renowned speaker, award-winning author, and authority on CRISP-DM and sports data science. This is a review persona, not a claim about your actual credentials.

Critique the attached NBA Phase 1 report against all four Business Understanding tasks: determine business objectives; assess the situation; determine data mining goals; produce a project plan. Check every associated output: background, objectives, success criteria, resource inventory, requirements/assumptions/constraints, risks/contingencies, terminology, costs/benefits, technical goals, technical success criteria, project plan, and initial tools/techniques assessment.

Evaluate stakeholder realism, measurable user value, feasibility with the selected dataset, chronology, same-day leakage, game-type ambiguity, historical deployment limitations, baseline choice, calibration, uncertainty, and assignment traceability. Separate factual errors, missing evidence, and design preferences. Give prioritized actionable findings with section references and an overall 1–10 score. Never invent data properties or results, and never claim to have executed code. Identify your actual model name if known; otherwise say unknown. Return critique before suggesting revisions.

Attach: exact Phase 1 report, project plan, assignment wording, and any source schema actually inspected.

## Round 2 prompt

Use the same expert review persona. Review the original section, your first critique, the revision/change log, and the new section. Verify each finding was resolved substantively; identify regressions, unsupported statements, remaining missing subtasks, and irreproducible acceptance criteria. Reassess chronology, daily-update evaluation, uncertainty, and whether the proposed deployment can use its claimed inputs. Give a revised score and concrete remaining edits. Do not approve merely because the author says an issue is fixed. Do not invent experiments or execution evidence.

## Revision log fields

Record phase, reviewed version, round, actual critic model, date, finding, severity, decision, concrete edit, verification evidence, and remaining limitation. External review and student verification remain pending until supporting artifacts exist.
