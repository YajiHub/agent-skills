# YajiHub Agent Skills (`agent-skills`)

Personal engineering skill library for **Pi** (`@earendil-works/pi-coding-agent`) and compatible AI coding harnesses.

Built around three core principles:
1. **Interpretable Context Methodology (ICM — "One Home Per Fact"):** Stop the AI from re-reading the entire repository from scratch every session. Every repo uses a root `AGENTS.md` routing table, an architecture index (`docs/SYSTEM_ATLAS.md`), a decision map (`planning/`), dated session notes (`docs/sessions/`), and a running knowledge-gap log (`docs/learning/gaps.md`).
2. **Anti-Vibe-Coding & Code Ownership:** Never commit code you cannot explain, debug, or defend. Every plan tags each task with who writes it (🧑 me / 🤝 together / 🤖 agent), and the share of 🧑 tasks should grow over time. Pair execution with end-to-end tracing (`codebase-xray`), hands-on coaching (`pair-navigator`), and diff defense quizzes (`wrap-up`, `rubber-duck-grill`).
3. **Load Only the Work Needed:** Start with one fitting skill. Pi v2 uses
   the coordination, verification and review skills when the task requires
   them. Plans scale from single-session Compact Mode to multi-session Map
   Mode via `wayfinder`.

See [PLAYBOOK.md](docs/PLAYBOOK.md) for what to run in each situation. Subagent definitions live in [`agents/`](agents/).

## Pi v2

Use the [quickstart](docs/PI-V2-QUICKSTART.md) to link the workflow into Pi and
onboard a Git project. Small fixes run inline. Delegated work uses scoped
specialists, a shared task registry and an opt-in dispatch guard.
[Quality v2](quality-v2/README.md) covers role-based QA and release evidence,
and [Secure Development](skills/quality/secure-development/SKILL.md) covers defensive review.

