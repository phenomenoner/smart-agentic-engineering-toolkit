import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BOARD = Path(__file__).resolve().parents[1] / "skills/pmo-stance/scripts/agent_board.py"


def command(database, *args):
    return subprocess.run(
        [sys.executable, "-I", str(BOARD), "--db", str(database), *args],
        capture_output=True, encoding="utf-8", timeout=15, check=False,
    )


def payload(result):
    assert result.returncode == 0, result.stderr
    return json.loads(result.stdout)


def test_inbox_reply_and_idempotent_retry(tmp_path):
    db = tmp_path / "代理人 # board.sqlite3"
    assert payload(command(db, "open"))["status"] == "ready"
    handoff = ("post", "--from", "pmo", "--to", "worker", "--thread", "work",
               "--request-id", "task-1", "--body", "請回覆\n<article>demo</article>")
    first = payload(command(db, *handoff))
    assert payload(command(db, *handoff)) == first
    conflict = command(db, *handoff[:-1], "different")
    assert conflict.returncode == 1 and "already in use" in conflict.stderr
    page = payload(command(db, "inbox", "--to", "worker", "--thread", "work"))
    assert page["messages"] == [first]
    assert page["next_after"] == first["id"]

    reply = ("post", "--from", "worker", "--to", "pmo", "--reply-to", str(first["id"]),
             "--body", "已讀取")
    assert command(db, *reply, "--thread", "another").returncode == 1
    response = payload(command(db, *reply, "--thread", "work"))
    assert payload(command(db, "open"))["status"] == "ready"
    pmo = payload(command(db, "inbox", "--to", "pmo", "--after", str(first["id"])))
    assert pmo["messages"] == [response]
    assert response["reply_to"] == first["id"]
    rendered = command(db, "inbox", "--format", "markdown")
    assert rendered.returncode == 0
    assert "    <article>demo</article>" in rendered.stdout
    assert f"回覆 #{first['id']}" in rendered.stdout


def test_concurrent_submissions_have_unique_ids_and_paginate(tmp_path):
    db = tmp_path / "board.sqlite3"

    def write(index):
        return payload(command(db, "post", "--from", f"worker-{index}", "--thread", "work",
                               "--body", f"message {index}"))

    with ThreadPoolExecutor(max_workers=6) as workers:
        written = list(workers.map(write, range(16)))
    page = payload(command(db, "inbox", "--to", "pmo", "--limit", "7"))
    assert page["has_more"]
    remaining = payload(command(db, "inbox", "--to", "pmo", "--after", str(page["next_after"])))
    assert not remaining["has_more"]
    assert page["messages"] + remaining["messages"] == sorted(written, key=lambda row: row["id"])
    assert len({row["id"] for row in written}) == 16
