import assert from "node:assert/strict";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { snapshot } from "../skills/programmatic-tool-composition/scripts/resident.mjs";

const root = process.argv[2];
const file = join(root, "events.jsonl");
writeFileSync(file, '{"id":"a","status":"failed"}\r\n\n{"id":"b","status":"ok"}\n', {flag:"wx"});
const run = snapshot(file);
assert.equal(run.query(rows => rows.length), 2);
assert.equal(run.query(rows => rows.find(x => x.status === "failed").id), "a");
assert.throws(() => run.query(rows => { rows[0].id = "fake"; }), TypeError);
assert.throws(() => snapshot(file, {expected:"wrong"}), /digest/);
assert.throws(() => snapshot(file, {maxBytes:2}), /streaming/);
const digest = run.verify();
const second = snapshot(file, {expected:digest});
second.close();
assert.throws(() => second.query(rows => rows.length), /Closed/);
writeFileSync(file, '{"id":"new"}\n');
assert.throws(() => run.query(rows => rows.length), /changed/);
assert.throws(() => run.verify(), /changed/);
assert.throws(() => snapshot(file, {expected:digest}), /digest/);
run.close();
const json = join(root, "events.json");
writeFileSync(json, '[{"id":"a"}]', {flag:"wx"});
const one = snapshot(json);
assert.equal(one.query(rows => rows[0].id), "a");
one.close();
writeFileSync(json, "broken");
assert.throws(() => snapshot(json), SyntaxError);

// Exercise the actual fenced example, with deterministic local read methods.
const source = readFileSync(new URL("../skills/programmatic-tool-composition/SKILL.md", import.meta.url), "utf8");
const code = source.split("```javascript\n")[1].split("```")[0];
const AsyncFunction = Object.getPrototypeOf(async function(){}).constructor;
const compose = new AsyncFunction("boundedInputs","maxItems","concurrency","tools","normalize","validateAndReduce","text",code);
let active = 0, peak = 0, result;
const tools = {async some_read_tool({id}) {
  active++;
  peak=Math.max(peak, active);
  await Promise.resolve();
  active--;
  if (id==="reject") throw Error("private failure");
  return {isError:id==="error", value:id};
}};
async function attempt(ids, limit) {
  await compose(ids, limit, 2, tools, r=>r.value, xs=>xs, s=>{result=JSON.parse(s);});
  return result;
}
assert.deepEqual(await attempt(["ok","reject","error","omitted"],3),
  {result:["ok"],failures:[1,2],omitted:1,complete:false});
assert.equal(peak,2);
assert.equal((await attempt(["ok","omitted"],1)).complete,false);
assert.equal((await attempt(["ok"],1)).complete,true);
assert.equal((await attempt(["error"],1)).result,null);
