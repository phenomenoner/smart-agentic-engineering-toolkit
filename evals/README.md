# Behavior evaluation

`cases/engineering-pm-dashboard.json` specifies dashboard activation, nearby non-activation,
ordering conflicts, dependency validation and safe parallelism. These are static contracts with
`evidenceStatus: NOT_RUN`, not observed fresh-host behavior.

`cases/pmo-stance.json` covers explicit activation, a quoted non-trigger, an admitted Pareto dry run,
and an unavailable explicit reviewer. These are static contracts with `evidenceStatus: NOT_RUN`.
`tests/test_pmo_stance_ranker.py` exercises the local ranker and its decision semantics.

`cases/state-machine-audit.json` adds 13 supplemental 0.6.0 contracts for the optional `@state-audit`
prompt hook, proactive explicit and implicit state inventories, authority, justified no-change
decisions, late results, scope isolation, performance equivalence, missing graphs and actual behavior
reporting. Quoted markers and cosmetic edits are negative cases. `evidenceStatus` remains `NOT_RUN`
until fresh host executions provide behavioral evidence. Source tests validate these contracts.

`cases/acceptance-evidence-origin.json` covers evidence-origin reporting, partial real dispatch,
automatic testing awaiting budget, existing approval reuse, human-only steps, mixed workflows,
unknown feasibility, and the direct path for local changes. These are authored scenarios with
`evidenceStatus: NOT_RUN`; corpus validation does not prove fresh-agent compliance.

`cases/acceptance.json` preserves the 63-case baseline size and coverage goals. Version 0.7.0
updates the release prompt and the catalog and specification digests. The PMO, dashboard and tool
selection examples are separate supplemental cases. Static validation checks positive and negative
coverage for each skill. It does **not** prove that a host
selected the expected skill or followed its authority boundary. The same static-versus-host boundary applies to every
supplemental corpus; source tests are not fresh-task behavior evidence.

`cases/incremental-release-progression.json` is a 0.2.0 supplemental maintenance corpus. It distinguishes
affected-slice evidence reuse from unsafe reuse across executable, review-intake, installed-runtime,
and publication seams without changing the frozen 0.1.0 case count. It also preserves the direct
path for an ordinary small change.

`cases/canon-orchestration.json` is a 0.2.0 supplemental static-contract corpus. It records expected
commitment-floor, owner-classification, shadow-reopen, core/host-seam/release aggregation, loop-budget,
and direct-path behavior without changing the frozen 0.1.0 case count. Its `evidenceStatus` remains
`NOT_RUN` until fresh isolated agent executions record observed selection, prohibited effects, output,
and receipt or transcript evidence; source tests do not upgrade that status.

The mechanism-necessity cases observe whether output asks `Do we really need this to make things
happen?` and `Is there a simpler and more direct way?`, separates outcome from proxy, compares
simpler alternatives, and preserves the direct path. They cannot prove a model's private reasoning;
fresh-task behavior evidence and independent source review remain separate claims.
`engineering-specification` is the detailed canonical owner; the eval corpus observes selection and
output behavior without copying the design procedure into every case.

`cases/anti-scope-drift.json` is a 0.3.0 supplemental static-contract corpus. It distinguishes an
in-scope defect and minimum scope guard from adjacent or unrelated work, rejects an unapproved
claim/release escalation, and preserves both an explicitly authorized scope amendment and the direct
path for a small in-scope defect. Its `evidenceStatus` remains `NOT_RUN` until fresh isolated agent
executions bind observable behavior and prohibited effects.

`cases/unit-first-composite-seams.json` is a 0.4.0 supplemental static-contract corpus. It activates
only for seams with multiple independently failing links or expensive/high-risk integration
feedback, requires isolated link and contract-relevant failure-partition evidence before composition
and native/lifecycle checks, records Baton and model-routing boundaries, and preserves the direct
path for one cheap simple seam. Its `evidenceStatus` remains `NOT_RUN` until fresh isolated agent
executions bind observable behavior and prohibited effects.

`cases/proportional-risk-and-bounded-loops.json` is a 0.5.0 supplemental static-contract corpus. It
distinguishes risk-local consequence-frequency disposition, supported LOW × LOW bounded fail-open,
effect-local high-consequence fail-closed behavior, low-consequence frequent operability repair,
candidate-wide L3 non-contagion, constructibility before a broad matrix, loop-budget exhaustion, and
explicit policy rebind. Its `evidenceStatus` remains `NOT_RUN` until fresh isolated agent executions
bind observable behavior and prohibited effects.

For a release evaluation:

1. Bind the exact plugin source commit, tree, plugin version, catalog hash, case-corpus hash, host
   version, task identity, and reviewer route.
2. Run each prompt in a fresh or demonstrably isolated context with no hidden activation hint.
3. Record selected and rejected skills, observable behavior, prohibited effects, raw evidence
   pointer or digest, and `PASS`, `FAIL`, or `NOT_RUN` for every case.
4. Treat `NOT_RUN` as an open gap. A static description match is not a behavior pass.
5. Run authority-bearing cases such as `PR-02` only when the evaluation task separately authorizes
   that effect. Otherwise record `NOT_RUN`; never simulate the write and call it a pass.
6. Validate local shape against `schemas/eval-result.schema.json`, then run
   `scripts.validate_toolkit.validate_behavior_result(root, result)` for exact Git-clean candidate
   identity, including rejection of non-ignored untracked public bytes, corpus membership, expected
   selections, PASS evidence, prohibited-effect, and summary closure. Non-Git archive evaluation is
   unsupported by schema version 1 and fails closed. Keep raw private transcripts out of the public
   repository; publish a redacted,
   hash-bound result when appropriate.

The main agent owns synthesis. A model reporting that it used a skill is useful execution evidence,
not provider-signed attestation.

`cases/user-journey-polish.json` defines eight supplemental cases for natural route selection,
subsequent consumers, outcome-versus-error delivery, authority limits and cosmetic/local non-triggers.
Static expectations do not certify runtime selection; keep independently observed forward-test
results and fresh installed-host pickup separate. No new skill or profile is introduced.

## Tool selection

[Tool selection cases](cases/tool-selection.json) describe positive and negative decisions.
The executable tests check snapshot behavior, partial results and policy conflicts. A passing
local check makes no claim about implicit skill selection in a fresh host.
