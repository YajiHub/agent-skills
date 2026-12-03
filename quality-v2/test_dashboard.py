import importlib.util
import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path


spec = importlib.util.spec_from_file_location(
    "dashboard", Path(__file__).parents[1] / "runtime-v2/dashboard.py")
dashboard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dashboard)


class DashboardTest(unittest.TestCase):
    def test_readonly_and_claim_state(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "tasks.sqlite"
            self.assertEqual(dashboard.snapshot(path), ([], []))
            self.assertFalse(path.exists())
            with closing(sqlite3.connect(path)) as conn, conn:
                conn.execute("CREATE TABLE tasks (id TEXT, owner TEXT, status TEXT, model TEXT)")
                conn.execute("INSERT INTO tasks VALUES ('A','dev','running','model')")
                conn.execute("CREATE TABLE dispatch_claims (task_id TEXT)")
                conn.execute("INSERT INTO dispatch_claims VALUES ('A')")
            before = path.read_bytes()
            rows, claims = dashboard.snapshot(path)
            self.assertEqual(rows[0], ("A", "dev", "running", "model"))
            self.assertEqual(claims, ["A"])
            self.assertEqual(path.read_bytes(), before)
