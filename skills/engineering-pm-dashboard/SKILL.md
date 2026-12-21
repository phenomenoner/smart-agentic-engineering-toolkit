---
name: engineering-pm-dashboard
description: Create or update an engineering project roadmap dashboard with stable work IDs, validated dependencies, evidence-backed progress, and optional local interaction. Use when a user requests such a dashboard or dependency-based work overview. Do not use for a small task, a generic product metrics dashboard, ordinary PMO coordination, or a request solely for a work log.
license: MIT
metadata:
  version: "0.1.0"
  toolkit-version: "0.7.0"
  toolkit-phase: "planning"
  toolkit-contribution-protocol: "v1"
---

# Engineering PM Dashboard

Build the smallest useful project view for the requested work. Reuse an existing roadmap and project conventions when adequate; a static document is sufficient unless interaction is requested or materially useful. This skill does not require a dashboard for ordinary engineering work. Project planning state is not permission to implement, dispatch, publish, deploy, or perform live actions.

## Source and dependencies

Identify the authoritative roadmap and existing acceptance evidence; retain its task IDs across edits and regeneration. Each task needs a unique stable ID, deliverable, owner or role, status, explicit prerequisite IDs, and a verifiable acceptance/evidence pointer or an honest pending marker. Separate actual dependency edges from priorities, phase labels, estimates and narrative ordering. Preserve uncertain dependencies as unresolved rather than guessing. If a status claims completion, link evidence supporting that claim at its actual verification level; absent or contradictory proof stays pending or disputed.

Before presenting a dependency-derived ready set, validate unique IDs and edges, reject unknown, malformed or duplicate dependencies and report cycles with affected IDs. A not-started task is ready only when every actual prerequisite is accepted complete and no other known blocker or authorization gate prevents starting. Surface completion that conflicts with unfinished prerequisites as an inconsistency requiring reconciliation; do not silently turn it into readiness or acceptance. Show dependency direction and blockers clearly; recalculate after source updates.

Recommend parallel candidates only from the ready set, with no dependency path between them, independent deliverables and non-overlapping write ownership, shared contracts settled, and within explicitly provided current capacity and authority. Unknown capacity or ownership means no safe dispatch recommendation. A recommendation does not dispatch agents; invoke `pmo-stance` and `baton-fanout-skill` only when their own triggers and active runtime policy permit actual delegation.

For example, A and B have no prerequisites; C depends on A. If A and B are accepted complete, C is ready. If B merely has a local check, it remains unaccepted; if C is marked complete while A is not, flag the ordering conflict. Never infer an edge between A and B from their display order.

## Progress, interaction and history

Calculate total and milestone counts from the same complete task set, unaffected by search or filters. Identify whether each count means source-accepted or local checked progress and keep the two distinct. Optional browser checks, notes and export are personal overlays keyed by stable ID, not formal status or proof. Make this distinction visible; preserve overlay state through regeneration when feasible and handle unknown IDs or incompatible source versions explicitly. Import, export or synchronization must never silently overwrite authoritative source or acceptance evidence.

When the project uses a WAL, append actual decisions, changes, verification and next conditions without rewriting historical entries; do not fabricate events from checkmarks. `engineering-wal` owns durable continuity when its separate trigger applies; a dashboard alone does not create a mandatory WAL. An authorized acceptance update changes the authoritative roadmap and references real evidence, with a corresponding append when the project convention requires it.

## Verify the delivered scope

Use a bounded check proportional to the requested artifact: validate the graph and source-to-view task IDs, counts, completion conflicts and correct ready set. For interactive output, exercise checking and unchecking, filter-independent counts, reload and any requested import/export in an isolated local context; verify its overlay cannot change authoritative acceptance. Check layout at a relevant narrow viewport when applicable. Report the exact commands/scenarios and what remains unverified; static validation alone does not establish browser behavior, live execution or user acceptance.

<!-- TOOLKIT-CONTRIBUTION-PROTOCOL:v1 -->
For material changes use `evolve-engineering-toolkit`: edit canonical source, not an installed copy, and provide the exact diff and a discriminating eval. Open a draft pull request only when authorized.
