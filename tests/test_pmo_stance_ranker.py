import json
import subprocess
import sys
from pathlib import Path
from runpy import run_path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills" / "pmo-stance" / "scripts" / "rank_routes.py"
rank_routes = run_path(str(SCRIPT))["rank_routes"]
BASIS = "same fixture, workload and fixed scoring rubric"
DEFAULT = "native:old-generation:high"
ALTERNATE = "native:alternate:high"


def route(route_id, quality, time_score, *, admitted=True, basis=BASIS):
    return {
        "id": route_id,
        "admitted": admitted,
        "scores": {
            "basis": basis,
            "source": "synthetic fixture",
            "values": {"quality": quality, "time": time_score},
        },
    }


def request(*candidates, **overrides):
    return {
        "default_route": DEFAULT,
        "basis": BASIS,
        "objectives": {"quality": 2, "time": 1},
        "candidates": list(candidates),
        **overrides,
    }


def test_pareto_filters_before_ranking_and_ignores_dominated_candidates():
    standard = route(DEFAULT, 80, 90)
    deeper = route(ALTERNATE, 95, 70)
    dominated = route("dominated", 79, 31)
    excluded = route("excluded", 100, 100, admitted=False)
    expected = rank_routes(request(standard, deeper))
    actual = rank_routes(request(excluded, dominated, deeper, standard))

    assert actual["status"] == "selected"
    assert actual["reason"] == "pareto_weighted"
    assert actual["selected"] == expected["selected"] == ALTERNATE
    assert actual["pareto_front"] == expected["pareto_front"] == [ALTERNATE, DEFAULT]
    assert actual["weighted_scores"] == expected["weighted_scores"]
    assert actual["excluded_routes"] == {"excluded": "Not admitted"}
    assert actual["evidence_gaps"] == {}


def test_equal_frontier_scores_prefer_the_host_default():
    output = rank_routes(request(route(ALTERNATE, 80, 90), route(DEFAULT, 90, 80),
                                 objectives={"quality": 1, "time": 1}))

    assert output["pareto_front"] == [ALTERNATE, DEFAULT]
    assert output["selected"] == DEFAULT


@pytest.mark.parametrize("problem", ["no_scores", "different_basis", "missing_objective"])
def test_incomplete_coverage_preserves_the_evidence_gap(problem):
    candidate = route(ALTERNATE, 99, 0)
    if problem == "no_scores":
        del candidate["scores"]
    elif problem == "different_basis":
        candidate["scores"]["basis"] = "different rubric"
    else:
        del candidate["scores"]["values"]["time"]

    output = rank_routes(request(route(DEFAULT, 70, 91), candidate))
    assert output["selected"] == DEFAULT
    assert output["reason"] == "policy_default"
    assert output["pareto_front"] == []
    assert set(output["evidence_gaps"]) == {ALTERNATE}


def test_zero_is_a_valid_score():
    output = rank_routes(request(route(DEFAULT, 70, 5), route(ALTERNATE, 100, 0)))

    assert output["evidence_gaps"] == {}
    assert output["selected"] == ALTERNATE


def test_manual_selection_uses_explicit_route_or_current_policy_default():
    data = request({"id": DEFAULT, "admitted": True}, {"id": ALTERNATE, "admitted": True},
                   mode="manual")

    assert rank_routes(data)["selected"] == DEFAULT
    exact = rank_routes(dict(data, manual_route=ALTERNATE))
    assert exact["selected"] == ALTERNATE
    assert exact["reason"] == "manual_override"
    assert exact["pareto_front"] == []


def test_unavailable_exact_choice_does_not_select_admitted_alternative():
    data = request(route(DEFAULT, 80, 90), route(ALTERNATE, 95, 70, admitted=False),
                   mode="manual", manual_route=ALTERNATE)

    assert rank_routes(data)["selected"] is None
    assert rank_routes(data)["status"] == "unavailable"
    independent = rank_routes(dict(data, independent_review_required=True))
    assert independent["status"] == "incomplete"
    assert independent["selected"] is None


