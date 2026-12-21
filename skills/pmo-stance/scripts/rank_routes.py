"""Recommend an admitted PMO route from local, comparable scores."""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import Any


def as_object(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    return value


def nonblank(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} must be a nonempty string")
    return value


def boolean(value: Any, label: str) -> bool:
    if not isinstance(value, bool):
        raise ValueError(f"{label} must be a boolean")
    return value


def bounded_number(value: Any, label: str, *, positive: bool = False) -> float:
    if type(value) not in (int, float) or not 0 <= value <= 100 or (positive and value == 0):
        interval = "(0, 100]" if positive else "[0, 100]"
        raise ValueError(f"{label} must be a number in {interval}")
    return float(value)


def admit_candidates(value: Any) -> tuple[dict[str, dict[str, Any]], dict[str, str]]:
    if not isinstance(value, list):
        raise ValueError("candidates must be an array")
    admitted: dict[str, dict[str, Any]] = {}
    excluded: dict[str, str] = {}
    for item in value:
        route = as_object(item, "candidate")
        route_id = nonblank(route.get("id"), "candidate.id")
        if route_id in admitted or route_id in excluded:
            raise ValueError(f"duplicate route ID: {route_id}")
        if boolean(route.get("admitted", False), f"{route_id}.admitted"):
            admitted[route_id] = route
        else:
            excluded[route_id] = nonblank(route.get("exclusion", "Not admitted"), "exclusion")
    return admitted, excluded


def comparable_scores(
    admitted: dict[str, dict[str, Any]], basis: str, objectives: dict[str, float]
) -> tuple[dict[str, tuple[float, ...]], dict[str, str]]:
    scores: dict[str, tuple[float, ...]] = {}
    gaps: dict[str, str] = {}
    for route_id, route in admitted.items():
        if route.get("scores") is None:
            gaps[route_id] = "No scores supplied"
            continue
        evidence = as_object(route["scores"], f"{route_id}.scores")
        if evidence.get("basis") != basis:
            gaps[route_id] = "Comparison basis differs or is missing"
            continue
        if not isinstance(evidence.get("source"), str) or not evidence["source"].strip():
            gaps[route_id] = "Evidence source is missing"
            continue
        values = as_object(evidence.get("values", {}), f"{route_id}.scores.values")
        missing = objectives.keys() - values.keys()
        if missing:
            gaps[route_id] = "Missing scores: " + ", ".join(sorted(missing))
            continue
        scores[route_id] = tuple(
            bounded_number(values[name], f"{route_id}.{name}") for name in objectives
        )
    return scores, gaps


def dominates(left: tuple[float, ...], right: tuple[float, ...]) -> bool:
    pairs = tuple(zip(left, right, strict=True))
    return all(a >= b for a, b in pairs) and any(a > b for a, b in pairs)


def host_candidates(policy, admitted, excluded, independent):
    """Intersect caller admission, role permission and current exact route availability."""
    role = policy.get("role")
    if role not in ("worker", "reviewer", "advisor"):
        raise ValueError("host_policy.role must be worker, reviewer or advisor")
    if independent and role != "reviewer":
        raise ValueError("independent review requires reviewer policy")

    def routes(field):
        value = policy.get(field)
        if not isinstance(value, list):
            raise ValueError(f"host_policy.{field} must be an array")
        return {nonblank(item, field) for item in value}

    allowed = routes("allowed_routes")
    available = routes("available_routes")
    for name in list(admitted):
        if name not in allowed or name not in available:
            del admitted[name]
            excluded[name] = "Outside role policy" if name not in allowed else "Unavailable"
    preferred = nonblank(policy.get("preferred"), "preferred")
    fallback = policy.get("fallback")
    if fallback is not None:
        fallback = nonblank(fallback, "fallback")
        if fallback == preferred:
            raise ValueError("fallback must differ from preferred")
    return role, preferred, fallback


def rank_routes(request: dict[str, Any]) -> dict[str, Any]:
    mode = request.get("mode", "auto")
    if mode not in ("auto", "manual"):
        raise ValueError("mode must be auto or manual")
    default = request.get("default_route")
    if default is not None:
        default = nonblank(default, "default_route")
    manual = request.get("manual_route")
    if manual is not None:
        manual = nonblank(manual, "manual_route")
        if mode != "manual":
            raise ValueError("manual_route requires manual mode")

    independent = boolean(request.get("independent_review_required", False),
                          "independent_review_required")
    admitted, excluded = admit_candidates(request.get("candidates"))
    fallback = None
    if "host_policy" in request:
        policy = as_object(request["host_policy"], "host_policy")
        role, default, fallback = host_candidates(policy, admitted, excluded, independent)
        independent = role == "reviewer"
        if not boolean(policy.get("allow_ranking", False), "allow_ranking"):
            mode = "manual"
    result = {
        "status": "incomplete" if independent else "direct",
        "reason": "no_admitted_route",
        "selected": None,
        "pareto_front": [],
        "weighted_scores": {},
        "excluded_routes": excluded,
        "evidence_gaps": {},
    }
    if manual is not None:
        if manual in admitted:
            return dict(result, status="selected", reason="manual_override", selected=manual)
        return dict(result, status="incomplete" if independent else "unavailable",
                    reason="manual_route_not_admitted")

    if default in admitted:
        result.update(status="selected", reason="policy_default", selected=default)
    elif fallback in admitted:
        result.update(status="selected", reason="policy_fallback", selected=fallback)
    elif mode == "manual" and admitted:
        result["reason"] = "policy_default_not_admitted"
    if mode == "manual" or not admitted:
        return result

    raw_objectives = as_object(request.get("objectives", {}), "objectives")
    basis = request.get("basis")
    if basis is None or not raw_objectives:
        result["evidence_gaps"] = {route: "Comparison basis or objectives missing" for route in admitted}
        if result["selected"] is None:
            result["reason"] = "insufficient_evidence"
        return result
    basis = nonblank(basis, "basis")
    objectives = {
        nonblank(name, "objective name"): bounded_number(weight, f"{name}.weight", positive=True)
        for name, weight in sorted(raw_objectives.items())
    }
    scores, gaps = comparable_scores(admitted, basis, objectives)
    if gaps:
        result["evidence_gaps"] = gaps
        if result["selected"] is None:
            result["reason"] = "insufficient_evidence"
        return result

    front = sorted(
        route_id for route_id, score in scores.items()
        if not any(dominates(other, score) for other in scores.values())
    )
    weight_sum = math.fsum(objectives.values())
    weights = tuple(weight / weight_sum for weight in objectives.values())
    weighted = {
        route_id: math.fsum(score * weight for score, weight in zip(scores[route_id], weights, strict=True))
        for route_id in front
    }
    best = max(weighted.values())
    tied = [route_id for route_id in front
            if math.isclose(weighted[route_id], best, rel_tol=0, abs_tol=1e-9)]
    selected = default if default in tied else tied[0]
    return dict(result, status="selected", reason="pareto_weighted", selected=selected,
                pareto_front=front, weighted_scores=weighted)


def unique_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("request", nargs="?", type=Path, help="JSON file (default: stdin)")
    args = parser.parse_args()
    try:
        raw = args.request.read_text(encoding="utf-8") if args.request else sys.stdin.read()
        data = json.loads(raw, object_pairs_hook=unique_keys)
        print(json.dumps(rank_routes(as_object(data, "request")), indent=2, sort_keys=True))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
