"""Read the project data shown by the Pi workspace. Never update project state."""

import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "quality-v2"))
from quality_gate import validate


def git(project, *args):
    return subprocess.run(
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", "-C", str(project), *args],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
        errors="replace", timeout=2, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"},
    )


def tasks(database):
    if not database.is_file():
        return []
    conn = sqlite3.connect(database.resolve().as_uri() + "?mode=ro", uri=True, timeout=0.2)
    try:
        conn.row_factory = sqlite3.Row
        has_claims = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE name = 'dispatch_claims'"
        ).fetchone()
        claims = "EXISTS(SELECT 1 FROM dispatch_claims WHERE task_id = tasks.id)" if has_claims else "0"
        return [dict(row) for row in conn.execute(f"""
            SELECT id, owner, status, model, provider, paths, {claims} AS dispatched
            FROM tasks ORDER BY (status = 'running') DESC, rowid DESC LIMIT 12
        """)]
    finally:
        conn.close()


def snapshot(cwd):
    root = git(cwd, "rev-parse", "--show-toplevel")
    project = Path(root.stdout.rstrip("\n")) if root.returncode == 0 else cwd
    local = project / ".pi-project"
    result = {"tasks": [], "changes": [], "checks": []}
    if root.returncode == 0:
        revision = git(project, "rev-parse", "HEAD")
        status = git(project, "status", "--porcelain=v1", "-z", "--untracked-files=normal")
        if status.returncode == 0:
            changes = iter(status.stdout.split("\0"))
            entries = []
            for entry in changes:
                if entry:
                    code, filename = entry[:2], entry[3:]
                    entries.append((code.strip(), filename))
                    if "R" in code or "C" in code:
                        next(changes, None)
            result["changeCount"] = len(entries)
            result["changes"] = entries[:8]
        if revision.returncode == 0:
            stats = git(project, "diff", "--no-ext-diff", "--no-textconv", "--numstat", "HEAD", "--")
            if stats.returncode == 0:
                additions = deletions = 0
                for row in stats.stdout.splitlines():
                    added, _, tail = row.partition("\t")
                    removed, _, _ = tail.partition("\t")
                    if added.isdecimal() and removed.isdecimal():
                        additions += int(added)
                        deletions += int(removed)
                result["additions"] = additions
                result["deletions"] = deletions
    else:
        revision = None
    try:
        result["tasks"] = tasks(local / "tasks.sqlite")
    except (sqlite3.Error, ValueError):
        result["taskError"] = True

    matrix = local / "qa-matrix.json"
    if not matrix.is_file():
        return result
    try:
        data = json.loads(matrix.read_text())
        if not isinstance(data, dict) or not isinstance(data.get("cases"), list):
            raise ValueError("Invalid matrix")
        current = revision.stdout.strip() if revision and revision.returncode == 0 else ""
        checks = []
        for case in data["cases"]:
            if not isinstance(case, dict) or not isinstance(case.get("required"), list):
                continue
            evidence = case.get("evidence")
            for level in case["required"]:
                if not isinstance(level, str):
                    continue
                record = evidence.get(level) if isinstance(evidence, dict) else None
                state = "NOT RUN"
                if isinstance(record, dict) and isinstance(record.get("status"), str):
                    state = record["status"]
                    if not current or record.get("revision") != current:
                        state = "STALE " + state
                checks.append((str(case.get("id", "QA")), level, state))
        result["checks"] = checks[:10]
        result["checkCount"] = len(checks)
        if not data["cases"]:
            result["outcome"] = "No QA cases recorded"
        elif not current or data.get("revision") != current:
            result["outcome"] = "Evidence revision differs from HEAD"
        elif validate(data, project, current):
            result["outcome"] = "Evidence incomplete"
        elif result.get("changeCount") != 0:
            result["outcome"] = "Evidence complete for HEAD only"
        else:
            result["outcome"] = "Evidence records complete"
    except (OSError, ValueError, TypeError):
        result["outcome"] = "QA matrix unreadable"
    return result


if __name__ == "__main__":
    print(json.dumps(snapshot(Path(sys.argv[1]).resolve())))
