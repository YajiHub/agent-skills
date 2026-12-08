# QA kit

Templates and a small checker for role-based acceptance testing. Use them for
feature redesigns, end-to-end QA and release checks.

| File | Use |
| --- | --- |
| `qa-matrix.json` | Copy into the project and list every in-scope role and journey, including error and empty states, persistence, reports and exports. |
| `DESIGN-BRIEF.md` | Define visual and interaction acceptance before UI or report work. |
| `quality_gate.py` | Check that the matrix is complete for an integrated revision. |

1. Copy `qa-matrix.json` into the project and fill it before implementation
   starts. Mark blocked or not-run checks explicitly, and require only the
   evidence levels each case needs.
2. Record each check as an evidence object with status, revision, verifier,
   method, result, and an artifact for visual or export checks.
3. Run `python3 quality_gate.py` against the integrated commit, then review the
   underlying evidence. The checker validates that evidence is recorded, not
   that it is true; a passing run is not release approval.

## Visual testing

Start the application with its normal test profile. Use stable seeded data, a
fixed viewport, deterministic time where possible and reduced animations.
Capture screenshots in the same environment as the baseline, and make semantic
assertions before comparing screenshots: a screenshot checks appearance, not
business correctness. Never expose a local browser debugging port or send
private screens to an external service. When the environment cannot render
the interface, record the check as BLOCKED.

## References

- [VoltAgent subagents](https://github.com/VoltAgent/awesome-claude-code-subagents)
  and [0xfurai subagents](https://github.com/0xfurai/claude-code-subagents) for
  comparing role briefs
- [UI/UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) and
  [Stark](https://github.com/f0d010c/stark) for design-system guidance
- [Playwright snapshot testing](https://playwright.dev/docs/test-snapshots)
