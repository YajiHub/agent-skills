---
name: execute-phase
description: >-
  Execute ONE phase of a wayfinder plan (planning/<slug>-plan.md or a MAP.md roadmap)
  task by task with tests and verification, respecting who-codes ownership tags.
disable-model-invocation: true
---

# Execute Phase

## Coordination gate (all modes)

Read the installed `orchestrate` skill and its contract before delegating.
Reserve each write task and its paths in the shared registry before dispatch.
Use an isolated worktree for concurrent writers, otherwise serialize.
Choose quick, rapid, or standard mode according to scope; human-owned work
remains human-owned. Rapid mode uses a concise locked brief, not skipped tests.
If a provider changes or a dispatch times out, reconcile the recorded session
before retrying. The orchestrator verifies the actual provider/model/session.
Acceptance requires evidence for every applicable criterion at the integrated
revision; a developer's DONE report or green unit test is not final acceptance.
For user-facing phases, run discovery across the entire agreed role/workflow
matrix before fixing findings, then retest affected scenarios independently.
For UI work require actual screenshots or explicitly mark visual checks BLOCKED.
Use the defensive security reviewer on changes affecting trust boundaries.
Only the orchestrator updates plan status and handles integration; do not stage
other agents' or users' unrelated changes.
Tick a task only when all applicable acceptance checks are satisfied. Preserve
the human ownership choices in every mode.

## Select the smallest suitable workflow

- Quick fix: one scoped change, direct implementation and focused verification.
- Rapid: one-page acceptance brief, at most one writer per shared checkout,
  independent review and the required checks; no optional ceremony.
- Standard: locked decisions, role/flow inventory, task dependencies, bounded
  implementation, independent review, integration and applicable QA.
- Comprehensive QA: discovery matrix first, then prioritized fixes, then
  independent rechecks of all affected scenarios.
- UI/report redesign: design brief and data contract before coding, visual
  evidence and export parity before acceptance.
- Release: verify the integrated revision and all applicable evidence.

Use product-analyst/architect only when requirements or boundaries need work;
design and data-viz specialists for relevant interfaces; debugger for ordinary
functional root-cause analysis; integration and accessibility reviewers as
needed. Never delegate simply because a specialist exists.

## 1. Load (read, don't scan)
- Read AGENTS.md and the plan file I name (or the Active Plan pointer in AGENTS.md).
- Pick the phase I name, else the first one not ✅. State its tasks, files, and checks.
- If the phase depends on an unresolved decision `[ ]`, stop and tell me to run wayfinder.
- Run `git status`. If on main/master or there are unrelated uncommitted changes, ask first
  (suggest a branch like `feat/<slug>-phase-N`).

## 2. Work each task in order, by its ownership tag
- 🤖 (agent): write a test that fails for the right reason (or state the manual check if
  it isn't testable) → run it, show the failure → make the smallest change → run it again
  and capture the real output for acceptance.
- 🤝 (together): write the signature/skeleton and the test; I write the body; you review.
- 🧑 (me): do NOT edit files. Give me Where / What & Why / a hint, wait for me to save,
  then review my code.
- Keep prediction prompts for learning sessions that ask for them. Proceed
  through routine commands and checks autonomously.
- Stay inside the plan's file list. If you need another file, say why before touching it.

## 3. When something fails
Do not guess-fix. Reproduce → read the full error → trace to the root cause → state the
cause in one sentence → fix. After 2 failed fixes on the same problem, stop and report.

## 4. Stop at the phase boundary
- Run the full test suite / analyzer once and show the output.
- Update the phase status in the plan (✅, or 🟡 plus what's left). Overwrite in place.
- Summarize in ≤5 lines: files changed, what was verified, anything deferred.
- Propose a commit message, but do not commit, push, or start the next phase unless I ask.
  Suggest /skill:wrap-up.

## 5. Orchestrated Mode (only when I ask for subagents)

You become the **orchestrator**: subagents write the code for 🤖 tasks; you brief, check,
and keep the plan up to date. Sections 1–4 still apply. Each subagent's model is set in its
own agent file, so never pass or guess model names.

| Subagent | Use it for |
| :--- | :--- |
| `Explore` | Locating code when the plan's file list is not enough. |
| `expressive-dev` | Implementing ONE 🤖 task. |
| `hygiene-reviewer` | Reviewing the diff of each finished task. |
| `qa-tester` | Testing user-facing flows once per phase. |

### Per 🤖 task
1. **Write a task brief (≤20 lines).** Subagents start with no memory, so the brief is
   their whole context: task text from the plan · files allowed to change · locked
   decisions that apply (link + 1-line gist) · test/verify command · done criteria ·
   out of scope.
2. Dispatch `expressive-dev` with the brief. One task per dispatch.
3. Send `hygiene-reviewer` the brief and the exact diff or revision. In rapid
   mode, batch related low-risk tasks into one independent review at the
   integrated revision. Keep dedicated reviews for changes with separate
   acceptance needs or trust boundaries.
4. `CHANGES_REQUESTED` → send only the blocking defects back to `expressive-dev`.
   Still blocked after 2 rounds, or dev reports `BLOCKED` → stop and show me both reports.
5. Verify the reviewer's independent command output at the integrated
   revision. Re-run checks when evidence is missing, stale, or from a
   different revision. Tick the plan only when all required evidence is in.

- Run devs in parallel only with separate verified worktrees and disjoint
  reservations in the shared registry. Otherwise run one writer at a time.
- 🧑 and 🤝 tasks are never delegated. Handle them with me directly, as in section 2.

### At the end of the phase
1. If the phase changed something a user can do (a screen, endpoint, role, or permission):
   dispatch `qa-tester` with the phase scope, how to run the app
   (AGENTS.md / QA-PROFILE.md), roles to use, and the flows to
   test. For pure refactors or docs, skip QA and say that you skipped it.
2. Confirmed QA defects: Critical/High → fix now with the same dev → review loop.
   Medium/Low → list them for me to decide.
3. Report: each task with reviewer verdict · QA summary table · deferred items ·
   proposed commit message. Keep the devs' "Gotchas" and the QA defects in that report
   so `/skill:wrap-up` can record them.

### When not to use subagents
Default to inline execution for up to two small agent-owned tasks. Use
subagents when requested and use independent reviewers wherever required.
