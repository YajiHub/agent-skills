# WezTerm layout: Pi workbench

The Pi screenshot shows a large Thinking band plus Tool Usage and Files/Last
Edit panes. The first two consume much of the vertical space. Keep the main
conversation/editor largest, hide inactive panels, retain changed files and
one compact status panel. Do not patch the installed split-view package or
replace the existing WezTerm configuration blindly.

## Task dashboard

Open a separate shell pane in the same trusted project directory and run:

```sh
python3 ~/.pi/agent/workflows/runtime/dashboard.py --watch 3
```

The dashboard only reads the registry. It shows reserved vs dispatched tasks,
owners, models and completed/blocked states. Stop with Ctrl+C.

Use a WezTerm WSL domain matching the actual installed Ubuntu distribution.
If a split opens a Windows shell, check the active domain/default domain
before changing anything. Keep existing custom keybindings and input fixes.

## Live layout verification

Check narrow and wide terminal sizes, maximize/minimize, split resize, reload,
and return from external editor. Ensure the prompt remains visible, keyboard
input still works, and status text does not overlap. Capture a screenshot as
evidence. No visual acceptance claim without actually rendering the terminal.

Official references:
- https://wezterm.org/config/lua/config/default_domain.html
- https://wezterm.org/config/lua/keyassignment/SplitPane.html
- https://wezterm.org/config/lua/window-events/update-status.html
