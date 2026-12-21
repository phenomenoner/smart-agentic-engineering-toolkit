# Select an eligible worker route

## Check the current role before scoring

For a live decision supply a fresh `host_policy` snapshot from the host. The offline inspector
does not discover routes, verify credentials or dispatch work. Requests without this field are
legacy offline comparisons only. Never use their result alone to dispatch.

```json
{
  "host_policy": {
    "role": "worker",
    "preferred": "native:current:high",
    "fallback": "native:alternate:high",
    "allowed_routes": ["native:current:high", "native:alternate:high"],
    "available_routes": ["native:alternate:high"]
  },
  "candidates": [
    {"id": "native:current:high", "admitted": true},
    {"id": "native:alternate:high", "admitted": true}
  ]
}
```

These are fictional IDs. A candidate must pass all three checks: admission for this job, permission
for the requested role, and current availability at the exact provider, model, effort and access
path. A host policy replaces a saved default. For an explicit user choice set `mode` to `manual`
and supply `manual_route`. An unavailable choice remains unavailable. A reviewer requires
`role=reviewer` and a distinct, qualified identity. A missing reviewer leaves the review incomplete.

Use role `worker` for bounded execution and `advisor` for advice. An advisor cannot sign an
independent verdict. Never import another host's role assignments. Include a fallback only when
the host permits that exact substitution. Announce it and reconcile any prior attempt before use.
By default a policy selects its admitted preference or fallback. Set `allow_ranking` to true only
when policy permits score-based selection among the remaining routes. A missing live inventory
cannot be filled from a cached score. Rebuild the snapshot when availability or policy changes.


Apply Baton and the active host policy before preparing a route list. Use one exact route ID per host, provider, model, effort, and access path. Exclude a route if the role, independence, data boundary, tool access, authority, capacity, or allowed budget is unknown or incompatible. Apply any mandatory host routing rule as an eligibility boundary. A host preference can supply a default or break a tied score. Preserve explicit choices and current task authority.

For automatic ranking, choose the objectives and weights before looking at the winner. Compare scores on a shared task, evidence set, and rubric. Use a fixed 0–100 scale where higher means better. Translate lower-is-better measurements using fixed bounds or anchors agreed for the task. Keep cash, subscription quota, and elapsed time as distinct objectives when used. Include briefing, integration, verification, and likely rework when the evidence permits. Prefer comparable completed-task measures. Public capability benchmarks can inform a rubric and do not establish local quota, effective tools, or delivery cost. If low and high plausible scenarios reverse the choice, report the trade-off and use the admitted policy default unless the user supplied a preference resolving it.

The inspector evaluates a local JSON request with Python 3.11 or later. It reads stdin by default or a JSON file given as its only argument. It makes no provider calls and writes its decision to stdout.

```sh
python <pmo-stance-dir>/scripts/rank_routes.py decision.json
```

This example uses fictional route IDs and synthetic scores. Use actual admitted IDs and evidence for a real decision.

```json
{
  "mode": "auto",
  "default_route": "host-default",
  "basis": "bounded-edit-suite-v1; fixed quality and time rubric",
  "objectives": {"accepted_quality": 2, "elapsed_time_score": 1},
  "candidates": [
    {"id": "host-default", "admitted": true, "scores": {
      "basis": "bounded-edit-suite-v1; fixed quality and time rubric",
      "source": "synthetic example", "values": {"accepted_quality": 85, "elapsed_time_score": 80}
    }},
    {"id": "higher-effort", "admitted": true, "scores": {
      "basis": "bounded-edit-suite-v1; fixed quality and time rubric",
      "source": "synthetic example", "values": {"accepted_quality": 90, "elapsed_time_score": 65}
    }}
  ]
}
```

- In `auto`, weights are positive numbers up to 100. Every objective needs a score from 0 to 100 for every admitted route on the same `basis`, with a source. Zero is a valid score. If any admitted route lacks comparable evidence, the result reports the gaps and uses the admitted default if present. `pareto_front` is empty when there is no comparable full set.
- The Pareto frontier contains routes for which no other admitted route is at least as good on every objective and strictly better on one. Among frontier routes the weighted mean picks the recommendation. Ties first favor the admitted host default and then sort by route ID. The weighted means of frontier routes appear in `weighted_scores`.
- In `manual`, use `manual_route` to select an exact admitted ID. With no explicit ID it uses the current role preference and any admitted fallback. Legacy offline requests use `default_route`. A missing or excluded explicit route returns `unavailable` and keeps `selected` empty. An excluded route may carry an `exclusion` reason for reporting.
- Set `independent_review_required` when the decision is for a required independent reviewer. If no route can be selected, the result is `incomplete`. For ordinary delegated work, a missing default without a usable scored choice returns `direct`.

Right before dispatch, recheck the selected route with the live host and honor any denial or change. Keep the original effect unresolved until its outcome is known. Record the selected route, reason, relevant evidence gap, and actual result with only the detail the task needs.
