# Smart Agentic Engineering Toolkit

Version 0.6.0 adds the optional `@state-audit` prompt hook under `engineering-debugging` for
investigating and optimizing explicit and implicit state machines. Evaluate functional outcomes,
correctness, performance and diagnosability, then carry through authorized changes. An
evidence-backed no-change decision is valid. The host must first discover this skill version.

```text
@state-audit Investigate this project's explicit and implicit state machines, assess options,
implement justified local optimizations and report the verified operational changes.
```

For inventory only, say so in the request. Hosts can also use `$engineering-debugging` with the
same request. This is a portable prompt convention. The maintained procedure is in
[state-machine investigation and optimization](skills/engineering-debugging/references/state-machine-audit.md).

[繁體中文](README.md)

A public collection of focused, testable, and evolvable software-engineering skills. It captures a
practical workflow without imposing one mandatory methodology on every task.

The recommended path is: specify when uncertainty warrants it, implement, review, then close an
evidence gap or turn an incident into a drill until the claim is supported or a real stop condition
is reached. A task may enter directly at diagnosis, implementation, review, or incident conversion.
A small edit does not automatically need a plan, WAL, worktree, subagent, or full test suite.

When a specification would introduce a material mechanism, it explicitly asks “Do we really need
this to make things happen?” and “Is there a simpler and more direct way?” It separates the
observable outcome/invariant from a mechanism proxy and checks deletion, manual operation,
embedding or decision-time computation, and existing platform primitives before adding new state.
This is a conditional brake; an already clear small contract stays on the direct path.

**A new finding is not new scope.** Classify it against the authorized deliverable and claim before
acting: `IN_SCOPE`, minimum `SCOPE_GUARD`, `ADJACENT_RISK`, or `OUT_OF_SCOPE`. Any response that
raises the claim, acceptance level, release rigor, system boundary, authority, writable surface, or
external effects stops at an explicit scope-change checkpoint. A severe finding remains visible, but
severity alone cannot amend the task.

**Assurance is risk-local and proportional.** Classify a material finding at its first affected
effect boundary by **consequence × estimated frequency**, reversibility or containment, and evidence
confidence. Fail closed before a high-consequence authority, security, privacy, irreversible,
cutover, rollback, or delivery effect. A supported low-consequence, low-frequency, reversible
residual may use **bounded fail-open** with evidence and a repair trigger; it does not contaminate the
whole candidate, summon another full review, or raise the authorized claim.

## Choose a working method

Use one batch for known questions. Reuse a checked snapshot for follow-ups on stable data.
Prefer the original wait handle. Recheck the current role and model route before delegation.
See [engineering tool selection](docs/tool-selection.md) and the
[Node snapshot example](skills/programmatic-tool-composition/references/resident.md).

## What it adds

- Behavioral specifications with observable acceptance, non-goals, failure semantics, and a
  falsification plan instead of document ceremony, including the complexity, authority, recovery,
  and failure-state cost of a retained material mechanism.
- Separate skills for implementation, debugging, review, readiness judgment, and incident-derived
  regression so that one task class does not silently claim another's authority.
- A cross-lifecycle anti-scope-drift guard that keeps findings and verification proportional to the
  authorized claim while preserving explicit owner-approved amendments.
- A conditional unit-first ladder for costly composite seams: prove each independently failing link
  and contract-relevant failure class, then composition boundaries, then only the native or
  lifecycle behavior lower tiers cannot represent.
- A constructibility-before-formalization brake for unfamiliar OS/provider/runtime primitives, plus
  numeric specification, delivery, same-cause retry, and full-review wave limits. Stop the affected mechanism at its declared limit.
  Keep unrelated authorized work moving.
- Policy binding for long tasks: pin the toolkit version and canonical commit; changed rules require
  an explicit rebind checkpoint or a restarted new task, never silent mid-task mixing.
