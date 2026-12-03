"""Regression check for recorded verification and working-tree changes."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile


reader = Path(__file__).with_name("project-snapshot.py")


def run(*command):
    return subprocess.check_output(command, text=True).strip()


with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    run("git", "-C", directory, "init", "-q")
    sample = root / "sample.txt"
    sample.write_text("before\n")
    run("git", "-C", directory, "add", "sample.txt")
    run("git", "-C", directory, "-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
        "commit", "--no-gpg-sign", "-qm", "Baseline")
    revision = run("git", "-C", directory, "rev-parse", "HEAD")
    local = root / ".pi-project"
    local.mkdir()
    (root / ".git/info/exclude").write_text(".pi-project/\n")
    record = {"status": "PASS", "revision": revision, "verifier": "Fixture", "method": "test", "result": "PASS"}
    matrix = {"revision": revision, "cases": [
        {"id": "QA-1", "role": "developer", "journey": "render", "expected": "visible",
         "required": ["unit"], "evidence": {"unit": record}}
    ]}
    path = local / "qa-matrix.json"
    path.write_text(json.dumps(matrix))

    def read():
        return json.loads(run(sys.executable, "-B", str(reader), directory))

    assert read()["outcome"] == "Evidence records complete"
    sample.write_text("after\n")
    changed = read()
    assert changed["changes"] == [["M", "sample.txt"]]
    assert (changed["additions"], changed["deletions"]) == (1, 1)
    assert changed["outcome"] == "Evidence complete for HEAD only"
    record["revision"] = "earlier"
    path.write_text(json.dumps(matrix))
    stale = read()
    assert stale["checks"] == [["QA-1", "unit", "STALE PASS"]]
    assert stale["outcome"] == "Evidence incomplete"
    print("PASS working-tree changes and current, stale, and incomplete evidence")
