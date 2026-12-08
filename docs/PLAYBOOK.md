# Playbook: What To Run, When

## Coordination

Use the new `orchestrate` skill before cross-provider handoffs or delegated
development. Reserve stable task IDs and paths; verify actual dispatch records;
do not reassign uncertain running sessions. A task is accepted only after its
required evidence is independently verified.

| Mode | Entry point |
| --- | --- |
| Quick fix | Direct request with focused acceptance check |
| Rapid development | Wayfinder one-page plan, then Execute Phase |
| Standard | Wayfinder + Execute Phase |
| Comprehensive QA | qa-workflow |
| UI/report redesign | design-review, then implementation and visual verification |
| Release | release-verifier with the integrated acceptance matrix |
| Defensive review | secure-development, plus sharp-edges for APIs and settings |
| Dependency check | supply-chain-risk-auditor |

The README says what each skill is. This file says **which one to type in every situation**.

**Default when unsure:** `/wayfinder what's next?`
It reads `AGENTS.md`, the plan, the last session note, and git, then tells you exactly which command to run next and stops.

---

## Quick Router

| Situation | Type this |
| :--- | :--- |
| Opened the project, forgot where I am | `/wayfinder what's next?` |
| Brand-new idea, nothing built | `/grill-me <idea>`, then `/wayfinder <idea>` |
| Existing messy / vibe-coded repo, first time with this system | `/system-archaeologist`, then `/wayfinder what should we build first?` |
| Open `[ ]` decisions block the next phase | `/wayfinder continue planning/<slug>/MAP.md` |
| Phase is unblocked, small (≤2 small tasks) | `/execute-phase` |
| Phase is unblocked, bigger | `/execute-phase next phase, use subagents` |
| I want to write the code myself | `/pair-navigator coach me through Phase X` |
| Something is broken | `/systematic-debugging <symptom>`, or `/pair-navigator` to find it yourself |
| Starting a new screen or app UI | `/ui-ux-pro-max <product type, audience, mood>`, then build, then `/impeccable critique` |
| Added or upgraded dependencies, or before a release | `/supply-chain-risk-auditor` |
| Designing an API, config file or auth flow | `/sharp-edges <path>` |
| Tiny change (typo, label, color) | Just ask for it in plain words. No skill needed. |
| Done for today | `/wrap-up` |
| Finished a whole phase / milestone | commit → `/system-archaeologist incremental refresh` → `/wrap-up` |
| Demo, code review, or defense coming | `/rubber-duck-grill`, then `/codebase-xray <key flow>` |
| Weekly study | open `docs/learning/gaps.md` → `/codebase-xray <gap>` |

---

## Scenario Details

### 1. The lazy start ("what's next?")
**Type:** `/wayfinder what's next?` (or just `/wayfinder`)
**You get:** where you are, what was last done, loose ends, the next action, and the exact command.
**Then:** copy the command it gives you. It does not plan or code until you choose.
**Watch for:** if it reports drift (commits after the last session note, uncommitted changes), deal with that first (see 9 and 10).

### 2. Brand-new project or feature idea
1. `/grill-me <rough idea>`. Answer until it summarizes Decided / Open / Risks.
2. `/wayfinder <idea>`. It picks Compact (1–2 sessions) or Map mode (bigger).
3. `/wrap-up`. This creates `AGENTS.md` if missing.

Skip grill-me if the idea is already clear.

### 3. Taking over an existing messy repo
1. `/system-archaeologist`. Read the HTML atlas, especially the Truth Matrix and hotspots.
2. `/wayfinder Read docs/SYSTEM_ATLAS.md and help me pick what to wire first.`
3. `/wrap-up`.

Also create `docs/testing/QA-PROFILE.md` from [the QA profile template](../templates/QA-PROFILE.md) once, so qa-tester can run the app.

### 4. Resolving decisions (planning day)
`/wayfinder continue planning/<slug>/MAP.md`. One decision at a time.
- Answer with an option, push back, or say "you decide". Delegated decisions get tagged `(by: delegated)`.
- Before your defense, review every `(by: delegated)` decision until you can explain it.

### 5. Building a phase yourself with one agent
`/execute-phase Phase X` (or "next phase")
- 🤖 tasks: agent writes test → change → proof. You predict outcomes in one line.
- 🤝 tasks: agent writes the skeleton and test, you write the body.
- 🧑 tasks: you write it, the agent coaches and reviews.
- It stops at the end of the phase and proposes a commit message. **You** read the diff and commit.

### 6. Building a phase with subagents (orchestrator mode)
**Type:** `/execute-phase next phase, use subagents`

You don't need to name models. They're set in each agent file, and typing them risks typos.

