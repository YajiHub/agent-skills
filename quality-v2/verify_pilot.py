"""Independently verify the disposable reporting pilot; never modify task state."""
import argparse
import json
import os
import re
import sqlite3
import subprocess
import sys
from contextlib import closing
from pathlib import Path


EXPECTED = {"reports.py", "tests/test_reports.py", "planning/pilot.md"}
LENS_LOGS = {
    "bus-events.log", "cascade.log", "extension.log", "latency.log",
    "read-guard.log", "review-graph.log", "sessionstart.log", "tree-sitter.log",
    "word-index.log",
}
TASK_FILE = re.compile(
    r"\.pi/tasks/tasks-[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}\.json"
)


def runtime_artifact(status):
    if not status.startswith("?? "):
        return None
    path = status[3:]
    if TASK_FILE.fullmatch(path):
        return "pi-tasks"
    filename = path.removeprefix(".pi-lens-probe-home/")
    if filename != path and (
        filename in LENS_LOGS or re.fullmatch(r"logs/\d{4}-\d{2}-\d{2}\.jsonl", filename)
    ):
        return "pi-lens"
    return None


def verify(root):
    def git(*args):
        return subprocess.run(["git", "-C", str(root), *args], capture_output=True,
                              text=True, check=True).stdout

    if git("log", "-1", "--format=%s").strip() != "test: pilot baseline":
        raise ValueError("Unexpected pilot baseline")
    statuses = git("status", "--porcelain", "--untracked-files=all").splitlines()
    changed = {entry[3:] for entry in statuses}
    artifacts = {entry[3:]: owner for entry in statuses if (owner := runtime_artifact(entry))}
    unexpected = changed - EXPECTED - artifacts.keys()
    db = root / ".pi-project/tasks.sqlite"
    with closing(sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)) as conn:
        conn.row_factory = sqlite3.Row
        row = conn.execute("SELECT * FROM tasks WHERE id=?", ("PILOT-001",)).fetchone()
        task = dict(row) if row else {}
        counts = {}
        for table in ("dispatch_claims", "writer_entries"):
            exists = conn.execute("SELECT 1 FROM sqlite_master WHERE name=?", (table,)).fetchone()
            counts[table] = conn.execute(f"SELECT count(*) FROM {table} WHERE task_id=?",
                                         ("PILOT-001",)).fetchone()[0] if exists else 0
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
    tests = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"],
                           cwd=root, env=env, capture_output=True, text=True, timeout=30)
    diff = subprocess.run(["git", "-C", str(root), "diff", "--check"], capture_output=True, text=True)
    checks = {
        "expected_files_changed": EXPECTED <= changed,
        "no_unexpected_paths_except_reported_runtime_artifacts": not unexpected,
        "exact_reservation": set(json.loads(task.get("paths", "[]"))) == EXPECTED - {"planning/pilot.md"},
        "one_dispatch_and_writer": all(n == 1 for n in counts.values()),
        "correct_provider_model": task.get("provider") == "opencode-go" and task.get("model") == "deepseek-v4.1-flash",
        "session_recorded": bool(task.get("session")),
        "reservation_finished": task.get("status") == "implemented" and bool(task.get("evidence")),
        "plan_acceptance_recorded": "Status: ACCEPTED" in (root / "planning/pilot.md").read_text(encoding="utf-8"),
        "tests_pass": tests.returncode == 0 and "Ran 0 tests" not in tests.stderr,
        "diff_clean": diff.returncode == 0,
    }
    return {"checks": checks, "registry": task, "counts": counts, "worktree_status": statuses,
            "runtime_artifacts": artifacts, "unexpected_paths": sorted(unexpected),
            "strict_scope_clean": not unexpected and not artifacts,
            "test_output": tests.stderr + tests.stdout,
            "pilot_checks_pass": all(checks.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    root = parser.parse_args().project.resolve()
    if not root.name.startswith("pi-v2-pilot-") or not (root / ".pi-project/guard.json").is_file():
        parser.error("Expected a disposable Pi v2 pilot project")
    data = verify(root)
    print(json.dumps(data, indent=2))
    return 0 if data["pilot_checks_pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
