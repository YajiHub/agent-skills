"""Compact read-only dashboard for a project's Pi task registry."""
import argparse
import sqlite3
import time
from collections import Counter
from contextlib import closing
from pathlib import Path


def snapshot(db):
    if not db.is_file():
        return [], []
    uri = db.resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True, timeout=2)) as conn:
        rows = conn.execute("SELECT id,owner,status,model FROM tasks ORDER BY id").fetchall()
        claims = []
        if conn.execute("SELECT 1 FROM sqlite_master WHERE name='dispatch_claims'").fetchone():
            claims = [row[0] for row in conn.execute("SELECT task_id FROM dispatch_claims")]
    return rows, claims


def render(db):
    rows, claims = snapshot(db)
    counts = Counter(row[2] for row in rows)
    print("PI V2  |  TASK CONTROL")
    print("  ".join(f"{key.upper()} {value}" for key, value in sorted(counts.items()))
          or "No tasks reserved")
    print("-" * 64)
    for task, owner, status, model in rows:
        if status == "running":
            state = "DISPATCHED" if task in claims else "RESERVED"
        else:
            state = status.upper()
        print(f"{task[:20]:20} {state:12} {owner[:20]}")
        if model:
            print(f"  model: {model[:55]}")
    print("Read-only; acceptance evidence lives in the plan.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=Path(".pi-project/tasks.sqlite"))
    parser.add_argument("--watch", type=float, default=0)
    args = parser.parse_args()
    while True:
        try:
            if args.watch:
                print("\033[2J\033[H", end="")
            render(args.db)
        except sqlite3.Error:
            print("Registry temporarily unavailable; retry after active transaction.")
        if args.watch <= 0:
            break
        time.sleep(max(1, args.watch))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
