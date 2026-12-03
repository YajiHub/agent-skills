"""Install phase-3 files and agent links without replacing changed files."""
import argparse
import os
from pathlib import Path


AGENTS = ("debugger", "integration-reviewer", "accessibility-reviewer")
FILES = ("quality-v2/qa-matrix.json", "quality-v2/quality_gate.py",
         "quality-v2/test_quality_gate.py", "quality-v2/DESIGN-BRIEF.md",
         "quality-v2/README.md", "quality-v2/install.py",
         "runtime-v2/dashboard.py", "quality-v2/test_dashboard.py",
         "quality-v2/WEZTERM.md") + tuple(f"agents/{a}.md" for a in AGENTS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.home() / "agent-skills")
    parser.add_argument("--pi", type=Path, default=Path.home() / ".pi/agent")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).resolve().parents[1]
    repo = args.repo.resolve()
    if not (repo / ".git").exists() or not args.pi.is_dir():
        parser.error("Expected an existing source repository and Pi directory")
    files, links = [], []
    for rel in FILES:
        src, dst = source / rel, repo / rel
        if not src.is_file() or dst.is_symlink():
            parser.error(f"Invalid source or destination: {rel}")
        if dst.exists():
            if not dst.is_file() or dst.read_bytes() != src.read_bytes():
                parser.error(f"Conflicting existing file: {dst}")
        else:
            files.append((src, dst))
    for name in AGENTS:
        link, target = args.pi / "agents" / f"{name}.md", repo / "agents" / f"{name}.md"
        if link.is_symlink():
            if link.resolve() != target:
                parser.error(f"Conflicting symlink: {link}")
        elif link.exists():
            parser.error(f"Existing non-symlink: {link}")
        else:
            links.append((link, target))
    for _, dst in files:
        print("ADD", dst)
    for link, target in links:
        print("LINK", link, "->", target)
    if not args.apply:
        print("Preview only.")
        return
    for src, dst in files:
        dst.parent.mkdir(parents=True, exist_ok=True)
        with dst.open("xb") as output:
            output.write(src.read_bytes())
    for link, target in links:
        link.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(target, link)
    print("Quality v2 installed without replacing existing files.")


if __name__ == "__main__":
    main()
