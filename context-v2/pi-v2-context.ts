// Read only model metadata exposed by the running Pi instance.
import { writeFileSync } from "node:fs";
import { join } from "node:path";
import { homedir } from "node:os";
type Model = { provider: string; id: string; contextWindow: number; maxTokens?: number };
type Context = {
  model?: Model;
  modelRegistry?: { getAvailable?: () => Model[]; getAll?: () => Model[] };
  ui: { notify: (text: string, severity: "info" | "warning") => void;
    setWidget?: (id: string, lines?: string[]) => void };
};
type Pi = { registerCommand: (name: string, definition: {
  description: string; handler: (args: string, ctx: Context) => Promise<void>;
}) => void };
const preferred = new Set(["gpt-6-luna", "deepseek-v4.1-flash", "glm-5.3-flash"]);

export function formatModel(model: Model): string {
  const threshold = Math.min(400000, model.contextWindow - 16384);
  return `${model.provider}/${model.id}=${model.contextWindow} | max output ${model.maxTokens ?? "unknown"} | suggested compact ${threshold}`;
}

export default function(pi: Pi) {
  pi.registerCommand("pi-v2-context", {
    description: "Show exact model context limits, or use pin/clear for the widget",
    async handler(args, ctx) {
      const action = args.trim();
      if (action === "clear") {
        ctx.ui.setWidget?.("pi-v2-context", undefined);
        return;
      }
      const found = new Map<string, Model>();
      if (ctx.model) found.set(`${ctx.model.provider}/${ctx.model.id}`, ctx.model);
      try {
        const registry = ctx.modelRegistry;
        const models = registry?.getAvailable?.() ?? registry?.getAll?.() ?? [];
        for (const model of models) {
          if (model.provider === "opencode-go" && preferred.has(model.id))
            found.set(`${model.provider}/${model.id}`, model);
        }
      } catch {
        // Active model remains usable even if registry introspection differs.
      }
      const models = [...found.values()].filter(m => Number.isSafeInteger(m.contextWindow) && m.contextWindow > 16384);
      const lines = models.map(formatModel);
      const output = lines.length ? lines : ["No active model metadata available"];
      if (action === "save") {
        const path = join(homedir(), "pi-v2-model-context.json");
        try {
          writeFileSync(path, JSON.stringify(models.map(m => ({
            provider: m.provider, id: m.id, contextWindow: m.contextWindow,
            maxTokens: m.maxTokens,
          })), null, 2) + "\n", { flag: "wx", mode: 0o600 });
          output.push("Saved: " + path);
        } catch {
          output.push("Could not create new output file (it may already exist): " + path);
        }
      }
      if (action === "pin") ctx.ui.setWidget?.("pi-v2-context", ["Pi v2 context", ...output]);
      ctx.ui.notify(output.join("\n"), lines.length ? "info" : "warning");
    },
  });
}
