"""Verify that the refinement edits presentation settings only."""

import importlib.util
import json
from pathlib import Path
import tempfile


source = Path(__file__).with_name("install.py")
spec = importlib.util.spec_from_file_location("workspace_install", source)
installer = importlib.util.module_from_spec(spec)
spec.loader.exec_module(installer)

with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    profile = root / "pi"
    (profile / "observability").mkdir(parents=True)
    footer = profile / "observability/settings.json"
    footer.write_text('{"segments": {}, "contextZones": {"expert": 61, "warning": 88}}')
    agents = profile / "subagents.json"
    agents.write_text('{"maxSubagentDepth": 2, "showCost": true, "fleetView": true}')
    lens = root / "config.json"
    lens.write_text('{"format": {"enabled": false}, "widget": {"position": "aboveEditor"}}')
    wezterm = root / "wezterm.lua"

    changes = installer.migrate(profile, wezterm, lens, refinement_only=True)
    assert set(changes) == {wezterm, footer, agents, lens, profile / "themes/graphite-workspace.json"}
    assert json.loads(changes[agents]) == {
        "maxSubagentDepth": 2, "showCost": True, "fleetView": False, "widgetMode": "off",
    }
    lens_settings = json.loads(changes[lens])
    assert lens_settings["format"] == {"enabled": False}
    assert lens_settings["widget"] == {"position": "aboveEditor", "visible": False}
    assert lens_settings["ui"]["issuesStatus"] is True
    assert json.loads(changes[footer])["contextZones"] == {"expert": 61, "warning": 88}
    print("PASS presentation-only migration preserves agent and diagnostics behavior")
