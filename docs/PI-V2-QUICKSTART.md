# Pi v2 quickstart

## Check the WSL setup

The working source is `~/agent-skills`. The live Pi profile is
`~/.pi/agent`. Run these from the Linux checkout.

```sh
python3 install-pi-v2.py
python3 ~/.pi/agent/workflows/runtime/audit.py
```

The installer previews missing agent links and new or relocated skill links,
including Wayfinder, Execute Phase, Wrap Up, and the QA and design skills. Use
`--apply` to create or update those links after reviewing the preview. From a separate
staging copy of the current source, use `--repo /path/to/linux/checkout` to
preview a source import into a checkout with the grouped layout. The installer preserves unrelated links and rejects conflicts.
Keep the existing package, provider, trust and compaction settings. The Pi extensions and their local links are maintained in the
[Pi profile repository](https://github.com/YajiHub/pi.dev). Use `/pi-v2-route` and
`/pi-v2-context` after startup to confirm both command extensions loaded.

Start Pi from your normal interactive WSL shell. If a non-interactive shell
reports that the wrapper cannot find Pi, include the active fnm installation's
`bin` directory on its PATH. Pi can take a trust-file lock even for some CLI
operations that appear read-only.

## Daily use

| Goal | Entry point |
| --- | --- |
| Small fix | Direct change and a focused acceptance check |
| Rapid feature | Wayfinder compact plan, then Execute Phase rapid mode |
| Multi-module feature | Wayfinder map, then Execute Phase with integrated verification |
| Functional QA | `qa-workflow` and the role/journey matrix |
| UI or report redesign | `design-review`, the design brief and visual evidence |
| Defensive review | `secure-development` |
| Release | `release-verifier` and evidence from the integrated revision |

Use [the playbook](PLAYBOOK.md) for phase and learning workflows. The
[runtime guide](https://github.com/YajiHub/pi.dev/blob/main/workflows/runtime/README.md) covers reservations, worktrees and
recovery. Check [provider routing evidence](https://github.com/YajiHub/pi.dev/blob/main/workflows/runtime/PROVIDER-ROUTING.md)
before choosing a route for guarded writes.

For a local inline fix, launch Pi with the coding tools and Pi Lens
diagnostics only:

```sh
pi --no-skills --tools read,bash,edit,write,grep,find,ls,lens_diagnostics --exclude-tools 'mcp__*'
```

This launch is for focused work with an existing brief. Start plain `pi`
when you need the skill router, agent dispatch, design tools or integrations.

`/pi-v2-context` shows model metadata on demand. Use
`/pi-v2-context pin` to keep the widget visible and `/pi-v2-context clear`
to hide it. The existing split-view
commands include `/split`, `/split-height 8`, `/split-thinking`,
`/split-tools`, `/split-diff`, `/files` and `/split-save`.
Run `python3 ~/.pi/agent/workflows/runtime/dashboard.py --watch 3` from the
project root when you need a separate registry view.

## Onboard a project

From the target Git checkout, preview with
`python3 ~/agent-skills/quality-v2/project_setup.py`. Add `--apply` to
create a local acceptance matrix and a guard configuration that defaults to
disabled. The setup uses Git's local exclude file for `.pi-project/` if
needed and preserves existing guard and matrix files. Fill the matrix with
the project's actual acceptance scenarios. Enable the project guard after
verifying the intended dispatch route in a disposable checkout.

For a system you already have, start with `system-archaeologist` to map the
actual UI, API, data and integrations, then point its `AGENTS.md` to the
active plan, QA profile and latest session note. For a new system, use
Wayfinder to record locked decisions, the next small milestone and acceptance
scenarios. Keep those decisions with the project so Pi can resume across
sessions or providers.

Run small fixes inline. Delegate a narrow brief when specialist evidence or
independent work matters. Give writers the task ID, file scope and verification
command. Use the [defensive review workflow](../skills/quality/secure-development/SKILL.md) for
trust boundaries, and verify the actual role journey and persisted state before
accepting a feature. Use [design review](../skills/design/design-review/SKILL.md) for rendered UI,
charts and export parity. Choose provider and design references when the
project calls for them.

## Runtime files

| Path | Owner and purpose |
| --- | --- |
| `.pi/tasks/tasks-<session-id>.json` | Pi Tasks' session-local task store |
| `.pi-lens-probe-home/` | Pi Lens diagnostics redirected for probe runs, including disposable projects under the system temp directory |
| `~/.pi-lens/` | Pi Lens's normal diagnostics and project state |
| `.pi-project/` | Pi v2 guard, checkpoint and registry for the project |

Use root-anchored Git exclusions for the generated directories in projects
that use these features. Keep intentional `.pi/` project configuration
visible. Logs can contain project paths and session identifiers. For
disposable Pi Lens runs, set both `PI_LENS_HOME` and `PILENS_DATA_DIR` to
separate directories outside the checkout before launching. In the installed
Pi Tasks version, `PI_TASKS=off` makes its task store memory-only for that
launch. The Pi v2 registry is independent of that store.
