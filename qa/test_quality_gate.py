import tempfile
import unittest
from pathlib import Path

from quality_gate import validate


class QualityTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.case = {"id": "A", "role": "cashier", "journey": "sale",
                     "expected": "receipt", "required": ["e2e", "visual"], "evidence": {}}
        self.matrix = {"revision": "abc", "cases": [self.case]}

    def item(self, **kw):
        return {"status": "PASS", "revision": "abc", "verifier": "reviewer",
                "method": "manual", "result": "observed", **kw}

    def test_incomplete_and_stale(self):
        self.case["evidence"]["e2e"] = self.item(revision="old")
        errors = validate(self.matrix, self.root, "abc")
        self.assertTrue(any("stale" in x for x in errors))
        self.assertTrue(any("visual" in x for x in errors))

    def test_visual_artifact_required(self):
        self.case["evidence"] = {"e2e": self.item(), "visual": self.item(artifact="missing.png")}
        self.assertTrue(validate(self.matrix, self.root, "abc"))
        self.case["evidence"]["visual"]["artifact"] = "../outside.png"
        self.assertTrue(validate(self.matrix, self.root, "abc"))

    def test_complete_records(self):
        (self.root / "screen.png").write_bytes(b"fixture")
        self.case["evidence"] = {"e2e": self.item(), "visual": self.item(artifact="screen.png")}
        self.assertEqual(validate(self.matrix, self.root, "abc"), [])

    def test_duplicate_cases(self):
        self.matrix["cases"].append(dict(self.case))
        self.assertTrue(any("duplicate" in e for e in validate(self.matrix, self.root, "abc")))
