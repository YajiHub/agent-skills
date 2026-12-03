"""Apply workspace UI patches to the corresponding tested extension versions."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


SOURCE = Path(__file__).resolve().parent
PATCHES = (
    ("pi-split-view", "1.5.0", "split-view.ts", "split-view-1.5.0.patch"),
    ("@juanbenjumea/pi-dynamic-footer", "0.2.0", "observability.ts", "footer-0.2.0.patch"),
)
UPGRADES = {
    "pi-split-view": ("split-view-transcript.patch", "split-view-refinement.patch", "split-view-orchestration-upgrade.patch"),
    "@juanbenjumea/pi-dynamic-footer": ("footer-transcript.patch", "footer-refinement.patch"),
}


def apply_patch(root, spec, check=False):
    name, expected, filename, patch = spec
    package = root / "npm/node_modules" / name
    target = package / filename
    version = json.loads((package / "package.json").read_text())["version"]
    if version != expected:
        raise ValueError(f"{name} workspace patch requires {expected} (found {version})")
    command = ["patch", "--force", "--fuzz=0", "-p1", "-i", str(SOURCE / patch)]
    options = {"cwd": package, "capture_output": True, "text": True}
    if subprocess.run(command + ["--reverse", "--dry-run"], **options).returncode == 0:
        return None
    for candidate in (patch, *UPGRADES.get(name, ())):
        command[-1] = str(SOURCE / candidate)
        if subprocess.run(command + ["--dry-run"], **options).returncode == 0:
            break
    else:
        raise ValueError(f"{name} source does not match the verified patch baseline")
    if check:
        return target
    original = target.read_bytes()
    with tempfile.NamedTemporaryFile(dir=package, prefix=".workspace-ui-", delete=False) as temp:
        staged = Path(temp.name)
    try:
        subprocess.run(command + ["--output", str(staged)], check=True, **options)
        if target.read_bytes() != original:
            if target.read_bytes() == staged.read_bytes():
                return None
            raise ValueError(f"{name} changed during patch application")
        staged.chmod(target.stat().st_mode & 0o777)
        os.replace(staged, target)
        return target
    finally:
        staged.unlink(missing_ok=True)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pi", type=Path, default=Path.home() / ".pi/agent")
    cli.add_argument("--check", action="store_true")
    args = cli.parse_args()
    failed = False
    for spec in PATCHES:
        try:
            apply_patch(args.pi, spec, args.check)
        except (OSError, ValueError, subprocess.SubprocessError) as error:
            failed = True
            print(f"Pi Workspace UI: {error}", file=sys.stderr)
    if failed:
        cli.exit(1)


if __name__ == "__main__":
    main()
