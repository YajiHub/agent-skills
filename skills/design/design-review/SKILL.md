---
name: design-review
description: Design and visually verify user interfaces, dashboards, charts and exported reports against requirements and reference designs.
---

# Design review

Identify user roles, tasks, design tokens, reference screenshots and constraints.
Specify page hierarchy, component behavior, loading/empty/error states,
responsive layouts, contrast, keyboard navigation and accessibility.
For each visual report, map question to accurate chart type, real fields, units,
aggregation, labels, missing values and export parity. Do not invent data.
Delegate design and data visualization separately when complexity warrants.
Inspect the running interface and compare screenshots at representative viewport
sizes before claiming visual verification. For exports, inspect generated PDF
and spreadsheet contents and totals. If visual access is unavailable, record
BLOCKED and provide a manual inspection checklist.

Use the source repository's quality-v2/DESIGN-BRIEF.md to define visual and
data acceptance before code. For web, use existing local browser inspection
or Playwright with stable test fixtures and viewport. For desktop/mobile, use
the platform's actual rendering/test workflow. Do not add a chart library
until the existing stack and design requirements justify it.
