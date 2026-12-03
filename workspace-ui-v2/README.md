# Pi Workspace UI v2

Graphite is an opaque WezTerm and Pi theme. Development is the startup layout.
Use `/workspace` to pick a mode or enter one directly, such as `/workspace review`.
The selected mode survives `/reload` in the same Pi process.

| Mode | Layout |
| --- | --- |
| Focus | Conversation with a small Focus and agent strip above the editor. Active tools can still surface as needed. |
| Development | Activity header, live thinking and compact tool summaries, plus Files and a content-sized last-edit diff. |
| Orchestration | Agents and registered tasks on the left, conversation in the center, and recorded verification and changes on the right. |
| Review | A wider file and diff dock, with expanded tool detail when active or pinned. |
| Minimal | Conversation and one status row. |

The file dock collapses below 90 columns. The footer shows Git, provider,
model, reasoning, context, and token usage. The second row includes available
quota and Lens issue counts. Open `/workspace-status` for model limits,
quota windows and extension details. Open `/agents` and `/tasks`
for more detail, `/pi-v2-context` and `/pi-v2-route` for runtime diagnostics,
and `/footer settings` to customize the footer.
Use `/blackhole-memory` for memory pipeline gauges and token counters.

Use `/workspace-pin thinking` or `/workspace-pin tools` to toggle pinning.
`/workspace-pin off` clears both. Pins are session-local and stay hidden in
Minimal. Use the tool panel's expand button or `/split-tools-view` for
details, and `/lens-widget-toggle` for the Lens file diagnostics.

In fullscreen Pi, Clean is the default transcript. Click a turn's Audit
row or use `/transcript-audit` to open its recorded arguments, output,
reasoning summary, and agent updates. `/transcript-audit latest` toggles
the latest turn. `/transcript detailed` restores Pi's original technical
transcript and its usual expansion controls. The transcript choice lasts
through `/reload` and a fresh process starts in Clean.

Clean keeps user-entered shell output, meaningful failures and warnings,
and native approval dialogs visible. For unusually phrased requests,
use the audit row to find captured tool output. Audit data comes from
native transcript rows. Tools that spool full output retain their original
output-file reference. Use `/workspace-pin orchestration` to keep the side
panes open in an empty workspace.

Orchestration shows both columns at 128 characters and wider. Below that the
Evidence pane folds away. Below 98 columns the agent pane also folds away and
the compact agent status and native commands remain available. Agent data
comes from Pi Subagents events. Model and token counts appear once reported.
Task data comes from the project's reservation registry. The Evidence pane
reads Git changes and the local QA matrix and identifies incomplete or stale
records. Evidence completeness refers to the recorded commit.

## Apply or restore

In Ubuntu WSL, run `python3 ~/agent-skills/workspace-ui-v2/install.py` to preview
the file changes. Add `--apply` to back up and apply the configuration. The
installer prints the backup path under `~/.pi/agent/tmp`. Start a new Pi
process to load the profile.

For an existing Graphite installation, add `--patches-only` to preview or
apply the extension changes while keeping the current UI preferences.
Use `--refinement-only` to apply the related presentation preferences too,
including Lens and Subagents display settings.

To restore the prior configuration, run
`python3 ~/agent-skills/workspace-ui-v2/install.py --rollback <backup-path>`
with the printed path, then restart Pi. Restore before updating extensions
if you want the previous extension source as well as the previous settings.

## Extension updates

The Pi wrapper reapplies the patches to Split View 1.5.0 and Dynamic Footer
0.2.0 when their source matches the tested baseline. It reports a
compatibility warning if the version or source changes and continues
starting Pi. After an extension update, check that `/workspace` still loads
and verify the patches against the new versions before updating them here.
