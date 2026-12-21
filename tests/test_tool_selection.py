import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def test_live_tool_selection_examples(tmp_path):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node is optional outside the Codex adapter")
    subprocess.run([node, str(ROOT / "tests/resident.test.mjs"), str(tmp_path)], check=True)


def test_routes_use_current_host_and_preserve_direct_paths():
    compose = (SKILLS / "programmatic-tool-composition/SKILL.md").read_text(encoding="utf8")
    assert "persistent Node REPL" in compose
    assert "fresh V8 isolate" in compose and "aar-operations" not in compose
    for name in ("engineering-implementation", "batch-complete-independent-review",
                 "pmo-stance", "engineering-wal"):
        text = (SKILLS / name / "SKILL.md").read_text(encoding="utf8")
        assert not re.search(r"gpt-\d+\.\d+-(terra|sol|luna|astra)", text)
    cases = json.loads((ROOT / "evals/cases/acceptance.json").read_bytes())["cases"]
    by_id = {row["id"]: row for row in cases}
    assert "long-run-supervisor" in by_id["NON-LONGRUN-NATIVE-01"]["expectedNotSelected"]
    assert "disconnect" in by_id["ACT-LONGRUN-01"]["promptOrCondition"]


def test_selection_corpus_names_and_conflicts():
    data = json.loads((ROOT / "evals/cases/tool-selection.json").read_bytes())
    names = set(json.loads((ROOT / "manifest/toolkit.json").read_bytes())["ownedSkills"])
    cases = data["cases"]
    assert len({c["id"] for c in cases}) == len(cases) == 10
    for case in cases:
        yes, no = set(case["expectedSelected"]), set(case["expectedNotSelected"])
        assert not yes & no
        assert yes | no <= names
        assert case["observablePass"]


def test_debug_exclusion_only_for_ignored_untracked_root(tmp_path):
    from scripts.validate_toolkit import _public_paths

    debug = tmp_path / ".debug"
    debug.mkdir()
    record = debug / "private.md"
    record.write_text("local", encoding="utf8")
    (tmp_path / ".gitignore").write_text(".debug/\n", encoding="utf8")
    assert record in set(_public_paths(tmp_path))

    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    git("init")
    assert record not in set(_public_paths(tmp_path))
    git("add", "-f", ".debug/private.md")
    assert record in set(_public_paths(tmp_path))
    nested = tmp_path / "skills" / ".debug"
    nested.mkdir(parents=True)
    other = nested / "other.md"
    other.write_text("nested", encoding="utf8")
    assert other in set(_public_paths(tmp_path))
