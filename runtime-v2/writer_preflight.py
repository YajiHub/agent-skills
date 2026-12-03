"""Cooperative writer admission: require a prior dispatch claim and unique entry."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def enter(db, task, agent):
    if not db.is_file():
        raise ValueError("Missing task registry")
    with closing(sqlite3.connect(db, timeout=10)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT owner,status,paths FROM tasks WHERE id=?", (task,)).fetchone()
        if not row or row[:2] != (agent, "running"):
            raise ValueError("Task not reserved for this writer")
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE name='dispatch_claims'").fetchone():
            raise ValueError("No prior dispatch claim; stop without editing")
        if not conn.execute("SELECT 1 FROM dispatch_claims WHERE task_id=?", (task,)).fetchone():
            raise ValueError("No prior dispatch claim; stop without editing")
        conn.execute("CREATE TABLE IF NOT EXISTS writer_entries (task_id TEXT PRIMARY KEY)")
        try:
            conn.execute("INSERT INTO writer_entries VALUES (?)", (task,))
        except sqlite3.IntegrityError as error:
            raise ValueError("Writer already entered; stop and reconcile") from error
        return json.loads(row[2])


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--db", required=True, type=Path)
    p.add_argument("--task", required=True)
    p.add_argument("--agent", required=True)
    args = p.parse_args()
    try:
        paths = enter(args.db, args.task, args.agent)
    except (sqlite3.Error, ValueError) as error:
        p.error(str(error))
    print(json.dumps({"admitted": True, "allowed_paths": paths}))


if __name__ == "__main__":
    main()
