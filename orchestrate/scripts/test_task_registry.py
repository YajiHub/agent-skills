import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


class RegistryTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.cmd = [sys.executable, str(Path(__file__).with_name("task_registry.py")),
                    "--db", str(Path(self.directory.name) / "tasks.sqlite")]

    def run_cli(self, *args, succeeds=True):
        result = subprocess.run(self.cmd + list(args), capture_output=True, text=True)
        self.assertEqual(result.returncode == 0, succeeds, result.stderr)
        return result

    def reserve(self, task, path, succeeds=True):
        return self.run_cli("reserve", task, "--owner", "dev", "--path", path,
                            succeeds=succeeds)

    def test_duplicate_and_overlap(self):
        self.reserve("A", "lib")
        self.reserve("A", "other", False)
        self.reserve("B", "lib/feature.dart", False)
        self.reserve("C", "LIB\\feature.dart", False)
        self.reserve("D", "test")
        self.run_cli("finish", "A", "--outcome", "implemented", "--evidence", "test passed")
        self.reserve("B", "lib/feature.dart")

    def test_provider_handoff_and_unconfirmed_retry(self):
        self.reserve("A", "lib/a")
        args = ("record", "A", "--provider", "p", "--model", "m", "--session", "123")
        self.run_cli(*args)
        self.run_cli(*args, succeeds=False)
        rows = json.loads(self.run_cli("list").stdout)
        self.assertEqual(rows[0]["session"], "123")
        self.assertEqual(rows[0]["status"], "running")

    def test_concurrent_claim(self):
        args = ["reserve", "A", "--owner", "dev", "--path", "lib/a"]
        processes = [subprocess.Popen(self.cmd + args, stdout=subprocess.PIPE,
                                      stderr=subprocess.PIPE) for _ in range(2)]
        for process in processes:
            process.communicate(timeout=20)
        self.assertEqual(sum(p.returncode == 0 for p in processes), 1)

    def test_invalid_path(self):
        self.reserve("A", "../outside", False)
        self.reserve("A", "C:/outside", False)

    def test_guarded_finish_requires_identity_and_entry(self):
        self.reserve("A", "lib/a")
        with sqlite3.connect(self.cmd[-1]) as conn:
            conn.execute("CREATE TABLE dispatch_claims (task_id TEXT PRIMARY KEY)")
            conn.execute("INSERT INTO dispatch_claims VALUES ('A')")
        finish = ("finish", "A", "--outcome", "implemented", "--evidence", "test passed")
        self.run_cli(*finish, succeeds=False)
        self.run_cli("record", "A", "--provider", "p", "--model", "m", "--session", "123")
        self.run_cli(*finish, succeeds=False)
        with sqlite3.connect(self.cmd[-1]) as conn:
            conn.execute("CREATE TABLE writer_entries (task_id TEXT PRIMARY KEY)")
            conn.execute("INSERT INTO writer_entries VALUES ('A')")
        self.run_cli(*finish)


if __name__ == "__main__":
    unittest.main()
