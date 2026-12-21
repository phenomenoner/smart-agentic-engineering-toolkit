# Reuse a bounded local snapshot

Use this example when follow-up questions concern the same stable file and the host exposes
a persistent Node REPL with authorized file reads. Run each block in that REPL. A fresh
composition isolate cannot import Node modules. Check the host's data handling rules first.

Resolve the absolute path of [resident.mjs](../scripts/resident.mjs) from this skill's installed
directory. Set `helperPath` and `inputPath` to trusted absolute paths. For a known fixture, pin
`expected` to its lowercase SHA-256. For initial exploration omit the second argument and keep
the returned digest with the result. No downloaded packages are required.

```js
var { pathToFileURL } = await import("node:url");
var { snapshot } = await import(pathToFileURL(helperPath).href);
var run = snapshot(inputPath, { expected });
nodeRepl.write([run.digest, run.query(rows => rows.length)]);
```

For an array of events with stable IDs, count failures, then ask which events to inspect.

```js
nodeRepl.write(run.query(rows => rows.filter(r => r.status === "failed").length));
```

```js
nodeRepl.write(run.query(rows => rows.filter(r => r.status === "failed")
  .slice(-3).map(r => [r.id, r.stage])));
```

```js
try { nodeRepl.write(run.verify()); } finally { run.close(); }
```

The default 32 MiB input limit is a local guard. Decoded objects may use much more memory.
Use UTF-8 JSON, JSONL or NDJSON. Only pass trusted synchronous, pure callbacks. The module
freezes parsed data, checks file metadata around queries and rereads for final digest verification.
Neither metadata nor freezing secures untrusted paths or callbacks. Discard results on mismatch.
For a changing source, stream it or explicitly select a new version. After idle reset, rebuild
imports and check the original digest before repeating a read. Never replay a possible write.
Do not keep credentials, pending effects or the only copy of a result in REPL memory.