- Temporal ownership design for TOCTOU, ABA, PID or handle reuse, replacement cleanup, and rollback,
  including forbidden traces, linearization points, stable capabilities or CAS, and exact
  interleaving tests.
- WAL as the minimum durable resume map. Canvas, CodeGraph, AAR, knowledge graphs, and model workers
  remain optional augmentations rather than proof or authority.
- An optional [canon orchestration profile](workflows/specify-implement-review-drill.md) for long
  tasks: freeze the product commitment and target terminal stage with a stateless transition guard,
  coordinate five logical responsibility lenses through two budgeted loops and a shadow specification
  reopen, and separate core, each host seam, per-target release, and overall readiness so a milestone
  or one ready platform cannot masquerade as completion.
- An upstream-improvement protocol in every owned skill: material learning becomes public-safe
  evidence, an exact canonical patch, and a discriminating eval. A draft PR is opened only when the
  active task authorizes GitHub writes; otherwise the agent returns a PR-ready packet and offers to
  submit it.

## Skill groups

| Group | Skills |
| --- | --- |
| Core | `engineering-specification`, `engineering-debugging`, `engineering-implementation`, `engineering-wal`, `engineering-pm-dashboard`, `pmo-stance`, `batch-complete-independent-review`, `completeness-and-test-synthesis`, `incident-to-regression`, `specify-temporal-ownership`, `evolve-engineering-toolkit` |
| Assurance | `canon-engineering-disciplines` |
| Navigation and composition | `codegraph-first-navigation`, `programmatic-tool-composition` |
| Windows and Codex adapters | `long-run-supervisor`, `codex-app-mcp-update` |
| Explicit provider adapter | `claude-independent-review` |

Use [`$pmo-stance`](skills/pmo-stance/SKILL.md) to coordinate engineering delivery. The main agent owns
integration and acceptance, with Baton gating delegation. When admitted routes have comparable
evidence, an offline Pareto ranker can recommend a route. Manual selection uses the explicit route
or the active host policy's role default.

See [`catalog/skills.json`](catalog/skills.json) and [`docs/taxonomy.md`](docs/taxonomy.md) for exact
triggers, non-triggers, implicit-invocation policy, and canonical ownership.

## Host-native installation

Use the host's native distribution surface: Codex App installs the repository as a plugin; Hermes
Agent installs a managed profile under `~/.hermes/skills` or one independent skill through
`hermes skills install`; another Agent Skills-compatible harness should use its native manager or
the standalone profile installer. Never treat a plugin cache or installed projection as source.
Exact commands, conflict handling, update identity, and fresh-context proof are in
[`docs/installation.md`](docs/installation.md).

If loose skills with the same names already exist, first keep them in place and prove the plugin by
using a uniquely new skill in a fresh task. Then follow the recoverable, one-skill-at-a-time cutover
in [`docs/migration.md`](docs/migration.md). Never use a generic force switch to overwrite unknown
changes.

## External integrations

`baton-fanout-skill` remains owned by its existing repository and is only pinned as an
integration. Context Canvas, Understand Anything, and AAR also retain their own canonical owners.
See [`docs/integrations.md`](docs/integrations.md). Superpowers is comparative material only; its
mandatory bootstrap, TDD, worktree, fan-out, and reviewer chain are not reactivated.

## Validate and contribute

```powershell
python -m pip install --editable ".[dev]"
python scripts/validate_toolkit.py
python -m pytest -q
```

Read [`CONTRIBUTING.md`](CONTRIBUTING.md) before proposing a change. Do not edit an installed skill
or plugin cache. Change canonical source and include the activation, non-activation, or workflow eval
that distinguishes the repair.

## Claim boundary

Version 0.6.0 adds the optional state-machine investigation and optimization route under engineering-debugging. The existing 63-case baseline is retained and 13 supplemental static contracts are added. Source checks, installation contracts and fresh-host behavior evidence are reported separately.
