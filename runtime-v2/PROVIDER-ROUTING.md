# Provider routing evidence

Codex → Pi Agent → OpenCode Go was confirmed by a child session and one
registry claim. An initial Antigravity ACP smoke test reached the OpenCode Go
child with zero claims. The later Antigravity and Claude Bridge smoke tests
each recorded one claim and one writer preflight entry, and the handoff
records one expected README change in each test. The disposable Antigravity
and Claude runs are `pi-v2-smoke-_vkla_dq` and `pi-v2-smoke-wybqq06a`.

## Guarded dispatch

- Use the verified Pi `Agent` route with the project guard enabled. Confirm
  the claim and child preflight for each guarded write.
- Reconcile timed-out sessions before reassigning work.
- Verify guard coverage and worktree isolation before enabling parallel
  writers on a bridged route.
- Preserve bridge access controls when a tool is unavailable.

## Continuity

Each provider can maintain an independent conversation even when its Pi
session and project are shared. Treat the plan, decision records, handoff and
registry as the authority. On each provider switch, explicitly read these
records. A successful read-only handoff test demonstrates durable project
continuity, not that all historical conversation messages were synchronized.

The AGY bridge also has a digest option that controls forwarding of Pi-side
context. Review what will be shared with that provider before enabling it.
Never treat a provider's private conversation as an authoritative task ledger.

## Live concurrent writers

On December 3, 2026, Antigravity (`gemini-4-neon`) and Claude Bridge
(`claude-sonnet-5-5`) each dispatched two OpenCode Go DeepSeek Flash writers
through Pi `Agent` with explicit worktree isolation. Both disposable repos
rejected an overlapping path reservation before dispatch. Each pair reached
a shared test barrier in distinct worktrees. Each writer recorded one
guard claim and one preflight entry, and each branch changed only its
reserved file. Both parent checkouts remained clean. The child session
identities were reconciled before the registry recorded completion.

This covers these two provider routes with the current Pi configuration.
The [compaction checks](../context-v2/README.md) cover the local Pi session
lifecycle with a fixture and a live OpenCode Go recovery probe. Verify
compaction separately if relying on a bridge's native conversation.