def test_missing_admitted_default_leaves_direct_work_or_review_gap():
    data = request({"id": ALTERNATE, "admitted": True})

    assert rank_routes(data)["status"] == "direct"
    output = rank_routes(dict(data, independent_review_required=True))
    assert output["status"] == "incomplete"
    assert output["reason"] == "insufficient_evidence"
    assert output["selected"] is None


@pytest.mark.parametrize("score", [True, float("nan"), -1, 101])
def test_invalid_score_is_rejected(score):
    with pytest.raises(ValueError, match="quality must be a number"):
        rank_routes(request(route(DEFAULT, score, 50)))


def test_cli_reads_json_and_rejects_ambiguous_keys():
    valid = subprocess.run(
        [sys.executable, str(SCRIPT)], input=json.dumps(request(route(DEFAULT, 70, 60))),
        capture_output=True, text=True, check=True,
    )
    assert json.loads(valid.stdout)["selected"] == DEFAULT

    invalid = subprocess.run(
        [sys.executable, str(SCRIPT)],
        input='{"candidates":[{"id":"route", "admitted":false, "admitted":true}]}',
        capture_output=True, text=True, check=False,
    )
    assert invalid.returncode != 0
    assert "duplicate JSON key: admitted" in invalid.stderr


def policy(**changes):
    return dict({
        "role": "worker",
        "preferred": "host:new:high",
        "fallback": "host:backup:high",
        "allowed_routes": ["host:new:high", "host:backup:high"],
        "available_routes": ["host:new:high", "host:backup:high"],
    }, **changes)


def test_generation_change_invalidates_old_scores_and_effort():
    old = route(DEFAULT, 100, 100)
    other_effort = route("host:new:low", 100, 100)
    current = route("host:new:high", 70, 60)
    backup = route("host:backup:high", 90, 90)
    data = request(old, other_effort, current, backup, host_policy=policy())
    output = rank_routes(data)
    assert output["selected"] == current["id"]
    assert set(output["excluded_routes"]) == {DEFAULT, other_effort["id"]}
    assert output["reason"] == "policy_default"
    data["host_policy"]["allow_ranking"] = True
    assert rank_routes(data)["selected"] == backup["id"]


def test_disappearing_model_requires_live_authorized_fallback():
    first, backup = "host:new:high", "host:backup:high"
    data = request(route(first, 100, 100), route(backup, 50, 50),
                   host_policy=policy(available_routes=[backup]))
    output = rank_routes(data)
    assert output["selected"] == backup and output["reason"] == "policy_fallback"
    explicit = rank_routes(dict(data, mode="manual", manual_route=first))
    assert explicit["status"] == "unavailable" and explicit["selected"] is None
    data["host_policy"]["allowed_routes"] = [first]
    assert rank_routes(data)["status"] == "direct"
    data["host_policy"]["role"] = "reviewer"
    assert rank_routes(data)["status"] == "incomplete"


def test_scores_cannot_upgrade_worker_to_review_or_override_named_route():
    data = request(route("host:new:high", 99, 99), host_policy=policy(),
                   independent_review_required=True)
    with pytest.raises(ValueError, match="reviewer"):
        rank_routes(data)
    data["host_policy"] = policy(role="reviewer", allowed_routes=["review:separate:high"])
    assert rank_routes(data)["selected"] is None
    data["host_policy"] = policy(role="reviewer", available_routes=None)
    with pytest.raises(ValueError, match="available_routes"):
        rank_routes(data)


def test_review_fallback_and_explicit_route_stay_separate():
    a, b = "review:primary:high", "review:backup:high"
    p = policy(role="reviewer", preferred=a, fallback=b, allowed_routes=[a, b],
               available_routes=[b])
    req = request(route(a, 100, 100), route(b, 70, 70), host_policy=p)
    assert rank_routes(req)["selected"] == b
    assert rank_routes(dict(req, mode="manual", manual_route=a))["status"] == "incomplete"
    p["available_routes"] = [a, b]
    assert rank_routes(dict(req, mode="manual", manual_route=b))["selected"] == b
