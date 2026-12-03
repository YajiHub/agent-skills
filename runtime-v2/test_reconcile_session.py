import json
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from reconcile_session import reconcile, session_directory


class ReconcileTest(unittest.TestCase):
    def test_unique_session_and_no_automatic_completion(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            project = root / "demo"
            project.mkdir()
            db = root / "tasks.sqlite"
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute("CREATE TABLE tasks(id TEXT,owner TEXT,status TEXT,session TEXT,provider TEXT,model TEXT)")
                conn.execute("INSERT INTO tasks VALUES ('A','expressive-dev','running',NULL,NULL,NULL)")
                conn.execute("CREATE TABLE dispatch_claims(task_id TEXT)")
                conn.execute("INSERT INTO dispatch_claims VALUES ('A')")
            sessions = root / "sessions"
            directory = session_directory(sessions, project)
            directory.mkdir(parents=True)
            events = [
                {"type":"session","id":"child","cwd":str(project),"parentSession":"parent"},
                {"type":"model_change","provider":"opencode-go","modelId":"deepseek"},
                {"type":"session_info","name":"expressive-dev#id"},
                {"type":"message","message":{"role":"user","content":"Task-ID: A\nOrdinary documentation"}},
            ]
            (directory / "one.jsonl").write_text("\n".join(map(json.dumps,events)))
            self.assertEqual(reconcile(db,"A",project,sessions)["session"],"child")
            with closing(sqlite3.connect(db)) as conn:
                self.assertIsNone(conn.execute("SELECT session FROM tasks").fetchone()[0])
            reconcile(db,"A",project,sessions,True)
            with closing(sqlite3.connect(db)) as conn:
                self.assertEqual(conn.execute("SELECT status,session FROM tasks").fetchone(),
                                 ("running","child"))
            (directory / "two.jsonl").write_text("\n".join(map(json.dumps,events)))
            with self.assertRaises(ValueError):
                reconcile(db,"A",project,sessions)

            parent = root / "parent.jsonl"
            parent.write_text(json.dumps({"type": "session", "cwd": str(project)}))
            worktree = root / "pi-agent-copy"
            directory = session_directory(sessions, worktree)
            directory.mkdir()
            events[0].update(cwd=str(worktree), parentSession=str(parent))
            child = directory / "isolated.jsonl"
            child.write_text("\n".join(map(json.dumps, events)))
            with self.assertRaisesRegex(ValueError, "observed parent"):
                reconcile(db, "A", project, sessions, worktree=worktree)
            self.assertEqual(reconcile(db, "A", project, sessions, worktree=worktree,
                                       parent_session=parent)["session"], "child")
            events[1]["modelId"] = "different"
            child.write_text("\n".join(map(json.dumps, events)))
            with self.assertRaisesRegex(ValueError, "identity conflicts"):
                reconcile(db, "A", project, sessions, True, worktree=worktree,
                          parent_session=parent)
