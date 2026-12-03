// Read-only diagnostics of Pi's configured and active dispatch tools.
const names = ["Agent", "subagent", "get_subagent_result", "SubagentWorkflow",
               "steer_subagent", "TaskCreate", "TaskExecute"];

export function inspect(pi) {
  const active = new Set(pi.getActiveTools());
  const registered = new Map(pi.getAllTools().map(t => [t.name, t]));
  return names.map(name => {
    const tool = registered.get(name);
    return `${name}: ${active.has(name) ? "active" : tool ? "registered, inactive" : "not registered"}${tool?.exposure ? " (" + tool.exposure + ")" : ""}`;
  });
}

export default function(pi) {
  pi.registerCommand("pi-v2-route", {
    description: "Inspect Pi dispatch tool availability without changing it",
    async handler(args, ctx) {
      if (args.trim() === "clear") {
        ctx.ui.setWidget?.("pi-v2-route", undefined);
        return;
      }
      const model = ctx.model ? `${ctx.model.provider}/${ctx.model.id}` : "unknown model";
      const lines = [model, ...inspect(pi)];
      ctx.ui.setWidget?.("pi-v2-route", lines);
      ctx.ui.notify(lines.join("\n"), "info");
    },
  });
}
