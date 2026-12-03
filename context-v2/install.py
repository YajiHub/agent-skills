"""Install the read-only context command and helper into the Pi source repo."""
import argparse
import os
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path.home() / "agent-skills")
    p.add_argument("--pi", type=Path, default=Path.home() / ".pi/agent")
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    source = Path(__file__).resolve().parent
    target = args.repo.resolve() / "context-v2"
    link = args.pi / "extensions/pi-v2-context.ts"
    guard = target / "pi-v2-context.ts"
    if not (args.repo / ".git").exists() or not args.pi.is_dir():
        p.error("Expected source repository and Pi directory")
    files = ("tune.py", "README.md", "test_tune.py", "test_guard.mjs",
             "pi-v2-context.ts", "test_context_command.mjs", "install.py")
    pending = []
    for name in files:
        src, dst = source / name, target / name
        if not src.is_file() or dst.is_symlink():
            p.error(f"Invalid path {name}")
        if dst.exists():
            if not dst.is_file() or src.read_bytes() != dst.read_bytes():
                p.error(f"Existing file differs: {dst}")
        else:
            pending.append((src, dst))
    if link.is_symlink():
        if link.resolve() != guard:
            p.error("Existing extension points elsewhere")
        create = False
    elif link.exists():
        p.error("Existing extension is not a symlink")
    else:
        create = True
    for _, dst in pending:
        print("ADD", dst)
    if create:
        print("LINK", link, "->", guard)
    if not args.apply:
        print("Preview only")
        return
    for src, dst in pending:
        dst.parent.mkdir(parents=True, exist_ok=True)
        with dst.open("xb") as out:
            out.write(src.read_bytes())
    if create:
        link.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(guard, link)
    print("Context command installed; settings unchanged.")


if __name__ == "__main__":
    main()
