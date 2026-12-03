"""Prepare a local Pi v2 state directory without enabling dispatch enforcement."""
import argparse
import json
import subprocess
from pathlib import Path


def git(root, *args, check=True):
    return subprocess.run(["git", "-C", str(root), *args],
                          capture_output=True, text=True, check=check)


def ignored(root, paths):
    result = git(root, "check-ignore", "--no-index", "--", *paths, check=False)
    if result.returncode not in (0, 1):
        result.check_returncode()
    return set(result.stdout.splitlines()) == set(paths)


def setup(root, apply=False):
    root = Path(git(root, "rev-parse", "--show-toplevel").stdout.strip()).resolve()
    local = root / ".pi-project"
    if local.is_symlink() or (local.exists() and not local.is_dir()):
        raise ValueError("Invalid .pi-project path")
    if git(root, "ls-files", "--", ".pi-project").stdout:
        raise ValueError("Runtime state is tracked under .pi-project; inspect the tracked files first")
    guard = local / "guard.json"
    matrix = local / "qa-matrix.json"
    for path in (guard, matrix):
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"Invalid state path: {path}")
    changes = []
    if not guard.exists():
        changes.append((guard, {"enabled": False}))
    if not matrix.exists():
        changes.append((matrix, {"revision": "", "cases": []}))
    # Test the database path itself so a rule for only one state file is insufficient.
    state_paths = (".pi-project/guard.json", ".pi-project/qa-matrix.json",
                   ".pi-project/tasks.sqlite", ".pi-project/handoff.json")
    needs_exclusion = not ignored(root, state_paths)
    exclude = Path(git(root, "rev-parse", "--path-format=absolute", "--git-path",
                       "info/exclude").stdout.strip())
    if needs_exclusion:
        if exclude.is_symlink() or (exclude.exists() and not exclude.is_file()):
            raise ValueError("Invalid Git local exclude file")
        print("ADD /.pi-project/ to", exclude)
    for path, _ in changes:
        print("CREATE", path)
    if apply:
        if needs_exclusion:
            exclude.parent.mkdir(parents=True, exist_ok=True)
            existing = exclude.read_bytes() if exclude.exists() else b""
            if b"/.pi-project/" not in existing.splitlines():
                with exclude.open("ab") as file:
                    file.write(b"\n/.pi-project/\n")
            if not ignored(root, state_paths):
                raise ValueError("Project Git rules override the local exclusion for .pi-project")
        local.mkdir(exist_ok=True)
        for path, value in changes:
            with path.open("x", encoding="utf-8") as file:
                json.dump(value, file, indent=2)
                file.write("\n")
    return changes


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--project", type=Path, default=Path.cwd())
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    try:
        setup(args.project, args.apply)
    except subprocess.CalledProcessError as error:
        p.error(error.stderr.strip() or "Git command failed")
    except (ValueError, OSError) as error:
        p.error(str(error))
    print("New guard configurations default to disabled. Existing settings are preserved.")
    if not args.apply:
        print("Preview only. Use --apply to create the listed files.")


if __name__ == "__main__":
    main()
