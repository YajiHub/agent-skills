"""Apply or roll back the Graphite WezTerm and Pi workspace configuration."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import tempfile


SOURCE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("workspace_ui_patches", SOURCE / "apply-ui-patches.py")
patches = importlib.util.module_from_spec(spec)
spec.loader.exec_module(patches)


def json_bytes(data):
    return (json.dumps(data, indent=2) + "\n").encode()


def migrate(profile, wezterm, lens_file, refinement_only=False):
    theme = profile / "themes/graphite-workspace.json"
    footer_file = profile / "observability/settings.json"
    footer = json.loads(footer_file.read_text())
    footer["segments"].update(modelThink=True, provider=True, git=True, contextUsage=True,
                              contextProgress=False, contextPercentage=True, contextNumbers=True,
                              tokens=True, runtime=False, pwd=False, cost=False, cache=False,
                              usageBars=True, tps=False)
    subagent_file = profile / "subagents.json"
    subagents = json.loads(subagent_file.read_text())
    # The workspace owns the summary. /agents still opens Subagents' manager.
    subagents["widgetMode"] = "off"
    subagents["fleetView"] = False
    lens = json.loads(lens_file.read_text()) if lens_file.exists() else {}
    lens.setdefault("widget", {})["visible"] = False
    lens.setdefault("ui", {})["issuesStatus"] = True
    presentation = {
        wezterm: (SOURCE / "wezterm.lua").read_bytes(),
        theme: (SOURCE / "graphite-workspace.json").read_bytes(),
        footer_file: json_bytes(footer),
        subagent_file: json_bytes(subagents),
        lens_file: json_bytes(lens),
    }
    if refinement_only:
        return presentation
    settings_file = profile / "settings.json"
    settings = json.loads(settings_file.read_text())
    settings.update(theme="graphite-workspace", quietStartup="header")
    ui_file = profile / "ui-panels.json"
    ui = json.loads(ui_file.read_text())
    ui.update(split=True, thinking=True, tools=True, files=True, diff=True, thinkingScope="turn",
              bandHeight=8, toolsWidthPct=40, toolMode="compact", trimResponse=False)
    blackhole_file = profile / "pi-blackhole/pi-blackhole-config.json"
    blackhole = json.loads(blackhole_file.read_text())
    blackhole["statusBar"] = False
    wrapper = profile / "patches/pi-wrapper.sh"
    code = wrapper.read_text()
    point = 'exec "$real_pi" "$@"'
    line = '  python3 "$HOME/agent-skills/workspace-ui-v2/apply-ui-patches.py"\n'
    if line not in code:
        if code.count(point) != 1:
            raise ValueError("Pi wrapper did not match the existing startup entry point")
        code = code.replace(point, 'if [ -f "$HOME/agent-skills/workspace-ui-v2/apply-ui-patches.py" ]; then\n' + line + 'fi\n' + point)
    return {
        **presentation,
        settings_file: json_bytes(settings),
        ui_file: json_bytes(ui),
        blackhole_file: json_bytes(blackhole),
        wrapper: code.encode(),
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--pi", type=Path, default=Path.home() / ".pi/agent")
    cli.add_argument("--wezterm", type=Path, default=Path("/mnt/c/Users/LEGION2/.wezterm.lua"))
    cli.add_argument("--lens-config", type=Path, default=Path.home() / ".pi-lens/config.json")
    scope = cli.add_mutually_exclusive_group()
    scope.add_argument("--patches-only", action="store_true", help="Upgrade extension patches without rewriting UI preferences")
    scope.add_argument("--refinement-only", action="store_true", help="Apply the footer, Lens, agent display, theme and tab refinements")
    operation = cli.add_mutually_exclusive_group()
    operation.add_argument("--apply", action="store_true")
    operation.add_argument("--rollback", type=Path)
    args = cli.parse_args()
    if args.rollback:
        records = json.loads((args.rollback / "restore.json").read_text())
        for item in records:
            target = Path(item["target"])
            if item["backup"]:
                shutil.copy2(args.rollback / item["backup"], target)
            elif target.is_file() and (target.name == "graphite-workspace.json" or target == args.lens_config.resolve()):
                target.unlink()
            print("Restored", target)
        return

    profile = args.pi.resolve()
    patch_targets = [target for spec in patches.PATCHES
                     if (target := patches.apply_patch(profile, spec, check=True))]
    planned = {} if args.patches_only else migrate(
        profile, args.wezterm.resolve(strict=True), args.lens_config.resolve(), args.refinement_only
    )
    planned = {path: data for path, data in planned.items() if not path.exists() or path.read_bytes() != data}
    for path in planned:
        print("Update", path)
    for target in patch_targets:
        print("Patch", target)
    if not args.apply or not (planned or patch_targets):
        return

    backup = Path(tempfile.mkdtemp(prefix="workspace-ui-v2-", dir=profile / "tmp"))
    records = []
    for path in [*planned, *patch_targets]:
        name = f"{len(records):02d}-{path.name}" if path.exists() else None
        if name:
            shutil.copy2(path, backup / name)
        records.append({"target": str(path), "backup": name})
    (backup / "restore.json").write_bytes(json_bytes(records))
    print("Rollback backup:", backup, flush=True)
    for spec in patches.PATCHES:
        patches.apply_patch(profile, spec)
    for path, data in planned.items():
        path.write_bytes(data)


if __name__ == "__main__":
    main()
