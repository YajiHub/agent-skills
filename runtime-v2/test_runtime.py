import json
import tempfile
import unittest
from pathlib import Path

from audit import inspect_runtime
from checkpoint import save_checkpoint


class RuntimeTest(unittest.TestCase):
    def test_audit_excludes_credentials(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "auth.json").write_text('{"secret":"DO_NOT_REPORT"}')
            (root / "settings.json").write_text(json.dumps({
                "compaction": {"enabled": True, "reserveTokens": 16000,
                               "secret": "DO_NOT_REPORT"},
                "auth": "DO_NOT_REPORT"
            }))
            data = inspect_runtime(root)
            self.assertEqual(data["compaction"]["reserveTokens"], 16000)
            self.assertNotIn("DO_NOT_REPORT", json.dumps(data))

    def test_audit_reports_version_and_links(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            package = root / "npm/node_modules/@tintinweb/pi-subagents"
            package.mkdir(parents=True)
            (package / "package.json").write_text('{"version":"0.26.0"}')
            (root / "agents").mkdir()
            (root / "agents/Explore.md").write_text("agent")
            data = inspect_runtime(root)
            self.assertEqual(data["packages"]["@tintinweb/pi-subagents"], "0.26.0")
            self.assertTrue(data["agent_files"]["Explore.md"]["resolves"])

    def test_checkpoint_replaces_previous_state(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp)
            file = save_checkpoint(directory, {"next_action": "first"})
            save_checkpoint(directory, {"next_action": "second"})
            self.assertEqual(json.loads(file.read_text())["next_action"], "second")
            self.assertEqual(len(list(directory.iterdir())), 1)


if __name__ == "__main__":
    unittest.main()