Verified on Pi 1.7.0 with 20 linked skills and 14 agent definitions.
See the [runtime guide](https://github.com/YajiHub/pi.dev/blob/main/workflows/runtime/README.md) for writer isolation, session
recovery and the quick-fix benchmark.

[Pi Workspace UI v2](https://github.com/YajiHub/pi.dev/blob/main/workflows/workspace-ui/README.md) covers the Graphite WezTerm
theme, adaptive Pi layouts, and profile installation and rollback.

---

## Repository layout

| Directory | Contents |
| --- | --- |
| [`skills/planning/`](skills/planning/) | Idea review, architecture mapping, and planning |
| [`skills/delivery/`](skills/delivery/) | Phase execution, orchestration, and session wrap-up |
| [`skills/learning/`](skills/learning/) | Code tracing, pair navigation, and review drills |
| [`skills/quality/`](skills/quality/) | Functional QA and defensive development |
| [`skills/design/`](skills/design/) | UI review, browser checks, design craft, and portfolio cards |
| [`skills/communication/`](skills/communication/) | Concise output with Caveman |
| [`vendor/superpowers/`](vendor/superpowers/) | Vendored Superpowers skills |
| [`agents/`](agents/) and [`templates/`](templates/) | Subagent definitions and reusable templates |
| [`docs/`](docs/) | Pi quickstart and workflow playbook |
| [`quality-v2/`](quality-v2/) | QA matrices, release evidence, and design briefs |

## Master Skill Catalog

### 1. Context Engineering, Planning & ICM Memory

| Skill | Command | Auto-Load | Purpose & Output |
| :--- | :--- | :--- | :--- |
| **`system-archaeologist`** | `/skill:system-archaeologist` | Manual | Reverse-engineers a codebase (or runs an **Incremental Refresh** after a phase) into an interactive HTML cockpit (`docs/system-atlas.html`) and a lean AI index (`docs/SYSTEM_ATLAS.md`) with Mermaid diagrams, a Live-vs-Mock Truth Matrix, duplicate/dead-code hotspots, and a trackable study path. |
| **`grill-me`** | `/skill:grill-me` | Manual | Stress-tests a rough idea one question at a time (why it matters, 2–3 options, a recommendation). Ends with Decided / Still open / Risks / Out of scope. No external dependencies. |
| **`wayfinder`** | `/skill:wayfinder` | Manual | Reads `AGENTS.md` and `SYSTEM_ATLAS.md` first. Uses **Compact Mode** (`planning/<slug>-plan.md`) for 1–2 session tasks or **Map Mode** (`planning/<slug>/MAP.md` + `decisions/NN-<slug>.md`) for multi-session epics. Records who made each decision (`by: me` / `by: delegated`) and tags every task 🧑 / 🤝 / 🤖. You act as the HITL director; the agent writes all files. |
| **`execute-phase`** | `/skill:execute-phase` | Manual | Executes ONE phase of a wayfinder plan: failing test first → smallest change → real verification output → tick the checkbox. Coaches instead of coding on 🧑 tasks. Asks you to predict results before running them. Stops at the phase boundary and proposes (but never makes) a commit. |
| **`wrap-up`** | `/skill:wrap-up` | Manual | **One-command end of session.** Runs tests/linters, asks 0–3 ownership questions scaled to the diff, writes `docs/sessions/YYYY-MM-DD-<slug>.md`, logs what you got wrong to `docs/learning/gaps.md`, and updates `AGENTS.md` / the plan in place. |

### 2. Anti-Vibe-Coding & Code Ownership

| Skill | Command | Auto-Load | Purpose & Output |
| :--- | :--- | :--- | :--- |
| **`codebase-xray`** | `/skill:codebase-xray` | Manual | Traces one specific feature end-to-end through the project's layers (e.g. `Widget -> ViewModel -> ApiClient -> Route -> View -> Service -> Model`), flags 2–3 fragile bug spots, and tests your mental model with 2 "what-if" debugging scenarios. |
| **`pair-navigator`** | `/skill:pair-navigator` | Manual | **Forbids the AI from editing files.** You drive the keyboard; the AI gives 10–20 line checkpoints, file/function pointers, and hints, then reviews your edits when saved. |
| **`rubber-duck-grill`** | `/skill:rubber-duck-grill` | Manual | **Deep defense drill.** Audits your `git diff` and quizzes you across 3 rounds: **1. Data Flow**, **2. Failure & Debugging**, **3. Architectural Why**. Use before code reviews, demos, or a capstone defense (the everyday version is built into `wrap-up`). |

### 3. UI Craft, Portfolio & Output Control

| Skill | Command | Purpose |
| :--- | :--- | :--- |
| **`impeccable`** | `/skill:impeccable` | Comprehensive UI/UX craft system (`audit`, `polish`, `clarify`, `harden`, `adapt`, `typeset`, `colorize`, `animate`, `critique`) with reference guides and live DOM scripts. |
| **`agent-browser`** | `/skill:agent-browser` | Headless/live browser inspection and UI workflow verification. |
| **`portfolio-card`** | `/skill:portfolio-card` | Builds a portfolio project card from repository evidence. |
| **`caveman`** | `/skill:caveman` | Strips out conversational filler for ultra-concise technical answers. |

### 4. Delivery and Quality

| Skill | Command | Purpose |
| --- | --- | --- |
| **`orchestrate`** | `/skill:orchestrate` | Coordinates scoped delegation and verifies dispatch evidence. |
| **`qa-workflow`** | `/skill:qa-workflow` | Checks actual role journeys and acceptance evidence. |
| **`design-review`** | `/skill:design-review` | Reviews rendered interfaces, charts, and exports. |
| **`secure-development`** | `/skill:secure-development` | Reviews trust boundaries and defensive controls. |

### 5. Superpowers Quality Suite (`vendor/superpowers/`)

> **Note:** These are vendored from `obra/superpowers`. Only the 4 skills below are linked into Pi; they work on their own and only reference each other. The rest (e.g. `executing-plans`, `brainstorming`, `writing-plans`, `using-superpowers`) depend on the full Superpowers chain and are kept for reference only. `executing-plans` is replaced by `execute-phase`.

| Skill (`vendor/superpowers/<name>`) | Command | Linked? | Purpose |
| :--- | :--- | :--- | :--- |
| **`systematic-debugging`** | `/skill:systematic-debugging` | **Yes** | Enforces Reproduce -> Trace -> Isolate Root Cause -> Fix instead of blind guessing. |
| **`test-driven-development`** | `/skill:test-driven-development` | **Yes** | Enforces strict RED (watch test fail first) -> GREEN -> Refactor. |
| **`verification-before-completion`** | `/skill:verification-before-completion` | **Yes** | Requires command output proof before claiming success. Auto-loads when the agent is about to claim work is done. |
| **`requesting-code-review`** | `/skill:requesting-code-review` | **Yes** | Audits diffs against specs, invariants, and code quality before merging. |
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
| **System Architecture & Live/Mock State** | `docs/SYSTEM_ATLAS.md` & `docs/system-atlas.html` | Updated via `/skill:system-archaeologist`. |
| **Roadmap, Phase Status & Decisions** | `planning/<slug>-plan.md` or `planning/<slug>/MAP.md` & `decisions/*.md` | Written by `/skill:wayfinder`; ticked by `/skill:execute-phase` and `/skill:wrap-up` (overwrite in place, never append stale text). |
| **Session History & Gotchas** | `docs/sessions/YYYY-MM-DD-<slug>.md` | Written at the end of every session via `/skill:wrap-up`. |
| **My Knowledge Gaps** | `docs/learning/gaps.md` | One line per concept you got wrong or were unsure about, with a file pointer. Appended and ticked by `/skill:wrap-up`. |

---

## Installation & Symlink Setup

From your source checkout, preview and apply the Pi links.

```bash
python3 install-pi-v2.py
python3 install-pi-v2.py --apply
```

The installer keeps Pi's flat `~/.pi/agent/skills/<skill-name>` layout and
migrates existing links from the old repository layout. For setup and project
onboarding, see the [Pi v2 quickstart](docs/PI-V2-QUICKSTART.md).

For a selective install in another harness, use the skill folder from the table
above. Pi users can reload the session with `/reload` after installing.

## Authoring Rules for Skills in This Repo

1. **No hidden dependencies:** A custom skill must never say "call the X skill" unless X is in this repo and linked. Put the needed behavior in the skill itself.
2. **Stack-neutral:** Framework-specific layers and files (Django, Flutter, `ENDPOINTS.md`) appear only as labeled examples.
3. **Lock file = third-party only:** When you rewrite a vendored skill, remove its entry from `skills-lock.json` so `npx skills update` can't overwrite your version.
4. **Folder name = `name:` field** in the `SKILL.md` frontmatter (lowercase, hyphens).
