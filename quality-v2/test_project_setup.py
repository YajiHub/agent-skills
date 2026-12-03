import json
import subprocess
import tempfile
import unittest
from pathlib import Path

from project_setup import setup


class ProjectSetupTest(unittest.TestCase):
    def test_preview_then_apply_preserves_existing(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            subprocess.run(["git", "init", "-q", str(root)], check=True)
            exclude = root / ".git/info/exclude"
            before = exclude.read_bytes()
            self.assertEqual(len(setup(root)), 2)
            self.assertFalse((root / ".pi-project").exists())
            self.assertEqual(exclude.read_bytes(), before)
            setup(root, True)
            guard = root / ".pi-project/guard.json"
            self.assertEqual(json.loads(guard.read_text()), {"enabled": False})
            guard.write_text('{"enabled":true}')
            self.assertEqual(setup(root, True), [])
            self.assertEqual(json.loads(guard.read_text()), {"enabled": True})
            self.assertEqual(exclude.read_bytes().count(b"/.pi-project/"), 1)
            status = subprocess.check_output(["git", "-C", str(root), "status", "--porcelain"])
            self.assertEqual(status, b"")
