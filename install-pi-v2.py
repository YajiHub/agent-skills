"""Preview or link Pi v2 from a Linux checkout, or import it from staging.

Default is a read-only preview. Refuse conflicts before writing any file.
"""
import argparse
import os
import subprocess
import tempfile
from pathlib import Path

WORKFLOW_SKILLS = (
    "planning/grill-me", "planning/system-archaeologist", "planning/wayfinder",
    "delivery/execute-phase", "delivery/orchestrate", "delivery/wrap-up",
    "learning/codebase-xray", "learning/pair-navigator", "learning/rubber-duck-grill",
    "quality/qa-workflow", "quality/secure-development",
    "design/agent-browser", "design/design-review", "design/impeccable", "design/portfolio-card",
    "communication/caveman",
)
SUPERPOWER_SKILLS = (
    "systematic-debugging", "test-driven-development",
    "verification-before-completion", "requesting-code-review",
)
AGENTS = ("Explore", "expressive-dev", "hygiene-reviewer", "qa-tester",
          "architect", "product-analyst", "ux-designer", "data-viz-designer",
          "test-engineer", "release-verifier", "security-reviewer", "debugger",
          "integration-reviewer", "accessibility-reviewer")
FILES = ("docs/PLAYBOOK.md", "docs/PI-V2-QUICKSTART.md", "skills/delivery/execute-phase/SKILL.md",
         "skills/planning/wayfinder/SKILL.md", "skills/delivery/wrap-up/SKILL.md", "templates/QA-PROFILE.md",
         "skills/delivery/orchestrate/SKILL.md", "skills/delivery/orchestrate/references/contract.md",
         "skills/delivery/orchestrate/scripts/task_registry.py",
         "skills/delivery/orchestrate/scripts/test_task_registry.py", "skills/quality/qa-workflow/SKILL.md",
         "skills/design/design-review/SKILL.md", "skills/quality/secure-development/SKILL.md",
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
        for component in ("quality-v2",)
        for path in (source / component).iterdir()
        if path.is_file() and path.suffix in COMPONENT_SUFFIXES
    )
    for rel in dict.fromkeys((*FILES, *component_files)):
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
    skill_paths = {Path(rel).name: repo / "skills" / rel for rel in WORKFLOW_SKILLS}
    skill_paths.update({name: repo / "vendor/superpowers" / name for name in SUPERPOWER_SKILLS})
    targets += [(pi / "skills" / name, target) for name, target in skill_paths.items()]
    pending_files = {dst for _, dst in copies}
    for link, target in targets:
        required_file = target / "SKILL.md" if link.parent.name == "skills" else target
        if required_file not in pending_files and not required_file.is_file():
            errors.append(f"Missing link target: {required_file}")
        if link.is_symlink():
            if link.resolve() != target.resolve():
                if link.parent == pi / "skills":
                    legacy_root = repo / "superpower" if link.name in SUPERPOWER_SKILLS else repo
                    if link.resolve() == legacy_root / link.name:
                        links.append((link, target))
                        continue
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
        if link.is_symlink():
            with tempfile.TemporaryDirectory(dir=link.parent) as temp:
                replacement = Path(temp) / link.name
                replacement.symlink_to(target, target_is_directory=True)
                os.replace(replacement, link)
        else:
            os.symlink(target, link, target_is_directory=target.is_dir())
    print("Installed source files and updated Pi links.")


if __name__ == "__main__":
    main()
