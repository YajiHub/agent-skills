"""Copy phase-2 helpers and add the dormant guard without replacing files."""
import argparse
import os
from pathlib import Path


FILES = ("audit.py", "checkpoint.py", "configure.py", "dispatch_gate.py",
         "pi-v2-guard.ts", "README.md", "test_runtime.py", "test_configure.py",
         "test_dispatch_gate.py", "install.py")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.home() / "agent-skills")
    parser.add_argument("--pi", type=Path, default=Path.home() / ".pi/agent")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    target = args.repo.resolve() / "runtime-v2"
    link = args.pi / "extensions/pi-v2-guard.ts"
    guard = target / "pi-v2-guard.ts"
    if not (args.repo / ".git").exists() or not args.pi.is_dir():
        parser.error("Expected existing Pi and agent-skills directories")
    updates = []
    for name in FILES:
        src, dst = source / name, target / name
        if not src.is_file() or dst.is_symlink():
            parser.error(f"Invalid source or destination: {name}")
        if dst.exists():
            if not dst.is_file() or src.read_bytes() != dst.read_bytes():
                parser.error(f"Existing file differs: {dst}")
        else:
            updates.append((src, dst))
    if link.is_symlink():
        if link.resolve() != guard.resolve():
            parser.error(f"Different existing link: {link}")
        create_link = False
    elif link.exists():
        parser.error(f"Existing extension: {link}")
    else:
        create_link = True
    for _, dst in updates:
        print(f"ADD {dst}")
    if create_link:
        print(f"LINK {link} -> {guard} (dormant until opt-in)")
    if not args.apply:
        print("Preview only.")
        return
    for src, dst in updates:
        dst.parent.mkdir(parents=True, exist_ok=True)
        with dst.open("xb") as handle:
            handle.write(src.read_bytes())
    if create_link:
        link.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(guard, link)
    print("Phase 2 helpers installed; guard remains dormant unless project opts in.")


if __name__ == "__main__":
    main()
