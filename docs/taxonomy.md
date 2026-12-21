# Skill taxonomy and routing

The toolkit is a collection, not one universal workflow. Select the smallest skill whose output and
stop condition match the request.

## Core lifecycle

```text
unresolved behavior -> engineering-specification
unknown failure cause -> engineering-debugging
explicit/implicit state-machine investigation or @state-audit -> engineering-debugging
authorized clear change -> engineering-implementation
ordinary or formal review -> batch-complete-independent-review
readiness/evidence gap -> completeness-and-test-synthesis
stable incident -> incident-to-regression
long or interrupted work -> engineering-wal
coordination and integration ownership -> pmo-stance
roadmap, dependencies and delivery evidence -> engineering-pm-dashboard
temporal check-then-mutate seam -> specify-temporal-ownership
material skill learning -> evolve-engineering-toolkit
```

The arrows are possible handoffs, not an automatic chain. For example, a known small defect may go
directly to implementation; an ordinary review does not require formal release artifacts; and a
short edit does not need a WAL.

`@state-audit` is an optional prompt hook owned by `engineering-debugging`. It covers proactive
state-machine inventories as well as observed failures, and follows the user's inventory-only or
optimization authority. Its detailed procedure lives in that skill's
`references/state-machine-audit.md`. Functional outcomes, correctness, performance and diagnosability
determine whether a change is useful. Keeping the current design can be the accepted result.

When a material plan introduces a mechanism, state the outcome/invariant and ask `Do we really need
this to make things happen?` and `Is there a simpler and more direct way?` The conditional full gate
belongs to `engineering-specification`; implementation, review, evidence, drill, continuity, and
adapter surfaces carry only short handoff/challenge guards. No additional skill, status, schema,
catalog row, or mandatory lifecycle is created.

When a new finding appears, severity does not make it new scope. `engineering-specification` owns the
detailed `IN_SCOPE` / `SCOPE_GUARD` / `ADJACENT_RISK` / `OUT_OF_SCOPE` decision and the material
scope-change checkpoint. Implementation, diagnosis, review, and evidence skills carry only short
guards at the point where they could absorb or escalate work. Scope classification stays in
the existing skills. Explicit in-scope changes can proceed without a new checkpoint or registry.

Risk disposition is also cross-lifecycle and **does not create a new skill**. No new persistent risk registry
is introduced. The observing owner records the
first affected effect boundary, **consequence × estimated frequency**, reversibility/containment, and
confidence. High-consequence effects fail closed locally. A supported low-consequence, low-frequency,
reversible residual may use **bounded fail-open** and a repair trigger without reopening unrelated
cells. `batch-complete-independent-review` owns risk-local review scope; `engineering-wal` owns numeric
loop budgets and toolkit policy binding for long tasks.

When one seam contains several independently failing links or makes integration feedback materially
expensive, `engineering-implementation` owns the unit-first construction order and
`completeness-and-test-synthesis` owns the evidence judgment: link and failure-partition checks,
then composition boundaries, then only the native or lifecycle behavior lower tiers cannot
represent. This is conditional; one cheap simple seam remains a direct implementation check. Baton
gates any useful disjoint fan-out and the main agent retains composed verification and synthesis.

## Distinctions that prevent overlap

- `engineering-debugging` establishes cause. `incident-to-regression` packages an already observed,
  stable incident into reusable evidence.
- `batch-complete-independent-review` finds defects in candidate work.
  `completeness-and-test-synthesis` judges whether a claim has adequate evidence.
- `engineering-specification` defines behavior before a material change.
  `specify-temporal-ownership` is the specialized contract for races, generations, ownership, and
  destructive effects after a check.
- `engineering-wal` is durable continuity. Context Canvas is an optional semantic map and snapshot
  index, never a prerequisite or evidence authority.
- `codegraph-first-navigation` is bounded current-repository navigation. Understand Anything is a
  persistent graph/dashboard integration. AAR/IPython CodeGraph is for exported AAR source-like
  artifacts, not live runtime state.
- `programmatic-tool-composition` batches pure/read-only tool work in one agent.
  `baton-fanout-skill` gates delegated workers. They are not interchangeable.

## Implicit invocation

Implicit invocation is allowed only for narrowly described, low-surprise task classes. WAL,
provider/model adapters, product maintenance, and broad assurance routing are explicit-only. The
machine-readable policy lives in `catalog/skills.json` and each skill's `agents/openai.yaml`.
