import assert from "node:assert/strict";
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import test from "node:test";
import install from "../runtime-v2/pi-v2-guard.ts";

test("guard is dormant and validates only opted-in writer calls", () => {
  const cwd = mkdtempSync(join(tmpdir(), "pi-v2-guard-"));
  try {
    let handler;
    install({ on(event, callback) {
      assert.equal(event, "tool_call");
      handler = callback;
    }});
    const event = {toolName: "Agent", toolCallId: "call-1",
      input: {subagent_type: "expressive-dev", prompt: "No reservation"}};
    assert.equal(handler(event, {cwd}), undefined);
    mkdirSync(join(cwd, ".pi-project"));
    const marker = join(cwd, ".pi-project", "guard.json");
    for (const invalid of ["null", "[]", '{"enabled":"true"}', '{"enabled":true,"db":12}']) {
      writeFileSync(marker, invalid);
      assert.match(handler(event, {cwd}).reason, /Invalid Pi v2 guard configuration/);
    }
    writeFileSync(marker, '{"enabled":true}');
    assert.equal(handler(event, {cwd}).block, true);
    for (const prompt of ["Task-ID:\nA", "Task-ID: A\nTask-ID: B", "Task-ID: A\nTask-ID:"]) {
      assert.match(handler({...event, input: {...event.input, prompt}}, {cwd}).reason, /one Task-ID/);
    }
    assert.equal(handler({...event, input: {subagent_type: "Explore"}}, {cwd}), undefined);
    assert.equal(handler({...event, toolName: "read"}, {cwd}), undefined);
  } finally {
    rmSync(cwd, {recursive:true, force:true});
  }
});
