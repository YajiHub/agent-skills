"""Emit only allowlisted Pi runtime metadata; never read auth or session logs."""
import argparse
import json
import shutil
import subprocess
from pathlib import Path


PACKAGE_NAMES = (
    "@tintinweb/pi-subagents", "@tintinweb/pi-tasks",
    "@estebanforge/pi-antigravity-bridge", "pi-claude-bridge",
    "pi-claude-code-provider", "pi-split-view", "pi-blackhole",
    "pi-lens", "@dietrichgebert/ponytail",
)


def read_json(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def safe_value(value):
    if isinstance(value, bool) or type(value) is int:
        return value
    return None


def inspect_runtime(root):
    settings = read_json(root / "settings.json")
    compaction = settings.get("compaction")
    compaction = compaction if isinstance(compaction, dict) else {}
    subagents = read_json(root / "subagents.json")
    report = {
        "pi_available": bool(shutil.which("pi")),
        "wezterm_available": bool(shutil.which("wezterm")),
        "packages": {},
        "agent_files": {},
        "skills": {},
        "extension_names": [],
        "compaction": {k: safe_value(compaction.get(k)) for k in
                       ("enabled", "reserveTokens", "keepRecentTokens")},
        "model_override_count": len(compaction["modelOverrides"])
        if isinstance(compaction.get("modelOverrides"), dict) else 0,
        "subagents_config_present": (root / "subagents.json").is_file(),
        "subagent_settings": {k: safe_value(subagents.get(k)) for k in
                              ("maxSubagentDepth", "worktreeIsolation", "reportUsage",
                               "showCost", "rememberAgents", "outputTranscript")},
    }
    for name in PACKAGE_NAMES:
        package = root / "npm/node_modules" / name / "package.json"
        manifest = read_json(package)
        version = manifest.get("version")
        report["packages"][name] = version if isinstance(version, str) else None
    package_root = root / "npm/node_modules/@tintinweb/pi-subagents"
    keys = ("maxSubagentDepth", "worktreeIsolation", "reportUsage", "showCost",
            "rememberAgents", "subagent_type", "max_turns", "inherit_context",
            "tool_call", "SubagentWorkflow")
    docs = []
    for path in (package_root / "README.md", package_root / "docs/rpc.md",
                 package_root / "docs/workflows.md"):
        try:
            docs.append(path.read_text(encoding="utf-8", errors="replace"))
        except OSError:
            pass
    report["installed_subagents_documentation"] = {
        "files_seen": len(docs),
        "mentions": {key: any(key in doc for doc in docs) for key in keys},
    }
    for path in sorted((root / "agents").glob("*.md")):
        report["agent_files"][path.name] = {"symlink": path.is_symlink(),
                                             "resolves": path.is_file()}
    for path in sorted((root / "skills").glob("*")):
        report["skills"][path.name] = {"symlink": path.is_symlink(),
                                      "resolves": (path / "SKILL.md").is_file()}
    report["extension_names"] = sorted(p.name for p in (root / "extensions").glob("*"))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent-dir", type=Path, default=Path.home() / ".pi/agent")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = inspect_runtime(args.agent_dir)
    if report["pi_available"]:
        try:
            result = subprocess.run(["pi", "--version"], capture_output=True, text=True,
                                    timeout=10, check=False)
            report["pi_version"] = result.stdout.strip() if result.returncode == 0 else None
        except (OSError, subprocess.TimeoutExpired):
            report["pi_version"] = None
    text = json.dumps(report, indent=2) + "\n"
    if args.output:
        args.output.write_text(text, encoding="utf-8")
    else:
        print(text, end="")


if __name__ == "__main__":
    main()
