"""Reconcile one reserved task with independently observed Pi session metadata."""
import argparse
import json
import re
import sqlite3
from contextlib import closing
from pathlib import Path


def session_directory(sessions, cwd):
    slug = re.sub(r"[/\\:]", "-", str(cwd).lstrip("/\\"))
    return sessions / f"--{slug}--"


def events(path):
    # Session headers and the first brief occur near the start of the file.
    with path.open("rb") as stream:
        remaining = 1024 * 1024
        for _ in range(30):
            line = stream.readline(remaining + 1)
            remaining -= len(line)
            if not line or remaining < 0:
                return
            try:
                entry = json.loads(line)
            except ValueError:
                return
            if not isinstance(entry, dict):
                return
            yield entry


def extract(path, task, owner, cwd, parent_session=None):
    with closing(events(path)) as entries:
        header = next(entries, {})
        if (header.get("type") != "session" or header.get("cwd") != str(cwd)
                or not header.get("parentSession")):
            return
        if parent_session and header["parentSession"] != str(parent_session):
            return
        info = {"session": header.get("id")}
        agent = ""
        for event in entries:
            kind = event.get("type")
            if kind == "model_change":
                info.update(provider=event.get("provider"), model=event.get("modelId"))
            elif kind == "session_info":
                agent = event.get("name", "")
            message = event.get("message")
            if kind != "message" or not isinstance(message, dict) or message.get("role") != "user":
                continue
            content = message.get("content", "")
            if isinstance(content, list):
                content = "\n".join(c["text"] for c in content if isinstance(c, dict)
                                    and c.get("type") == "text" and isinstance(c.get("text"), str))
            if (isinstance(content, str) and isinstance(agent, str)
                    and agent.split("#", 1)[0] == owner
                    and all(isinstance(info.get(k), str) and info[k]
                            for k in ("session", "provider", "model"))
                    and re.search(r"^Task-ID:[ \t]*" + re.escape(task) + r"[ \t]*$", content, re.M)):
                return info
            return


def reconcile(db, task, project, sessions, apply=False, *, worktree=None, parent_session=None):
    if not db.is_file():
        raise ValueError("Registry missing")
    project = project.resolve()
    cwd = worktree.resolve() if worktree else project
    if worktree:
        if not parent_session:
            raise ValueError("Specify the observed parent session file for an isolated worktree")
        parent_session = parent_session.resolve(strict=True)
        with closing(events(parent_session)) as entries:
            header = next(entries, {})
        if header.get("type") != "session" or header.get("cwd") != str(project):
            raise ValueError("Parent session does not match the registry project")

    uri = db.resolve().as_uri() + "?mode=" + ("rw" if apply else "ro")
    with closing(sqlite3.connect(uri, uri=True)) as conn, conn:
        row = conn.execute("SELECT owner,status,provider,model,session FROM tasks WHERE id=?",
                           (task,)).fetchone()
        if not row or row[1] != "running":
            raise ValueError("Expected a running reservation")
        if (not conn.execute("SELECT 1 FROM sqlite_master WHERE name='dispatch_claims'").fetchone()
                or not conn.execute("SELECT 1 FROM dispatch_claims WHERE task_id=?", (task,)).fetchone()):
            raise ValueError("No dispatch claim; investigate instead of recording")
        directory = session_directory(sessions.resolve(), cwd)
        if directory.is_symlink():
            raise ValueError("Project session directory is a symlink")
        match = None
        for path in directory.glob("*.jsonl"):
            if path.is_symlink() or not path.is_file():
                continue
            candidate = extract(path, task, row[0], cwd, parent_session)
            if candidate:
                if match:
                    raise ValueError("More than one matching child session")
                match = candidate
        if not match:
            raise ValueError("Expected exactly one matching child session")
        identity = (match["provider"], match["model"], match["session"])
        if any(row[2:]) and row[2:] != identity:
            raise ValueError("Recorded identity conflicts with the observed child session")
        if apply and row[2:] != identity:
            updated = conn.execute("UPDATE tasks SET provider=?,model=?,session=? "
                                   "WHERE id=? AND owner=? AND status='running' "
                                   "AND provider IS NULL AND model IS NULL AND session IS NULL "
                                   "AND EXISTS (SELECT 1 FROM dispatch_claims WHERE task_id=?)",
                                   (*identity, task, row[0], task))
            if updated.rowcount != 1:
                raise ValueError("Reservation changed during reconciliation")
        return match


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", type=Path, required=True)
    p.add_argument("--task", required=True)
    p.add_argument("--sessions", type=Path, default=Path.home() / ".pi/agent/sessions")
    p.add_argument("--worktree", type=Path, help="Observed isolated child cwd")
    p.add_argument("--parent-session", type=Path, help="Observed Pi parent session file")
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    root = args.project.resolve()
    try:
        print(json.dumps(reconcile(root / ".pi-project/tasks.sqlite", args.task,
                                   root, args.sessions, args.apply, worktree=args.worktree,
                                   parent_session=args.parent_session), indent=2))
    except (ValueError, sqlite3.Error, OSError) as error:
        p.error(str(error))
    print("Identity recorded only; confirm the agent stopped and verify the diff before finishing." if args.apply
          else "Preview only; no task state changed.")


if __name__ == "__main__":
    main()
