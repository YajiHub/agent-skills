# YajiHub Agent Skills (`agent-skills`)

How I build software with AI coding agents while keeping ownership of the code: the skills, specialist agent briefs and QA templates I use day to day.

Each skill is a plain `SKILL.md` folder, so it works in any harness that loads Agent Skills (Claude Code, Codex, Pi, OpenCode and others). Commands below are written as `/skill-name`; use your harness's syntax (for example `/skill:skill-name` in Pi).

Built around three core principles:
1. **Interpretable Context Methodology (ICM — "One Home Per Fact"):** Stop the AI from re-reading the entire repository from scratch every session. Every repo uses a root `AGENTS.md` routing table, an architecture index (`docs/SYSTEM_ATLAS.md`), a decision map (`planning/`), dated session notes (`docs/sessions/`), and a running knowledge-gap log (`docs/learning/gaps.md`).
2. **Anti-Vibe-Coding & Code Ownership:** Never commit code you cannot explain, debug, or defend. Every plan tags each task with who writes it (🧑 me / 🤝 together / 🤖 agent), and the share of 🧑 tasks should grow over time. Pair execution with end-to-end tracing (`codebase-xray`), hands-on coaching (`pair-navigator`), and diff defense quizzes (`wrap-up`, `rubber-duck-grill`).
3. **Load Only the Work Needed:** Start with one fitting skill. Use the
   coordination, verification and review skills only when the task requires
   them. Plans scale from single-session Compact Mode to multi-session Map
   Mode via `wayfinder`.

See [PLAYBOOK.md](docs/PLAYBOOK.md) for what to run in each situation. Subagent definitions live in [`agents/`](agents/).

## Delegation and QA

Small fixes run inline. Delegated work uses scoped specialist agents, a shared
task registry (`orchestrate`) and evidence-based acceptance. The [QA kit](qa/README.md)
covers role-based QA and release evidence, and
[Secure Development](skills/quality/secure-development/SKILL.md) covers defensive review.

---

## Repository layout

| Directory | Contents |
| --- | --- |
| [`skills/planning/`](skills/planning/) | Idea review, architecture mapping, and planning |
| [`skills/delivery/`](skills/delivery/) | Phase execution, orchestration, and session wrap-up |
| [`skills/learning/`](skills/learning/) | Code tracing, pair navigation, and review drills |
| [`skills/quality/`](skills/quality/) | Functional QA, defensive development, footgun review and dependency audits |
| [`skills/design/`](skills/design/) | UI review, browser checks, design craft, design-system data and portfolio cards |
| [`skills/communication/`](skills/communication/) | Concise output with Caveman |
| [`vendor/superpowers/`](vendor/superpowers/) | Vendored Superpowers skills |
| [`agents/`](agents/) and [`templates/`](templates/) | Subagent definitions and reusable templates |
| [`docs/`](docs/) | Workflow playbook |
| [`qa/`](qa/) | QA matrix, evidence checker, and design brief templates |

## Master Skill Catalog

### 1. Context Engineering, Planning & ICM Memory

| Skill | Command | Auto-Load | Purpose & Output |
| :--- | :--- | :--- | :--- |
| **`system-archaeologist`** | `/system-archaeologist` | Manual | Reverse-engineers a codebase (or runs an **Incremental Refresh** after a phase) into an interactive HTML cockpit (`docs/system-atlas.html`) and a lean AI index (`docs/SYSTEM_ATLAS.md`) with Mermaid diagrams, a Live-vs-Mock Truth Matrix, duplicate/dead-code hotspots, and a trackable study path. |
| **`grill-me`** | `/grill-me` | Manual | Stress-tests a rough idea one question at a time (why it matters, 2–3 options, a recommendation). Ends with Decided / Still open / Risks / Out of scope. No external dependencies. |
| **`wayfinder`** | `/wayfinder` | Manual | Reads `AGENTS.md` and `SYSTEM_ATLAS.md` first. Uses **Compact Mode** (`planning/<slug>-plan.md`) for 1–2 session tasks or **Map Mode** (`planning/<slug>/MAP.md` + `decisions/NN-<slug>.md`) for multi-session epics. Records who made each decision (`by: me` / `by: delegated`) and tags every task 🧑 / 🤝 / 🤖. You act as the HITL director; the agent writes all files. |
| **`execute-phase`** | `/execute-phase` | Manual | Executes ONE phase of a wayfinder plan: failing test first → smallest change → real verification output → tick the checkbox. Coaches instead of coding on 🧑 tasks. Asks you to predict results before running them. Stops at the phase boundary and proposes (but never makes) a commit. |
| **`wrap-up`** | `/wrap-up` | Manual | **One-command end of session.** Runs tests/linters, asks 0–3 ownership questions scaled to the diff, writes `docs/sessions/YYYY-MM-DD-<slug>.md`, logs what you got wrong to `docs/learning/gaps.md`, and updates `AGENTS.md` / the plan in place. |

