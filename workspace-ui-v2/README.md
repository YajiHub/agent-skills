# Pi Workspace UI v2

Graphite is an opaque WezTerm and Pi theme. Development is the startup layout.
Use `/workspace` to pick a mode or enter one directly, such as `/workspace review`.
The selected mode survives `/reload` in the same Pi process.

| Mode | Layout |
| --- | --- |
| Focus | Conversation and compact tool output while tools are active or need attention. |
| Development | Live thinking and tools, with a populated file dock and last-edit diff. |
| Orchestration | Compact tools and touched files alongside the existing subagent FleetView. |
| Review | Full tool history and a wider file dock with the last-edit diff. |
| Minimal | Conversation and compact footer. Use the shell outside Pi with the same WezTerm theme. |

The file dock collapses below 90 columns. The footer shows Git, provider,
model, reasoning, context, and token usage. Open `/agents` and `/tasks`
for more detail, `/pi-v2-context` and `/pi-v2-route` for runtime diagnostics,
and `/footer settings` to customize the footer.
Use `/blackhole-memory` for memory pipeline gauges and token counters.

## Apply or restore

In Ubuntu WSL, run `python3 ~/agent-skills/workspace-ui-v2/install.py` to preview
the file changes. Add `--apply` to back up and apply the configuration. The
installer prints the backup path under `~/.pi/agent/tmp`. Start a new Pi
process to load the profile.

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