**Flow per 🤖 task:** orchestrator reserves scope and writes a brief → `expressive-dev` implements → reviewer checks the diff and independently verifies it → orchestrator verifies evidence at the integrated revision and updates the plan. Rapid mode can batch review of related low-risk tasks.
**End of a user-facing phase:** `qa-tester` tests the agreed flows → Critical/High fixed now, Medium/Low listed for you.
**🧑/🤝 tasks** are never sent to subagents. The orchestrator handles them with you.

**Edge cases:**
- Dev reports `BLOCKED`, or review fails twice → the orchestrator stops and shows both reports. Usually the plan is unclear, so go to scenario 8.
- QA reports `BLOCKED` (app not running) → start the servers yourself, or fill in QA-PROFILE.md, then ask: "re-run qa-tester".
- Parallel writers need separate verified worktrees and disjoint reservations, including tests and generated files.
- Small phase → execute inline by default. Use subagents when requested.

### 7. Coding it myself
`/pair-navigator coach me through Phase X` (whole phase) or a single 🧑 task inside execute-phase.
Ask for "I'm stuck, show me the exact code" only after a real attempt.

### 8. The plan turns out wrong mid-build
execute-phase stops when the code contradicts a locked decision. **Don't let the agent improvise.**
1. `/wayfinder the decision "<title>" is wrong because <what you found>. Re-open it.`
2. Resolve it, then `/execute-phase continue Phase X`.

### 9. A session ended without wrap-up (crash, closed laptop, context full)
1. `/wayfinder what's next?` It will flag uncommitted changes and unticked boxes.
2. If the work looks right: `/wrap-up` now (it records the missing session).
3. If unsure whether the leftover code is right: ask "use the hygiene-reviewer subagent to review the uncommitted diff against Phase X of <plan>". Then either `/execute-phase continue Phase X`, or `git stash` and redo the task.

The plan checkboxes plus git are your recovery record. That's why you tick them as you go.

### 10. A teammate pushed changes
`git pull` → `/wayfinder what's next?`. It flags commits newer than your last session note.
If they changed a lot (new screens or endpoints): `/system-archaeologist incremental refresh` before planning.

### 11. Bug found during a phase
- Caused by the current task → execute-phase's own failure rule handles it (root cause first, max 2 tries).
- Unrelated, small → finish the task, then `/systematic-debugging <symptom>`.
- Unrelated, big or changes the design → note it, let wrap-up record it, plan it later with wayfinder.

### 12. Bug reported outside any plan
- Want to learn: `/pair-navigator help me debug <symptom>`.
- Need it fixed: `/systematic-debugging <symptom>`.
- Then `/wrap-up`. If the fix reveals a design problem → `/wayfinder`.

### 13. New idea mid-phase (scope creep)
Don't switch. Say "park this: <idea>". Wrap-up records it, and wayfinder later puts it in Fog of War or Out of Scope.

### 14. Tiny change
Ask directly ("change the button label to Save"). No skills. Run `/wrap-up` at the end of the day as usual.

### 15. UI work inside a phase
1. Before building a new screen: `/ui-ux-pro-max <product type, audience, mood>`. It returns a style, palette, font pair, layout pattern and the UX rules to follow. Choose from it; do not take it blindly.
2. After the phase's logic is done: `/impeccable <audit|polish|...>` for design quality.
3. `/agent-browser` to check it visually at phone and desktop widths.

### 16. Phase finished
1. Read the diff and commit.
2. If mock screens became live, or the architecture shifted: `/system-archaeologist incremental refresh`.
3. `/wrap-up`.

### 17. Before a demo, code review, or defense
1. `/rubber-duck-grill` on the key modules.
2. `/codebase-xray <the flows the panel will ask about>`.
3. Go through `(by: delegated)` decisions and open items in `docs/learning/gaps.md`.

### 18. Lazy / tired day
Fine: let 🤖 do more, and say "skip" to the ownership questions in wrap-up.
Not fine: skipping wrap-up itself. It's the only thing that makes tomorrow's "what's next?" work.
**Rule:** don't skip the ownership check two sessions in a row.

### 19. Weekly (15 minutes)
Open `docs/learning/gaps.md` → pick 1–2 unchecked items → `/codebase-xray explain <gap> using <file>, then quiz me`.
Next session's wrap-up ticks a gap `[x]` once you get it right.

### 20. Switching between projects
Skills are global. Memory is per project (`AGENTS.md`, `planning/`, `docs/`). Just `cd` into the other project and run scenario 1.

---

## Growing out of vibe coding

Every few phases, check the ratio of 🧑 + 🤝 tasks to 🤖 tasks in your plans. Raise it on purpose: tell wayfinder "tag 3 tasks per phase as 🧑 this time".