### 2. Anti-Vibe-Coding & Code Ownership

| Skill | Command | Auto-Load | Purpose & Output |
| :--- | :--- | :--- | :--- |
| **`codebase-xray`** | `/codebase-xray` | Manual | Traces one specific feature end-to-end through the project's layers (e.g. `Widget -> ViewModel -> ApiClient -> Route -> View -> Service -> Model`), flags 2–3 fragile bug spots, and tests your mental model with 2 "what-if" debugging scenarios. |
| **`pair-navigator`** | `/pair-navigator` | Manual | **Forbids the AI from editing files.** You drive the keyboard; the AI gives 10–20 line checkpoints, file/function pointers, and hints, then reviews your edits when saved. |
| **`rubber-duck-grill`** | `/rubber-duck-grill` | Manual | **Deep defense drill.** Audits your `git diff` and quizzes you across 3 rounds: **1. Data Flow**, **2. Failure & Debugging**, **3. Architectural Why**. Use before code reviews, demos, or a capstone defense (the everyday version is built into `wrap-up`). |

### 3. UI Craft, Portfolio & Output Control

| Skill | Command | Purpose |
| :--- | :--- | :--- |
| **`impeccable`** | `/impeccable` | Comprehensive UI/UX craft system (`audit`, `polish`, `clarify`, `harden`, `adapt`, `typeset`, `colorize`, `animate`, `critique`) with reference guides and live DOM scripts. |
| **`ui-ux-pro-max`** | `/ui-ux-pro-max` | Searchable design data (styles, palettes, font pairings, UX rules, chart types) and a design-system generator. Use it to pick a direction before building; use `impeccable` to craft and critique the result. Third-party, see below. |
| **`agent-browser`** | `/agent-browser` | Headless/live browser inspection and UI workflow verification. |
| **`portfolio-card`** | `/portfolio-card` | Builds a portfolio project card from repository evidence. |
| **`caveman`** | `/caveman` | Strips out conversational filler for ultra-concise technical answers. |

### 4. Delivery and Quality

| Skill | Command | Purpose |
| --- | --- | --- |
| **`orchestrate`** | `/orchestrate` | Coordinates scoped delegation and verifies dispatch evidence. |
| **`qa-workflow`** | `/qa-workflow` | Checks actual role journeys and acceptance evidence. |
| **`design-review`** | `/design-review` | Reviews rendered interfaces, charts, and exports. |
| **`secure-development`** | `/secure-development` | Reviews trust boundaries and defensive controls. |
| **`sharp-edges`** | `/sharp-edges` | Finds APIs and settings where the easy path is the insecure one (weak defaults, algorithm choice, silent failures). Third-party. |
| **`supply-chain-risk-auditor`** | `/supply-chain-risk-auditor` | Audits direct dependencies for advisories, abandonment, deprecation and single-maintainer risk, and checks the lockfile's transitive packages for advisories. Needs `uv` and network access; never installs or runs dependencies. Third-party. |

### Third-party skills

These are copied unchanged at a pinned commit. Each folder has the upstream
`LICENSE` and a `SOURCE.md` with the repository, commit and what was checked.
They are not in `skills-lock.json`, so `npx skills update` will not move them;
to update one, read the upstream diff and copy the folder again.

