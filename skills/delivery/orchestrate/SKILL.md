---
name: orchestrate
description: Coordinate coding tasks, provider handoffs, file ownership, and evidence-based acceptance. Use when delegating, switching models, resuming work, or executing a multi-task plan.
---

# Orchestrate

The orchestrator is replaceable; project state is not. Work from the project's AGENTS.md and locked plan. This skill does not authorize deployment, external access, or additional agents.

## Before dispatch

1. Identify the repository root, revision, active plan, owner tags, outstanding tasks, and existing dirty files. Never overwrite unrelated work.
2. Select quick, rapid, standard, comprehensive QA, design, or release mode. Quick and rapid reduce ceremony, never acceptance or safety requirements.
3. Give each task a stable ID, outcome, allowed file paths, dependencies, acceptance criteria, exact verification commands, and evidence levels. Check the task registry before making another assignment.
4. Reserve the task and paths with scripts/task_registry.py before dispatch. One writer per path, including tests and shared generated files. Parallel writers require separate verified worktrees and disjoint paths. For a guarded project, supply the absolute shared registry path and require writer preflight even when the worktree has no local guard marker. Never stage an entire shared working tree.
5. Dispatch through Pi's configured tool and record the actual provider, model, Pi agent name, session ID and task ID. If invocation cannot be confirmed, reconcile the task before choosing any fallback.

## Execution

Give agents the brief, minimal relevant context, and pointers, not a transcript. Distinguish read-only discovery, implementation, review, and QA. Record evidence at each boundary. Keep tool output targeted; summarize large test output, use bounded reads, avoid repeated full files, and checkpoint before context becomes unwieldy.

If a task is already running or its outcome is unknown, reconcile its session and evidence before reassigning. For guarded writers with missing identity, use `~/.pi/agent/workflows/runtime/reconcile_session.py`. Never assume a timeout means it stopped. If no dispatcher is available, do not claim an agent ran.

## Acceptance

Track IMPLEMENTED, UNIT_VERIFIED, INTEGRATION_VERIFIED, E2E_VERIFIED, VISUALLY_VERIFIED and ACCEPTED separately. A test is proof only for its tested layer. BLOCKED is an explicit outcome. Review against planned acceptance criteria, and run required independent checks at the integrated revision. Do not promote a result solely because a developer wrote DONE.

For multi-role and UI/report work, use the installed qa-workflow and design-review
procedures. The source repository's quality-v2/qa-matrix.json and DESIGN-BRIEF.md
are reusable templates. Fill the matrix before delegating implementation;
run quality-v2/quality_gate.py after evidence is recorded, then independently
inspect the underlying artifacts. An evidence-completeness check is not release
approval. Use `~/.pi/agent/workflows/runtime/dashboard.py` for a compact read-only registry view.

## Provider handoff

Update the canonical plan and session note with active task IDs, confirmed sessions, revision, unresolved decisions, pending evidence, blockers, and next action. Retain only pointers to architecture/decisions rather than duplicating their contents. When switching providers or after compaction, reread these records and the registry; reconcile running tasks before starting more.

Run the registry from the project root with a project-specific local database. See references/contract.md for the CLI and status contract.
