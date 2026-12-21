---
name: pmo-stance
description: Use explicitly to coordinate an engineering outcome in PMO stance, select an eligible delegation route, or open an asynchronous local agent message board when requested. Use focused engineering skills for their own triggers.
license: MIT
metadata:
  version: "0.2.0"
  toolkit-version: "0.6.0"
  toolkit-phase: "coordination"
  toolkit-contribution-protocol: "v1"
---

# PMO Stance

Own the requested outcome, shared decisions, integration, verification, and final judgment. Identify the acceptance check and the next authorized action. Keep working through ready steps when one dependency is blocked. Invoke other engineering skills only when their own triggers apply.

## Open an agent message board

When the user asks to open or use an asynchronous agent board (for example, “開留言板”), follow [the local board workflow](references/agent-board.md). Reuse the task's existing board when continuing. Ordinary PMO coordination and quotes about a board leave storage untouched. Opening the board does not dispatch agents or expand their authority.

## Decide whether to delegate

- Start with direct work for a small, tightly coupled, or cheaply verified task. Keep checkpointing and formal review conditional on the task and the active policy.
- If there is an independently verifiable result worth delegating, use `baton-fanout-skill`. Give the worker one outcome, exclusive writable scope or a read-only boundary, minimum inputs, a check, and a finite budget. When Baton is unavailable, use the direct path where the task permits it. Required independent review remains incomplete without an eligible independent reviewer.
- Keep the selected main-agent model. Admit exact worker routes using the current user instructions, host policy, runtime, role, tools, data scope, and remaining budget. Use the host's effective route over a historical example. Read [route selection](references/route-selection.md) only when choosing a worker route.

## Choose and verify a route

Supply a fresh `host_policy` to the offline ranker for current decisions. Separate execution,
advice and independent review. Intersect the caller's admitted candidates with the role's allowed
routes and the currently available exact model and effort. Recheck after a model change.
A score cannot override a policy preference unless the host allows ranking. Missing or stale
availability calls for direct work or an explicit review gap. Never infer permission to spend,
share data or use an external fallback from a score.

- Honor an explicitly named route within the admitted set. For a manual choice without an exact route, use the active host policy's role default. Disclose an unavailable explicit selection and reconcile any uncertain prior effect before considering alternatives.
- For automatic scoring, use the offline ranker when comparable evidence covers the admitted candidates. The ranker finds the Pareto frontier and selects within it with disclosed weights. When evidence is incomplete, prefer the admitted host-policy default and explain the gap. Continue directly if eligible work can proceed without delegation.
- Immediately before dispatch, confirm current authority, data scope, the exact model and effort, tools, and capacity. A recorded score or earlier admission does not authorize a call. Use the actual host tool and verify effective route and result where exposed. The parent agent integrates the result and checks the delivered outcome.

<!-- TOOLKIT-CONTRIBUTION-PROTOCOL:v1 -->
For material changes, use `evolve-engineering-toolkit`. Keep the installed projection read-only and edit the canonical toolkit source. Supply an exact diff and a discriminating eval. Open a draft pull request only when authorized.
