"""Atomically claim one existing registry task before Pi dispatches a writer."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path


def claim(db, task, agent, invocation):
    if not db.is_file():
        raise ValueError("Registry does not exist; reserve task first")
    with closing(sqlite3.connect(db, timeout=10)) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute("SELECT owner,status FROM tasks WHERE id=?", (task,)).fetchone()
        if row != (agent, "running"):
            raise ValueError("Task is not reserved for this agent")
        conn.execute("""CREATE TABLE IF NOT EXISTS dispatch_claims (
            task_id TEXT PRIMARY KEY, invocation TEXT NOT NULL)""")
        try:
            conn.execute("INSERT INTO dispatch_claims VALUES (?,?)", (task, invocation))
        except sqlite3.IntegrityError as error:
            raise ValueError("Task was already dispatched; reconcile before retrying") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, required=True)
    parser.add_argument("--task", required=True)
    parser.add_argument("--agent", required=True)
    parser.add_argument("--invocation", required=True)
    args = parser.parse_args()
    try:
        claim(args.db, args.task, args.agent, args.invocation)
    except (ValueError, sqlite3.Error) as error:
        parser.error(str(error))
    print("Claimed")


if __name__ == "__main__":
    main()
