# Quality v2

Use the role-based matrix and design brief for feature redesign, E2E QA and
release checks. The helper validates evidence records, not their truth.
An independent reviewer must still inspect the evidence and verify results.

For a new Git project, preview `project_setup.py --project /path/to/project`
and use `--apply` to initialize the local matrix and guard configuration.

Run `verify_pilot.py /tmp/pi-v2-pilot-…` to recheck the disposable reporting
pilot. The output lists known Pi Tasks and Pi Lens artifacts by path and
reports strict worktree cleanliness separately. Tracked changes and
unrecognized files still count against the pilot's expected scope.

1. Copy qa-matrix.json to a project-local acceptance matrix and fill every
   in-scope role/journey, including error/empty states, persistence, reports
   and exports. Mark blocked/not-run checks explicitly. Use only required
   evidence levels for each specific case.
2. Record each check as an evidence object containing status, revision,
   verifier, method, result, and artifact for visual/export checks.
3. Run quality_gate.py against the integrated commit and review the underlying
   evidence; do not interpret a green structural check as release approval.

## Visual testing from WSL

Use the existing agent-browser or installed Playwright for authorized local
development applications. Start the application with its normal test profile.
Use stable seeded data, fixed viewport, deterministic time where possible,
reduced animations, and capture screenshots in the same platform/environment
as the baseline. Use semantic assertions before screenshots. A screenshot
comparison checks appearance, not business correctness. Never expose a local
browser debugging port or transmit private screens to an external service.
For native Flutter/Windows apps where browser testing does not apply, use
the platform's approved screenshot or integration-test mechanism; record
BLOCKED when the environment cannot actually render the interface.

## Research

UI/UX Pro Max is useful for design-system and chart guidance; Stark for
platform-specific UX routing and reference-oriented design. Keep these as
optional design references rather than loading entire catalogs on every
agent task. Existing impeccable and agent-browser remain useful for execution.

- Use [VoltAgent](https://github.com/VoltAgent/awesome-claude-code-subagents)
  and [0xfurai](https://github.com/0xfurai/claude-code-subagents) to compare role
  briefs when adding a specialist. Define Pi tools, task boundaries and
  evidence locally.
- https://github.com/nextlevelbuilder/ui-ux-pro-max-skill
- https://github.com/f0d010c/stark
- https://playwright.dev/docs/test-snapshots
