"""Cooperative, transactional task reservations for development work."""
import argparse
import json
import sqlite3
from pathlib import Path, PurePosixPath


def normalize(value):
    value = value.replace("\\", "/")
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or ":" in value or str(path) == ".":
        raise ValueError("Expected a nonempty repository-relative path")
    return str(path).casefold()


def overlaps(a, b):
    return a == b or a.startswith(b + "/") or b.startswith(a + "/")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", required=True, type=Path)
    sub = parser.add_subparsers(dest="action", required=True)
    reserve = sub.add_parser("reserve")
    reserve.add_argument("task")
    reserve.add_argument("--owner", required=True)
    reserve.add_argument("--path", action="append", required=True)
    record = sub.add_parser("record")
    record.add_argument("task")
    for field in ("provider", "model", "session"):
        record.add_argument("--" + field, required=True)
    finish = sub.add_parser("finish")
    finish.add_argument("task")
    finish.add_argument("--outcome", required=True, choices=("implemented", "blocked", "cancelled"))
    finish.add_argument("--evidence", required=True)
    sub.add_parser("list")
    args = parser.parse_args()
    args.db.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(args.db, timeout=15) as conn:
        conn.row_factory = sqlite3.Row
        conn.execute("""CREATE TABLE IF NOT EXISTS tasks (
            id TEXT PRIMARY KEY, owner TEXT NOT NULL, paths TEXT NOT NULL,
            status TEXT NOT NULL, provider TEXT, model TEXT, session TEXT,
            evidence TEXT)""")
        conn.execute("BEGIN IMMEDIATE")
        if args.action == "reserve":
            paths = sorted(set(map(normalize, args.path)))
            if conn.execute("SELECT 1 FROM tasks WHERE id=?", (args.task,)).fetchone():
                parser.error("Task ID already exists; reconcile instead of dispatching twice")
            for row in conn.execute("SELECT id, paths FROM tasks WHERE status='running'"):
                if any(overlaps(a, b) for a in paths for b in json.loads(row["paths"])):
                    parser.error("Path reservation conflicts with " + row["id"])
            conn.execute("INSERT INTO tasks (id,owner,paths,status) VALUES (?,?,?,'running')",
                         (args.task, args.owner, json.dumps(paths)))
        elif args.action == "record":
            if not all(value.strip() for value in (args.provider, args.model, args.session)):
                parser.error("Provider, model, and session must all be nonempty")
            row = conn.execute("SELECT session FROM tasks WHERE id=? AND status='running'",
                               (args.task,)).fetchone()
            if row is None or row["session"] is not None:
                parser.error("No unrecorded running task; reconcile existing invocation")
            conn.execute("UPDATE tasks SET provider=?,model=?,session=? WHERE id=?",
                         (args.provider, args.model, args.session, args.task))
        elif args.action == "finish":
            if not args.evidence.strip():
                parser.error("Completion requires evidence")
            if args.outcome == "implemented":
                row = conn.execute("SELECT provider,model,session FROM tasks "
                                   "WHERE id=? AND status='running'", (args.task,)).fetchone()
                tables = {row[0] for row in conn.execute(
                    "SELECT name FROM sqlite_master WHERE name IN ('dispatch_claims', 'writer_entries')"
                )}
                claimed = "dispatch_claims" in tables and conn.execute(
                    "SELECT 1 FROM dispatch_claims WHERE task_id=?", (args.task,)
                ).fetchone()
                if row and claimed:
                    entered = "writer_entries" in tables and conn.execute(
                        "SELECT 1 FROM writer_entries WHERE task_id=?", (args.task,)
                    ).fetchone()
                    if not all(value and value.strip() for value in row) or not entered:
                        parser.error("Guarded implementation requires a recorded child session and writer preflight")
            result = conn.execute("UPDATE tasks SET status=?,evidence=? WHERE id=? AND status='running'",
                                  (args.outcome, args.evidence, args.task))
            if result.rowcount != 1:
                parser.error("No running task with that ID")
        else:
            print(json.dumps([dict(row) for row in conn.execute("SELECT * FROM tasks ORDER BY id")], indent=2))


if __name__ == "__main__":
    main()
