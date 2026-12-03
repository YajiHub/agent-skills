"""Write a provider-neutral handoff from explicit project metadata."""
import argparse
import json
import os
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path


def make_checkpoint(project, provider, model, plan, next_action, running, blockers):
    result = subprocess.run(["git", "-C", str(project), "rev-parse", "HEAD"],
                            capture_output=True, text=True, check=True)
    return {
        "schema": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "revision": result.stdout.strip(),
        "provider": provider,
        "model": model,
        "active_plan": plan,
        "task_registry": ".pi-project/tasks.sqlite",
        "running_task_ids": running,
        "blockers": blockers,
        "next_action": next_action,
    }


def save_checkpoint(directory, data):
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / "handoff.json"
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=directory,
                                     delete=False) as temp:
        json.dump(data, temp, indent=2)
        temp.write("\n")
        name = temp.name
    os.replace(name, target)
    return target


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project", type=Path, default=Path.cwd())
    parser.add_argument("--provider", required=True)
    parser.add_argument("--model", required=True)
    parser.add_argument("--plan", required=True, help="Canonical plan path, not a transcript")
    parser.add_argument("--next", required=True)
    parser.add_argument("--running", action="append", default=[])
    parser.add_argument("--blocker", action="append", default=[])
    args = parser.parse_args()
    root = args.project.resolve()
    data = make_checkpoint(root, args.provider, args.model, args.plan, args.next,
                           args.running, args.blocker)
    print(save_checkpoint(root / ".pi-project", data))


if __name__ == "__main__":
    main()
