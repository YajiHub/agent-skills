import sqlite3
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from writer_preflight import enter


class WriterTest(unittest.TestCase):
    def test_requires_real_parent_claim_and_never_double_enters(self):
        with tempfile.TemporaryDirectory() as temp:
            db = Path(temp) / "tasks.sqlite"
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute("CREATE TABLE tasks (id TEXT, owner TEXT, status TEXT, paths TEXT)")
                conn.execute("INSERT INTO tasks VALUES (?,?,?,?)", ("A","expressive-dev","running",'["README.md"]'))
                conn.execute("CREATE TABLE dispatch_claims (task_id TEXT PRIMARY KEY)")
            with self.assertRaises(ValueError):
                enter(db,"A","expressive-dev")
            with closing(sqlite3.connect(db)) as conn, conn:
                conn.execute("INSERT INTO dispatch_claims VALUES ('A')")
            with self.assertRaises(ValueError):
                enter(db,"A","test-engineer")
            self.assertEqual(enter(db,"A","expressive-dev"), ["README.md"])
            with self.assertRaises(ValueError):
                enter(db,"A","expressive-dev")
