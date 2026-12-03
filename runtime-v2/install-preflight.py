"""Install the cooperative writer admission check; refuse local conflicts."""
import argparse
from pathlib import Path


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, default=Path.home() / "agent-skills")
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    source = Path(__file__).resolve().parents[1]
    updates = []
    for name in ("expressive-dev", "test-engineer"):
        rel = f"agents/{name}.md"
        target = args.repo / rel
        if not target.is_file() or target.is_symlink():
            p.error("Missing installed agent: " + rel)
        new = (source / rel).read_text(encoding="utf-8")
        current = target.read_text(encoding="utf-8")
        if current == new:
            continue
        start = new.index("In projects with an explicitly enabled")
        stop = new.index("\n", new.index("retry an admitted task.", start))
        before = new[:start] + new[stop + 1:]
        if current.rstrip("\n") != before.rstrip("\n"):
            p.error("Agent differs; no changes made: " + rel)
        updates.append((target, new.encode("utf-8"), True))
    for rel in ("runtime-v2/writer_preflight.py", "runtime-v2/test_writer_preflight.py",
                "runtime-v2/PROVIDER-ROUTING.md", "runtime-v2/install-preflight.py"):
        target = args.repo / rel
        content = (source / rel).read_bytes()
        if target.is_symlink() or (target.exists() and target.read_bytes() != content):
            p.error("Existing file differs: " + rel)
        if not target.exists():
            updates.append((target, content, False))
    for target, _, existing in updates:
        print("UPDATE" if existing else "ADD", target)
    if not args.apply:
        print("Preview only")
        return
    for target, content, existing in updates:
        if existing:
            backup = target.with_name(target.name + ".before-preflight")
            with backup.open("xb") as out:
                out.write(target.read_bytes())
        with target.open("wb" if existing else "xb") as out:
            out.write(content)
    print("Writer preflight installed. It does not grant missing dispatch claims.")


if __name__ == "__main__":
    main()
