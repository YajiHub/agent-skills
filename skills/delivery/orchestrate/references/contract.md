# Task coordination contract

Keep architecture in SYSTEM_ATLAS, decisions in planning, progress in the active plan, and session history in docs/sessions. The local registry is solely for runtime reservations and invocation records. Do not commit its database or put credentials into records.

Add `.pi-project/tasks.sqlite*` to the local project's Git exclusions before
using the registry. The database should live in the main project checkout and
be passed by absolute path from secondary worktrees.

Use Python 3 and the bundled script:

```sh
python <skill>/scripts/task_registry.py --db .pi-project/tasks.sqlite reserve TASK-012 --owner expressive-dev --path lib/example.dart --path test/example_test.dart
python <skill>/scripts/task_registry.py --db .pi-project/tasks.sqlite record TASK-012 --provider opencode-go --model deepseek-v4.1-flash --session SESSION_ID
python <skill>/scripts/task_registry.py --db .pi-project/tasks.sqlite list
python <skill>/scripts/task_registry.py --db .pi-project/tasks.sqlite finish TASK-012 --outcome implemented --evidence "focused test command and result"
```

Reserve exact repository-relative files or directory prefixes (directory reservations cover descendants). Use the same database from all worktrees of a project, not separate copies. Resolve uncertain sessions before finishing or reassigning a reservation. Readers do not need a reservation; any write requires one. The registry protects cooperating callers; it is not a filesystem sandbox or proof that an editor obeyed its brief.

The orchestrator owns plan transitions and acceptance. An implemented reservation may be released after the actual agent is confirmed stopped, not while it is still writing. A later correction gets a new task ID linked in the plan.
For a guarded implementation, the registry requires recorded child identity
and writer preflight before it accepts `finish --outcome implemented`. For an
uncertain child, use [session reconciliation](https://github.com/YajiHub/pi.dev/blob/main/workflows/runtime/README.md#reconcile-an-uncertain-writer)
before deciding whether to finish or retry.

For every task, record:
- goal and owner (human / together / agent)
- baseline revision, dependencies, allowed paths
- role-based acceptance scenarios and evidence requirements
- actual provider/model/session, status, blockers
- exact command or observation and result; known untested behavior

For a provider switch, record the active plan pointer, latest revision, outstanding decisions, running sessions, verification evidence pointers, and next action. Never include API keys or authentication files.
