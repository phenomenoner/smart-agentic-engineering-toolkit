---
name: programmatic-tool-composition
description: Choose a batch, persistent Node REPL or bounded read-only tool composition for engineering data analysis. Use for repeated questions about one snapshot or reducing independent reads. Skip simple lookups, writes and native waits.
license: MIT
metadata:
  toolkit-version: "0.6.0"
  toolkit-phase: "codex-optimization"
  toolkit-contribution-protocol: "v1"
---

# Programmatic Tool Composition
<!-- TOOLKIT-CONTRIBUTION-PROTOCOL:v1 -->

## Choose the execution surface

- One lookup or an effectful operation: use the authorized typed tool directly. Read the live
  tool contract first. Use required context filters for bulk output.
- Questions known up front: run one reproducible batch in the project language. Use Python
  when its libraries or the existing test environment matter. Keep a maintained check in source.
- New questions about the same stable JSON or JSONL: if repeated parsing matters, use a
  persistent Node REPL when exposed and permitted. Reuse parsed records and return small
  aggregates with original IDs. See [the snapshot example](references/resident.md).
  Stop reuse on change, reset or task completion. If unavailable, use a direct batch.
- Large or changing logs: stream or index them and label the observed range. Keep the join
  keys, ordering and source locations. Do not pin a growing feed as a current snapshot.
- Indexed source structure: use the existing graph when its scope matches, then verify the
  definitions and tests. A literal lookup needs no new index.
- Several independent read-only calls across tools: use the composition runner below if
  joining or reducing results would avoid repeated model turns. Grouping calls is optional.
  Never wrap writes, approval boundaries or tools that require standalone execution.
- Native operations with durable output: wait on the same handle. A concrete output-loss or
  recovery problem can justify a supervisor. More elapsed time alone cannot.

## Compose only when useful

Ask `Do we really need this to make things happen?` and `Is there a simpler and more direct way?`
before adding state or parallel calls. Use `engineering-specification` for unresolved material
contracts. Keep routine decisions local. Respect the host's delegation rules and use
`baton-fanout-skill` before any subagent. Preserve one owner for final verification.

## Bound a multi-tool read

Before writing the program, identify:

```text
goal and derived output
input list and maximum item count
allowed tool methods
read-only assertion
parallelism limit
time or call budget
partial-failure policy
maximum returned preview
```

Do not load the whole tool catalog into model-visible output. If discovery is needed, filter `ALL_TOOLS` locally by a narrow name or description pattern and emit only the small matching set.

## Compose in Codex App JavaScript

Codex functions.exec runs in a fresh V8 isolate. Use the host tool schema for nested calls.

- Call nested tools through `await tools.<tool_name>(...)`.
- Await every promise; unawaited work is discarded when the isolate ends.
- Use `Promise.all` only for independent, provider-safe reads that must all succeed.
- Use `Promise.allSettled` when a bounded partial result is acceptable, and preserve each failure explicitly.
- Transform, filter, sort, join, validate, and truncate results before emitting them.
- Emit model-visible output with `text`, `image`, `audio`, or `generatedImage`; do not depend on `console`.
- Use `store` and `load` only for serializable task-local state needed by a later composition call. Do not treat stored state as authority or durable evidence.
- Do not use unavailable Node filesystem, process, network, or module APIs.

A safe read-only pattern is:

```javascript
const inputs = boundedInputs.slice(0, maxItems);
const omitted = boundedInputs.length - inputs.length;
const ok = [], failures = [];
if (!Number.isSafeInteger(concurrency) || concurrency < 1) throw Error("invalid concurrency");
for (let start = 0; start < inputs.length; start += concurrency) {
  const group = inputs.slice(start, start + concurrency);
  const settled = await Promise.allSettled(group.map(async id => {
    const reply = await tools.some_read_tool({ id });
    if (reply.isError) throw Error("tool error");
    return normalize(reply);
  }));
  settled.forEach((item, i) => {
    if (item.status === "fulfilled") ok.push(item.value);
    else failures.push(start + i);
  });
}
const complete = omitted === 0 && failures.length === 0;
const result = ok.length ? validateAndReduce(ok) : null;
text(JSON.stringify({ result, failures, omitted, complete }));
```

The example assumes a positive safe integer maxItems, a bounded array and a partial-safe reducer.
Check these before dispatch. Map the placeholder to a real typed method. Treat failures as input
positions. Never infer a complete negative answer from an omitted or failed read.

## Validate before returning

Confirm that:

- nested call count stayed within the declared bound;
- all nested methods were read-only and parallel-safe;
- the derived output satisfies its type, filter, sort, and size invariants;
- errors remain distinguishable from empty or negative results;
- partial results are labeled partial and list failed inputs;
- emitted output is a bounded summary, not a raw repository, log set, or tool catalog;
- no external effect occurred inside the composition wrapper.

If composition fails because a callable is unavailable, the schema is ambiguous, or a provider rejects the batch, fall back to the smallest direct-call sequence. Do not retry an unchanged composition repeatedly.

## Contribution protocol

When real use of this skill exposes a material improvement, missing safeguard, conflict, or retirement candidate, do not silently patch an installed copy, plugin cache, or generated projection. The toolkit repository is the canonical writable owner for toolkit-owned behavior.

1. Record a public-safe counterexample or redacted reproducer; the canonical commit; the current skill version and SHA-256; expected versus observed behavior; materiality; and compatibility, authority, safety, evidence, dependency-conflict, or retirement impact.
2. Prepare an exact unified diff against canonical source, the smallest activation, non-activation, or workflow eval that distinguishes the change, and provenance or change notes.
3. If GitHub writes are explicitly authorized, open a draft pull request against the canonical owner and read back its identity and state. Otherwise return a PR-ready packet and explicitly offer to open the draft pull request. Never claim that a draft pull request exists without that readback.
4. Route external dependency behavior changes to the actual upstream. A toolkit pull request may change only its pin, integration metadata, conflict handling, or retirement state unless ownership has explicitly transferred.

Material means that activation, non-activation, authority, safety, compatibility, observable workflow behavior, evidence quality, dependency conflict, or supported or retired status changes. A wording preference alone does not create PR churn.