| Skill | Upstream | Licence |
| --- | --- | --- |
| `ui-ux-pro-max` | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | MIT |
| `sharp-edges`, `supply-chain-risk-auditor` | [trailofbits/skills](https://github.com/trailofbits/skills) | CC BY-SA 4.0 |

### 5. Superpowers Quality Suite (`vendor/superpowers/`)

> **Note:** These are vendored from `obra/superpowers`. Only the 4 skills below are part of my active set; they work on their own and only reference each other. The rest (e.g. `executing-plans`, `brainstorming`, `writing-plans`, `using-superpowers`) depend on the full Superpowers chain and are kept for reference only. `executing-plans` is replaced by `execute-phase`.

| Skill (`vendor/superpowers/<name>`) | Command | Active? | Purpose |
| :--- | :--- | :--- | :--- |
| **`systematic-debugging`** | `/systematic-debugging` | **Yes** | Enforces Reproduce -> Trace -> Isolate Root Cause -> Fix instead of blind guessing. |
| **`test-driven-development`** | `/test-driven-development` | **Yes** | Enforces strict RED (watch test fail first) -> GREEN -> Refactor. |
| **`verification-before-completion`** | `/verification-before-completion` | **Yes** | Requires command output proof before claiming success. Auto-loads when the agent is about to claim work is done. |
| **`requesting-code-review`** | `/requesting-code-review` | **Yes** | Audits diffs against specs, invariants, and code quality before merging. |
| `executing-plans` | — | No | Replaced by `execute-phase` (it needs `writing-plans`-format plans, git worktrees, and scripts from `subagent-driven-development`). |
| `writing-plans` / `brainstorming` | — | No | Superseded by `wayfinder` and `grill-me`. |
| Others (`subagent-driven-development`, `dispatching-parallel-agents`, `finishing-a-development-branch`, `using-git-worktrees`, `receiving-code-review`, `writing-skills`, `diagnosing-superpowers`, `using-superpowers`) | — | No | Reference only. |

---

## Standard project lifecycle

Use the [playbook](docs/PLAYBOOK.md) for onboarding, deciding what to build,
executing phases, checking ownership, and resuming work across sessions.

## ICM ("One Home Per Fact") Repository Convention

Every project using these skills keeps five non-overlapping homes for knowledge:

| Fact Type | Single Canonical Home | Rule |
| :--- | :--- | :--- |
| **Routing & Immediate Next Step** | `AGENTS.md` | Short (<40 lines) routing table + current branch/next step + test/lint commands. Never paste schemas or status tables here. |
| **System Architecture & Live/Mock State** | `docs/SYSTEM_ATLAS.md` & `docs/system-atlas.html` | Updated via `/system-archaeologist`. |
| **Roadmap, Phase Status & Decisions** | `planning/<slug>-plan.md` or `planning/<slug>/MAP.md` & `decisions/*.md` | Written by `/wayfinder`; ticked by `/execute-phase` and `/wrap-up` (overwrite in place, never append stale text). |
| **Session History & Gotchas** | `docs/sessions/YYYY-MM-DD-<slug>.md` | Written at the end of every session via `/wrap-up`. |
| **My Knowledge Gaps** | `docs/learning/gaps.md` | One line per concept you got wrong or were unsure about, with a file pointer. Appended and ticked by `/wrap-up`. |

---

## Using these skills

Copy or symlink the skill folders you want into your harness's skills
directory (for example `~/.claude/skills/<name>` for Claude Code), and the
agent briefs into its agents directory. Pick individual skills; none of the
custom skills depend on a skill outside this repository.

The agent briefs only declare a name, description and the kind of tools each
role needs. Choose models and harness-specific settings in your own
configuration.

## Authoring Rules for Skills in This Repo

1. **No hidden dependencies:** A custom skill must never say "call the X skill" unless X is in this repo and linked. Put the needed behavior in the skill itself.
2. **Stack-neutral:** Framework-specific layers and files (Django, Flutter, `ENDPOINTS.md`) appear only as labeled examples.
3. **Lock file = third-party only:** When you rewrite a vendored skill, remove its entry from `skills-lock.json` so `npx skills update` can't overwrite your version.
4. **Folder name = `name:` field** in the `SKILL.md` frontmatter (lowercase, hyphens).
