"""Preview/apply conservative Pi settings without replacing existing preferences."""
import argparse
import json
import os
import tempfile
from pathlib import Path


def proposed(settings, subagents):
    result = dict(settings)
    compaction = dict(result.get("compaction", {}))
    for key, value in {"enabled": True, "reserveTokens": 16384,
                       "keepRecentTokens": 12000}.items():
        compaction.setdefault(key, value)
    result["compaction"] = compaction
    agents = dict(subagents)
    # Only conservative observability and recursion controls; existing values win.
    for key, value in {"maxSubagentDepth": 1, "rememberAgents": True,
                       "worktreeIsolation": True, "reportUsage": True,
                       "showCost": True}.items():
        agents.setdefault(key, value)
    return result, agents


def load(path):
    if not path.exists():
        return {}
    result = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(result, dict):
        raise ValueError("Settings must be a JSON object")
    return result


def atomic_write(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8",
                                     delete=False) as out:
        json.dump(value, out, indent=2)
        out.write("\n")
    os.replace(out.name, path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent-dir", type=Path, default=Path.home() / ".pi/agent")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    settings_path = args.agent_dir / "settings.json"
    agents_path = args.agent_dir / "subagents.json"
    if not settings_path.is_file() or settings_path.is_symlink() or agents_path.is_symlink():
        parser.error("Expected ordinary settings.json and optional subagents.json")
    settings, agents = load(settings_path), load(agents_path)
    new_settings, new_agents = proposed(settings, agents)
    # Show only fields being changed. Never print unrelated settings.
    print(json.dumps({"compaction": {k: new_settings["compaction"][k] for k in
                                    ("enabled", "reserveTokens", "keepRecentTokens")},
                      "subagents": {k: new_agents[k] for k in
                                    ("maxSubagentDepth", "rememberAgents", "worktreeIsolation",
                                     "reportUsage", "showCost")}}, indent=2))
    if not args.apply:
        print("Preview only; no changes written.")
        return
    for path, before, after in ((settings_path, settings, new_settings),
                                (agents_path, agents, new_agents)):
        if before == after:
            continue
        if path.exists():
            backup = path.with_name(path.name + ".pi-v2-backup")
            if not backup.exists():
                with backup.open("xb") as handle:
                    handle.write(path.read_bytes())
        atomic_write(path, after)
    print("Settings updated; existing keys preserved.")


if __name__ == "__main__":
    main()
