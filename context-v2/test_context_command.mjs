import assert from "node:assert/strict";
import test from "node:test";
import install, { formatModel } from "./pi-v2-context.ts";

test("exact window retained, model scoped", async () => {
  assert.match(formatModel({provider:"opencode-go",id:"gpt-6-luna",contextWindow:1048576}), /=1048576/);
  let definition, output;
  const widgets = [];
  install({registerCommand(name, value) {
    assert.equal(name,"pi-v2-context");
    definition=value;
  }});
  const context = {
    model:{provider:"opencode-go",id:"gpt-6-luna",contextWindow:1048576},
    modelRegistry:{getAvailable:()=>[
      {provider:"opencode-go",id:"deepseek-v4.1-flash",contextWindow:1000000},
      {provider:"cline",id:"gpt-6-luna",contextWindow:1000000},
    ]},
    ui:{notify:text=>{output=text;},setWidget:(id, lines)=>widgets.push([id, lines])},
  };
  await definition.handler("", context);
  assert.match(output,/deepseek-v4.1-flash=1000000/);
  assert.doesNotMatch(output,/cline/);
  assert.deepEqual(widgets, []);
  await definition.handler("pin", context);
  assert.equal(widgets[0][0], "pi-v2-context");
  assert.match(widgets[0][1].join("\n"), /deepseek-v4.1-flash=1000000/);
  await definition.handler("clear", context);
  assert.deepEqual(widgets[1], ["pi-v2-context", undefined]);
});
