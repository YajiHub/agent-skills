// Opt-in Pi runtime guard for cooperative coding task dispatch.
// Does not provide a security sandbox or govern provider-native calls.
import { existsSync, readFileSync } from "node:fs";
import { join, resolve } from "node:path";
import { spawnSync } from "node:child_process";
import { homedir } from "node:os";

type ToolCall = { toolName: string; toolCallId: string; input: Record<string, unknown> };
type Context = { cwd: string };
type Pi = { on: (event: string, handler: (event: ToolCall, ctx: Context) => unknown) => void };

const writers = new Set(["expressive-dev", "test-engineer"]);

export default function(pi: Pi) {
  pi.on("tool_call", (event, ctx) => {
    if (event.toolName !== "Agent" && event.toolName !== "subagent") return;
    const marker = join(ctx.cwd, ".pi-project", "guard.json");
    if (!existsSync(marker)) return;
    let config: { enabled?: boolean; db?: string };
    try {
      config = JSON.parse(readFileSync(marker, "utf8"));
    } catch {
      return { block: true, reason: "Invalid Pi v2 guard configuration; inspect guard.json." };
    }
    if (!config || typeof config !== "object" || Array.isArray(config) ||
        (config.enabled !== undefined && typeof config.enabled !== "boolean") ||
        (config.db !== undefined && (typeof config.db !== "string" || !config.db.trim()))) {
      return { block: true, reason: "Invalid Pi v2 guard configuration; inspect guard.json." };
    }
    if (config.enabled !== true) return;
    const input = event.input;
    const agent = typeof input.subagent_type === "string" ? input.subagent_type :
                  typeof input.agent === "string" ? input.agent : "";
    if (!writers.has(agent)) return;
    const prompt = typeof input.prompt === "string" ? input.prompt :
                   typeof input.task === "string" ? input.task : "";
    const headers = Array.from(prompt.matchAll(/^Task-ID:([^\r\n]*)/gm));
    const task = headers.length === 1 ? headers[0][1].trim() : "";
    if (!/^[A-Za-z0-9_-]+$/.test(task))
      return { block: true, reason: "Reserve a task first; include one Task-ID: ID line in the writer brief." };
    const db = config.db === undefined
      ? join(ctx.cwd, ".pi-project", "tasks.sqlite")
      : resolve(ctx.cwd, config.db);
    const result = spawnSync("python3", [
      join(homedir(), "agent-skills", "runtime-v2", "dispatch_gate.py"),
      "--db", db, "--task", task, "--agent", agent, "--invocation", event.toolCallId,
    ], { encoding: "utf8", timeout: 12000 });
    if (result.status !== 0)
      return { block: true, reason: "Pi v2 task claim refused: " + (result.stderr || "inspect registry").slice(0, 500) };
  });
}
