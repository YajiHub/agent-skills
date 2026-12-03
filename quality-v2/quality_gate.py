"""Check completeness of a role-based acceptance matrix, not test correctness."""
import argparse
import json
from pathlib import Path


LEVELS = {"unit", "integration", "e2e", "visual", "export", "defensive-review"}


def validate(matrix, root, revision):
    errors = []
    if matrix.get("revision") != revision:
        errors.append("Matrix revision does not match integrated revision")
    cases = matrix.get("cases")
    if not isinstance(cases, list) or not cases:
        return errors + ["No acceptance cases"]
    ids = set()
    for case in cases:
        if not isinstance(case, dict):
            errors.append("Invalid case")
            continue
        label = case.get("id", "unknown")
        for field in ("id", "role", "journey", "expected"):
            if not isinstance(case.get(field), str) or not case[field].strip():
                errors.append(f"{label}: missing {field}")
        if not isinstance(label, str):
            errors.append("Invalid ID")
            continue
        if label in ids:
            errors.append(f"{label}: duplicate ID")
        ids.add(label)
        requires = case.get("required")
        if not isinstance(requires, list) or not requires or any(
            not isinstance(level, str) or level not in LEVELS for level in requires
        ):
            errors.append(f"{label}: invalid required evidence levels")
            continue
        evidence = case.get("evidence", {})
        if not isinstance(evidence, dict):
            errors.append(f"{label}: invalid evidence")
            continue
        for level in requires:
            item = evidence.get(level)
            if not isinstance(item, dict) or item.get("status") != "PASS":
                errors.append(f"{label}: {level} missing PASS evidence")
                continue
            if item.get("revision") != revision:
                errors.append(f"{label}: stale {level} evidence")
            for field in ("verifier", "method", "result"):
                if not isinstance(item.get(field), str) or not item[field].strip():
                    errors.append(f"{label}: {level} missing {field}")
            artifact = item.get("artifact")
            if level in {"visual", "export"} and not isinstance(artifact, str):
                errors.append(f"{label}: {level} artifact required")
            if isinstance(artifact, str):
                path = (root / artifact).resolve()
                if not path.is_relative_to(root.resolve()) or not path.is_file():
                    errors.append(f"{label}: {level} artifact missing or outside workspace")
                elif level == "visual" and path.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
                    errors.append(f"{label}: visual evidence must be an image")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matrix", type=Path)
    parser.add_argument("--revision", required=True)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    matrix = json.loads(args.matrix.read_text(encoding="utf-8"))
    if not isinstance(matrix, dict):
        parser.error("Expected a matrix object")
    errors = validate(matrix, args.root, args.revision)
    if errors:
        print("\n".join(errors))
        raise SystemExit(1)
    print("Evidence records complete. Independent verification is still required.")


if __name__ == "__main__":
    main()
