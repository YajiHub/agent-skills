import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).with_name("install-pi-v2.py")


class InstallerTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        self.repo, self.pi = root / "repo", root / "pi"
        (self.repo / ".git").mkdir(parents=True)
        self.pi.mkdir()
        # Staging import updates Pi v2 files atop an existing source checkout.
        for skill in ("system-archaeologist", "codebase-xray", "pair-navigator",
                      "rubber-duck-grill", "grill-me", "impeccable", "agent-browser",
                      "caveman", "superpower/systematic-debugging",
                      "superpower/test-driven-development",
                      "superpower/verification-before-completion",
                      "superpower/requesting-code-review"):
            path = self.repo / skill / "SKILL.md"
            path.parent.mkdir(parents=True)
            path.write_text("# Existing skill\n", encoding="utf-8")
        self.args = [sys.executable, str(SCRIPT), "--repo", str(self.repo),
                     "--pi", str(self.pi)]

    def run_cli(self, *flags):
        return subprocess.run([*self.args, *flags], text=True, capture_output=True)

    def test_preview_no_writes(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Preview only", result.stdout)
        self.assertFalse((self.repo / "orchestrate").exists())
        self.assertFalse((self.pi / "agents").exists())

    def test_existing_local_changes_are_preserved(self):
        path = self.repo / "PLAYBOOK.md"
        path.write_text("user changes", encoding="utf-8")
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Local changes", result.stderr)
        self.assertEqual(path.read_text(encoding="utf-8"), "user changes")

    def test_existing_runtime_file_conflict(self):
        (self.pi / "agents").mkdir()
        path = self.pi / "agents/architect.md"
        path.write_text("local agent", encoding="utf-8")
        result = self.run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Existing non-symlink", result.stderr)

    def test_all_components_install_and_second_preview_has_no_changes(self):
        settings = self.pi / "settings.json"
        settings.write_text('{"unrelated": true}', encoding="utf-8")
        result = self.run_cli("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        for rel in ("context-v2/tune.py", "quality-v2/quality_gate.py",
                    "quality-v2/project_setup.py", "quality-v2/verify_pilot.py",
                    "runtime-v2/writer_preflight.py", "runtime-v2/dashboard.py",
                    "runtime-v2/reconcile_session.py"):
            self.assertTrue((self.repo / rel).is_file(), rel)
        for rel in ("context-v2/pi-v2-context.ts", "runtime-v2/pi-v2-guard.ts",
                    "runtime-v2/pi-v2-route.ts"):
            link = self.pi / "extensions" / Path(rel).name
            self.assertEqual(link.resolve(), self.repo / rel)
        self.assertEqual((self.pi / "skills/wayfinder").resolve(), self.repo / "wayfinder")
        self.assertEqual((self.pi / "skills/system-archaeologist").resolve(),
                         self.repo / "system-archaeologist")
        self.assertEqual((self.pi / "skills/test-driven-development").resolve(),
                         self.repo / "superpower/test-driven-development")
        self.assertEqual(settings.read_text(encoding="utf-8"), '{"unrelated": true}')
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("already in place", result.stdout)


if __name__ == "__main__":
    unittest.main()
