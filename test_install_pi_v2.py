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
        for skill in ("skills/planning/system-archaeologist", "skills/planning/grill-me",
                      "skills/learning/codebase-xray", "skills/learning/pair-navigator",
                      "skills/learning/rubber-duck-grill", "skills/design/impeccable",
                      "skills/design/agent-browser", "skills/design/portfolio-card",
                      "skills/communication/caveman", "vendor/superpowers/systematic-debugging",
                      "vendor/superpowers/test-driven-development",
                      "vendor/superpowers/verification-before-completion",
                      "vendor/superpowers/requesting-code-review"):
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
        self.assertFalse((self.repo / "skills/delivery/orchestrate").exists())
        self.assertFalse((self.pi / "agents").exists())

    def test_existing_local_changes_are_preserved(self):
        path = self.repo / "docs/PLAYBOOK.md"
        path.parent.mkdir()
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

    def test_legacy_skill_links_are_migrated_after_preview(self):
        (self.pi / "skills").mkdir()
        paths = {
            "wayfinder": ("wayfinder", "skills/planning/wayfinder"),
            "test-driven-development": ("superpower/test-driven-development",
                                        "vendor/superpowers/test-driven-development"),
        }
        for name, (old, _) in paths.items():
            (self.pi / "skills" / name).symlink_to(self.repo / old)
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        for name, (old, _) in paths.items():
            self.assertEqual((self.pi / "skills" / name).readlink(), self.repo / old)
        result = self.run_cli("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name, (_, new) in paths.items():
            self.assertEqual((self.pi / "skills" / name).resolve(), self.repo / new)

    def test_other_skill_symlink_is_preserved(self):
        (self.pi / "skills").mkdir()
        link = self.pi / "skills/wayfinder"
        local_target = self.pi / "local-wayfinder"
        link.symlink_to(local_target)
        result = self.run_cli("--apply")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Different existing symlink", result.stderr)
        self.assertEqual(link.readlink(), local_target)

    def test_all_components_install_and_second_preview_has_no_changes(self):
        settings = self.pi / "settings.json"
        settings.write_text('{"unrelated": true}', encoding="utf-8")
        result = self.run_cli("--apply")
        self.assertEqual(result.returncode, 0, result.stderr)
        for name in ("quality_gate.py", "project_setup.py", "verify_pilot.py"):
            self.assertTrue((self.repo / "quality-v2" / name).is_file(), name)
        self.assertFalse((self.pi / "extensions").exists())
        self.assertEqual((self.pi / "skills/wayfinder").resolve(), self.repo / "skills/planning/wayfinder")
        self.assertEqual((self.pi / "skills/system-archaeologist").resolve(),
                         self.repo / "skills/planning/system-archaeologist")
        self.assertEqual((self.pi / "skills/test-driven-development").resolve(),
                         self.repo / "vendor/superpowers/test-driven-development")
        self.assertEqual(settings.read_text(encoding="utf-8"), '{"unrelated": true}')
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("already in place", result.stdout)


if __name__ == "__main__":
    unittest.main()
