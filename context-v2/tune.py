"""Preview model-specific Pi compaction thresholds from verified model windows."""
import argparse
import json
import os
import tempfile
from pathlib import Path


def proposal(window, cap, reserve=16384, recent=12000):
    if type(window) is not int or type(cap) is not int or window < 32000 or cap < 16000:
        raise ValueError("Use a verified context window >=32K and cap >=16K")
    threshold = min(cap, window - reserve)
    if threshold < recent + 4096:
        raise ValueError("Cap too small for retained context and summary")
    return {"reserveTokens": window - threshold, "keepRecentTokens": recent}, threshold


def parse_model(value):
    name, sep, width = value.rpartition("=")
    if not sep or "/" not in name or not width.isdigit():
        raise argparse.ArgumentTypeError("Expected provider/model-id=exact-window")
    return name, int(width)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--settings", type=Path, default=Path.home() / ".pi/agent/settings.json")
    p.add_argument("--model", type=parse_model, action="append", required=True)
    p.add_argument("--cap", type=int, default=400000)
    p.add_argument("--apply", action="store_true")
    args = p.parse_args()
    if not args.settings.is_file() or args.settings.is_symlink():
        p.error("Expected the existing Pi settings file")
    data = json.loads(args.settings.read_text(encoding="utf-8"))
    compaction = data.setdefault("compaction", {})
    overrides = compaction.setdefault("modelOverrides", {})
    if not isinstance(overrides, dict):
        p.error("Invalid compaction.modelOverrides")
    for model, window in args.model:
        new, threshold = proposal(window, args.cap)
        if model in overrides and overrides[model] != new:
            p.error(f"Existing override differs for {model}; review it manually")
        overrides[model] = new
        print(f"{model}: verified window {window:,}; compact above {threshold:,}")
    if not args.apply:
        print("Preview only. Confirm installed Pi supports modelOverrides before applying.")
        return
    backup = args.settings.with_name(args.settings.name + ".before-context-v2")
    if not backup.exists():
        with backup.open("xb") as f:
            f.write(args.settings.read_bytes())
    with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8",
                                     dir=args.settings.parent, delete=False) as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(f.name, args.settings)
    print("Model context thresholds updated; existing preferences preserved.")


if __name__ == "__main__":
    main()
