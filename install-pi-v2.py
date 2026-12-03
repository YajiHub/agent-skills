"""Preview or link Pi v2 from a Linux checkout, or import it from staging.

Default is a read-only preview. Refuse conflicts before writing any file.
"""
import argparse
import os
import subprocess
from pathlib import Path

WORKFLOW_SKILLS = (
    "wayfinder", "execute-phase", "wrap-up", "system-archaeologist", "codebase-xray",
    "pair-navigator", "rubber-duck-grill", "grill-me", "impeccable", "agent-browser",
    "caveman", "orchestrate", "qa-workflow", "design-review", "secure-development",
)
SUPERPOWER_SKILLS = (
    "systematic-debugging", "test-driven-development",
    "verification-before-completion", "requesting-code-review",
)
AGENTS = ("Explore", "expressive-dev", "hygiene-reviewer", "qa-tester",
          "architect", "product-analyst", "ux-designer", "data-viz-designer",
          "test-engineer", "release-verifier", "security-reviewer", "debugger",
          "integration-reviewer", "accessibility-reviewer")
EXTENSIONS = ("runtime-v2/pi-v2-guard.ts", "runtime-v2/pi-v2-route.ts",
              "context-v2/pi-v2-context.ts")
FILES = ("PLAYBOOK.md", "PI-V2-QUICKSTART.md", "execute-phase/SKILL.md", "wayfinder/SKILL.md",
         "wrap-up/SKILL.md", "templates/QA-PROFILE.md",
         "orchestrate/SKILL.md", "orchestrate/references/contract.md",
         "orchestrate/scripts/task_registry.py", "orchestrate/scripts/test_task_registry.py",
         "qa-workflow/SKILL.md", "design-review/SKILL.md", "secure-development/SKILL.md",
         "install-pi-v2.py", "test_install_pi_v2.py") + tuple(f"agents/{name}.md" for name in AGENTS)
# Copy maintained source and tests, and leave local backups and caches behind.
COMPONENT_SUFFIXES = {".py", ".ts", ".mjs", ".md", ".json"}


def canonical(data):
    return data.replace(b"\r\n", b"\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path.home() / "agent-skills")
    parser.add_argument("--pi", type=Path, default=Path.home() / ".pi/agent")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    source = Path(__file__).resolve().parent
    repo, pi = args.repo.resolve(), args.pi.resolve()
    if not (repo / ".git").exists() or not pi.is_dir():
        parser.error("Expected an existing Linux source Git checkout and Pi agent directory")
    copies, links, errors = [], [], []
    component_files = sorted(
        path.relative_to(source).as_posix()
        for component in ("context-v2", "quality-v2", "runtime-v2")
        for path in (source / component).iterdir()
        if path.is_file() and path.suffix in COMPONENT_SUFFIXES
    )
    for rel in dict.fromkeys((*FILES, *EXTENSIONS, *component_files)):
        src, dst = source / rel, repo / rel
        if not src.is_file():
            errors.append(f"Missing staged file: {rel}")
            continue
        if dst.is_symlink():
            errors.append(f"Destination is a symlink: {rel}")
            continue
        if dst.exists():
            if not dst.is_file():
                errors.append(f"Destination is not a file: {rel}")
                continue
            if canonical(dst.read_bytes()) == canonical(src.read_bytes()):
                continue
            baseline = subprocess.run(["git", "-C", str(source), "show", f"HEAD:{rel}"],
                                      capture_output=True)
            if baseline.returncode or canonical(dst.read_bytes()) != canonical(baseline.stdout):
                errors.append(f"Local changes or different revision: {rel}")
                continue
        copies.append((src, dst))
    targets = [(pi / "agents" / f"{name}.md", repo / "agents" / f"{name}.md") for name in AGENTS]
    targets += [(pi / "skills" / name, repo / name) for name in WORKFLOW_SKILLS]
    targets += [(pi / "skills" / name, repo / "superpower" / name) for name in SUPERPOWER_SKILLS]
    targets += [(pi / "extensions" / Path(rel).name, repo / rel) for rel in EXTENSIONS]
    pending_files = {dst for _, dst in copies}
    for link, target in targets:
        required_file = target / "SKILL.md" if link.parent.name == "skills" else target
        if required_file not in pending_files and not required_file.is_file():
            errors.append(f"Missing link target: {required_file}")
        if link.is_symlink():
            if link.resolve() != target.resolve():
                errors.append(f"Different existing symlink: {link}")
        elif link.exists():
            errors.append(f"Existing non-symlink: {link}")
        else:
            links.append((link, target))
    if errors:
        parser.error("\n".join(errors))
    if not copies and not links:
        print("Pi v2 source and links are already in place.")
    for _, dst in copies:
        print(f"UPDATE {dst}")
    for link, target in links:
        print(f"LINK {link} -> {target}")
    if not args.apply:
        print("Preview only. Re-run with --apply after reviewing.")
        return
    for src, dst in copies:
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(canonical(src.read_bytes()))
    for link, target in links:
        link.parent.mkdir(parents=True, exist_ok=True)
        os.symlink(target, link, target_is_directory=target.is_dir())
    print("Installed source files and missing symlinks; no existing links replaced.")


if __name__ == "__main__":
    main()
