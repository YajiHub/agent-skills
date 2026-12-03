import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from dispatch_gate import claim


class GateTest(unittest.TestCase):
    def test_only_one_dispatch_per_reserved_task(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "tasks.sqlite"
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute("CREATE TABLE tasks (id TEXT, owner TEXT, status TEXT)")
                conn.execute("INSERT INTO tasks VALUES ('A','expressive-dev','running')")
            with self.assertRaises(ValueError):
                claim(db, "A", "test-engineer", "call-0")
            claim(db, "A", "expressive-dev", "call-1")
            with self.assertRaises(ValueError):
                claim(db, "A", "expressive-dev", "call-2")
            with closing(sqlite3.connect(db)) as conn, conn:
                self.assertEqual(conn.execute("SELECT invocation FROM dispatch_claims").fetchone(),
                                 ("call-1",))

    def test_missing_or_finished_task(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "tasks.sqlite"
            with self.assertRaises(ValueError):
                claim(db, "A", "expressive-dev", "call")
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute("CREATE TABLE tasks (id TEXT, owner TEXT, status TEXT)")
                conn.execute("INSERT INTO tasks VALUES ('A','expressive-dev','implemented')")
            with self.assertRaises(ValueError):
                claim(db, "A", "expressive-dev", "call")
