# Engineering tool selection

Start with the result the user needs. Pick the smallest path that can check it. The rows below
are alternatives. No row launches a second skill, creates a log or authorizes an effect by itself.

| Situation | First action | Change course when |
| --- | --- | --- |
| One literal or a narrow edit | Read the relevant lines or use the required host tool | A caller, dependency or failing test changes the scope |
| Cross-file call path | Use an existing current index with `codegraph-first-navigation` | Stale or absent coverage requires source inspection |
| Known checks on one dataset | One reproducible batch in the project environment | A new question needs the same expensive parse |
| Follow-ups on stable JSON | Use a persistent Node REPL and the [snapshot guide](../skills/programmatic-tool-composition/references/resident.md) if available | Input changes, the kernel resets or data exceeds the bound |
| Rolling logs or a very large file | Filter or stream with a range, count and source offsets | Missing evidence requires a different range |
| Independent tool reads | Let `programmatic-tool-composition` reduce results in one bounded call | A write, dependency, permission check or tool contract requires separate calls |
| Long-running work | Reuse the original blocking handle | Verified output loss, ambiguous recovery or several process receipts justify `long-run-supervisor` |
| Native agents | Wait on the host mailbox after independent work finishes | An uncertain send needs reconciliation before any new attempt |
| A task fits one context after filtering | Answer directly with source IDs | Independent work has a measurable advantage over briefing and verification |
| Multiple bounded workers | Check eligibility and ownership with Baton. Use `pmo-stance` when requested | A single owner can resolve the coupling more cheaply |
| Durable coordination | Use the existing record, then `engineering-wal` if recovery still needs one | A progress view is requested, in which case use `engineering-pm-dashboard` |
| Routine review | Read the diff, callers and tests | Independence or an actual release gate requires the formal review protocol |

## Preserve evidence while reducing data

Keep the source version, record IDs, join keys, denominators and missing ranges. For example,
two summaries of application startup can lose the process ID that connects a reuse event to
the original launch. Join by that ID before summarizing. A missing field is different from a
confirmed negative. Compare an extra model call against a simple deterministic join first.

## Keep routing current

Read the host policy and live capability list before choosing a role. Follow the [route
inspector contract](../skills/pmo-stance/references/route-selection.md) if a comparison is
useful. Confirm the exact route at dispatch. Scores cannot establish privacy, independence,
authority or availability. Keep the selected main agent unchanged.

## Optional host hint

A host can make this discoverable with a short pointer in its own instructions:

> For repeated analysis or independent reads, consult programmatic-tool-composition. Batch
> known checks, reuse a verified snapshot for follow-ups, and retain source IDs. Prefer native
> waits. Recheck role eligibility and current routes before delegating.

Install that hint only where the skill is exposed. Tool-specific requirements still apply.
