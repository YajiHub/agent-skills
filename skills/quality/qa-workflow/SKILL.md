---
name: qa-workflow
description: Investigate user-facing workflows comprehensively, track defects and verify fixes independently across roles and integrations.
---

# QA workflow

Read the active plan and QA profile. Identify safe test environment and data.
Build a matrix of role, goal, scenario, expected state, actual state, evidence
level and result. Cover primary paths, empty/error states, retries, persistence,
role transitions, reports and exports where relevant. Mark unavailable tests
BLOCKED, not PASS. Never mutate production data or simulate attacks.

Complete the agreed discovery matrix before assigning fixes. Consolidate
duplicate findings into stable IDs with impact, evidence, and expected behavior.
Prioritize and reserve fixes through the shared task registry. Recheck fixes
independently, then integration/release acceptance at the final revision.
Use test-engineer for tests, qa-tester for investigation and release-verifier
for final acceptance when delegation is authorized.

Use quality-v2/qa-matrix.json from the agent-skills source repository as the
acceptance record. Each case has distinct role, journey, expected observable
result, required evidence levels, verifier, revision, method and outcome.
The quality gate validates record completeness only. A source-only review
cannot replace E2E, rendered visual evidence or real export comparison.
