# Pi v2 runtime integration (phase 2)

## First inspect, then tune

Run audit.py against the live agent directory. It reports installed package
versions, symlink validity, extension names and selected numeric settings only.
It never reads auth.json, tokens, model credentials, bridge session files, or
conversation logs. Review the output before sharing it.

## Provider switching

Pi's internal session, the provider's native conversation, and a delegated
subagent session are distinct. Never assume switching models synchronizes all
three. Use the registry and canonical plan to reconcile outstanding sessions.
Use checkpoint.py with explicit provider/model, plan path, active task IDs,
blockers and next action. Exclude the generated .pi-project directory from Git.

When delegating, inspect the tools actually available in the current provider.
Use the Pi Agent tool for local custom agents only when it is exposed through
that provider and its invocation returns a corresponding Pi session record.
Do not treat AskAntigravity, AskClaude, or a native provider agent as equivalent.
If the expected tool is absent, do not silently substitute or duplicate work:
record the gap, switch to a supported provider or continue inline as authorized.

## Context tuning

Do not change model context metadata to fabricate a smaller model window.
Pi's documented auto-compaction threshold is contextWindow minus reserveTokens.
Read the installed version and actual model window first. Use a project-level
configuration or a supported model override; never blindly assume 400k fits
every model. Use shorter agent briefs, bounded outputs, and no inherited
conversation for independent agents. Confirm support for per-agent time/turn
limits and selective extensions against the installed subagents version.

## Validation sequence

1. Verify the live audit; confirm agents and skills resolve.
2. On a disposable project, reserve one harmless documentation task and invoke
   the configured Pi agent by name. Confirm provider/model and Pi session ID.
3. Repeat from each supported orchestrator provider, using different task IDs.
   Do not start another writer while the first is active.
4. Save a checkpoint, switch provider, and verify task state and plan continuity.
5. Test context compaction with a harmless session and confirm the same handoff
   pointers survive. Verify a runtime hook before relying on automatic gating.

## Optional dispatch guard

Install the phase-2 helpers with install.py (preview first). The extension is
dormant by default. For a disposable, trusted project only, create
`.pi-project/guard.json` containing `{"enabled":true}` and reserve a task
using the phase-1 registry. A writer's Pi Agent brief must contain a separate
line `Task-ID: TASK-123` and use the reserved agent name.

The hook claims each reserved task only once. Rejected or interrupted dispatches
remain claimed until reconciled; do not remove the claim to retry. Allocate a
new correction task only after confirming the previous writer has stopped.
This is a cooperative dispatch gate for the documented Agent/subagent shape.
It cannot enforce native bridge calls, direct Bash writes, other agent types,
or workflow-script invocations. Verify the actual installed hook on the route
you intend to use.

For parallel writes, use explicit `Agent` calls with `isolation: "worktree"`
and disjoint file reservations. Supply the absolute registry path in each
brief and require writer preflight in the child. The worktree starts from
committed HEAD and ordinarily lacks the parent checkout's local guard marker
and registry. Put the [runtime file exclusions](../PI-V2-QUICKSTART.md#runtime-files)
in the committed baseline so generated state stays out of child commits.
Integrate each child branch and verify its diff against the reservation
before accepting it. Serialize when isolation or guard coverage is uncertain.

On Pi 1.5.2 with Pi Subagents 0.26.0, two fixture-driven background writers
passed through the real Pi Agent tool, guard and writer preflight. Both
reached a synchronization point in different worktrees. Each branch changed
only its reserved file and the parent checkout had neither file. The test
exercised local worktree placement and cooperative admission with scripted
model responses. Worktrees share a Git repository and do not restrict which
filesystem paths a tool can reach.

The [live bridge checks](PROVIDER-ROUTING.md#live-concurrent-writers) repeated
that isolation and admission verification through Antigravity and Claude
Bridge with live OpenCode Go writers.

For settings, configure.py previews and adds conservative defaults only;
existing keys are preserved. It does not modify provider credentials or
model metadata. Confirm the installed extension supports the keys before use.

Writer roles use `skills: false` to keep the global skill catalog out of each
child prompt. Put the relevant decision, scope and verification pointers in
the brief. The parent routes skills and dispatches through the guard.
Writers expose built-in coding tools and Pi Lens. Extension hooks, admission
checks and session records remain active. The read-only security reviewer uses
`extensions: false` because a built-in tool list alone leaves extension
tools available in the installed Pi Subagents version.

## Reconcile an uncertain writer

From the main checkout, inspect the child identity before retrying or
releasing its reservation.

```sh
python3 ~/agent-skills/runtime-v2/reconcile_session.py --project . --task TASK-123
```

For an isolated child, include `--worktree /path/from/dispatch` and
`--parent-session /path/to/parent.jsonl`. Use `--sessions` for a Pi profile
that stores sessions outside the default location. The helper matches the
first child brief to the claimed reservation and previews only the provider,
model and session ID. Add `--apply` to record an unambiguous identity.
Confirm the child stopped and verify the diff before finishing the task.

## Quick-fix benchmark

On December 3, 2026, Pi ran the same one-line stock-label fix in two
disposable repos with OpenCode Go DeepSeek Flash. Both runs produced the
exact expected diff and passed the same independent unit test. Wall time
starts at prompt dispatch and excludes Pi startup.

| Execution | Wall time | Model calls | Uncached input | Cache-read input |
| --- | ---: | ---: | ---: | ---: |
| Inline | 51.2 s | 7 | 44,980 | 265,472 |
| One guarded writer | 46.9 s | 8 | 77,639 | 231,424 |

The delegated row includes the parent and child. This single pair showed
more uncached input with delegation and similar overall token totals.
Provider latency and cache reuse can vary between runs.

With the same fixture and model, dropping the writer's inherited skill
catalog brought first-request input from 35,218 to 32,422 tokens. Limiting
its declared tools to built-ins and Pi Lens reduced the count from 62 to 20
and first-request input to 8,912 tokens. The last run passed the same exact
diff and unit test, used one guard claim and one preflight entry, and
reconciled the child session before marking the task implemented.

The [focused inline launch](../PI-V2-QUICKSTART.md#daily-use) declared eight
tools. On the same fixture it used 3,875 first-request input tokens and took
15.3 seconds, compared with 43,649 first-request input tokens and 51.2 seconds
for the original inline run. Both produced the exact diff and passed the
independent unit test. These are single-run measurements.

## Upstream references

- https://docs.pi.dev/latest/compaction
- https://docs.pi.dev/latest/extensions
- https://github.com/tintinweb/pi-subagents
- https://pi.dev/packages/@estebanforge/pi-antigravity-bridge
- https://pi.dev/packages/pi-claude-bridge

These are upstream current documentation, not proof of installed-version support.
