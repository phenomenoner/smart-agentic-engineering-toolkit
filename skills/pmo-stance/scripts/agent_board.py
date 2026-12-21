"""Persistent asynchronous messages for agents sharing a local filesystem."""

from __future__ import annotations

import argparse
import json
import os
import re
import sqlite3
import sys
from contextlib import closing
from datetime import UTC, datetime
from pathlib import Path


SCHEMA = """
CREATE TABLE IF NOT EXISTS board_message (
    id INTEGER PRIMARY KEY,
    created_at TEXT NOT NULL,
    thread TEXT NOT NULL,
    sender TEXT NOT NULL,
    recipient TEXT NOT NULL,
    body TEXT NOT NULL,
    reply_to INTEGER REFERENCES board_message(id),
    request_id TEXT,
    UNIQUE (sender, request_id)
)
"""


def slug(value: str) -> str:
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]{0,79}", value):
        raise argparse.ArgumentTypeError("use 1–80 letters, digits, dots, underscores or hyphens")
    return value


def post(connection: sqlite3.Connection, args: argparse.Namespace, body: str) -> dict:
    recipient = args.recipient or "*"
    fields = (args.thread, args.sender, recipient, body, args.reply_to, args.request_id)
    with connection:
        connection.execute("BEGIN IMMEDIATE")
        connection.execute(SCHEMA)
        if args.reply_to is not None:
            parent = connection.execute(
                "SELECT thread FROM board_message WHERE id = ?", (args.reply_to,)
            ).fetchone()
            if parent is None or parent["thread"] != args.thread:
                raise ValueError("reply target must exist in the same thread")

        row = connection.execute(
            """INSERT INTO board_message
               (thread, sender, recipient, body, reply_to, request_id, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?)
               ON CONFLICT(sender, request_id) DO NOTHING RETURNING *""",
            (*fields, datetime.now(UTC).isoformat(timespec="seconds")),
        ).fetchone()
        if row is None:
            row = connection.execute(
                "SELECT * FROM board_message WHERE sender = ? AND request_id = ?",
                (args.sender, args.request_id),
            ).fetchone()
            names = ("thread", "sender", "recipient", "body", "reply_to", "request_id")
            if tuple(row[name] for name in names) != fields:
                raise ValueError("request ID is already in use for a different message")
        return dict(row)


def inbox(connection: sqlite3.Connection, args: argparse.Namespace) -> dict:
    rows = connection.execute(
        """SELECT * FROM board_message
           WHERE id > ? AND (? IS NULL OR thread = ?)
             AND (? IS NULL OR recipient IN (?, '*'))
           ORDER BY id LIMIT ?""",
        (args.after, args.thread, args.thread, args.recipient, args.recipient, args.limit + 1),
    ).fetchall()
    messages = [dict(row) for row in rows[: args.limit]]
    return {
        "messages": messages,
        "next_after": messages[-1]["id"] if messages else args.after,
        "has_more": len(rows) > args.limit,
    }


def markdown(page: dict) -> str:
    lines = ["# 代理人留言板", ""]
    for message in page["messages"]:
        recipient = "全體" if message["recipient"] == "*" else message["recipient"]
        lines.extend(
            [
                f'## #{message["id"]} · {message["thread"]}',
                "",
                f'`{message["sender"]}` → `{recipient}` · {message["created_at"]}',
            ]
        )
        if message["reply_to"] is not None:
            lines.append(f'回覆 #{message["reply_to"]}')
        lines.extend(["", *(f"    {line}" for line in message["body"].splitlines()), ""])
    if not page["messages"]:
        lines.extend(["目前無符合條件的留言。", ""])
    lines.append(f'下次查詢可使用 `--after {page["next_after"]}`。')
    if page["has_more"]:
        lines.append("還有後續留言。")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=os.environ.get("PMO_AGENT_BOARD_DB"))
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("open", help="create or reopen a board")

    write = commands.add_parser("post", help="append a message")
    write.add_argument("--from", dest="sender", required=True, type=slug)
    write.add_argument("--to", dest="recipient", type=slug)
    write.add_argument("--thread", required=True, type=slug)
    write.add_argument("--reply-to", type=int)
    write.add_argument("--request-id", type=slug)
    source = write.add_mutually_exclusive_group(required=True)
    source.add_argument("--body")
    source.add_argument("--file", type=Path, help="read a UTF-8 message from a file")

    read = commands.add_parser("inbox", help="read messages in ID order")
    read.add_argument("--to", dest="recipient", type=slug)
    read.add_argument("--thread", type=slug)
    read.add_argument("--after", type=int, default=0)
    read.add_argument("--limit", type=int, default=30)
    read.add_argument("--format", choices=("json", "markdown"), default="json")
    args = parser.parse_args()
    if args.db is None:
        parser.error("set --db or PMO_AGENT_BOARD_DB to a shared local database path")

    try:
        if args.command == "open":
            with closing(sqlite3.connect(args.db, timeout=5)) as connection, connection:
                connection.execute(SCHEMA)
            payload = {"database": str(args.db.resolve()), "status": "ready"}
        elif args.command == "post":
            if args.file is not None:
                with args.file.open(encoding="utf-8-sig") as source_file:
                    body = source_file.read(16001)
            else:
                body = args.body
            if not body.strip() or len(body) > 16000:
                raise ValueError("message must contain 1–16000 characters of text")
            with closing(sqlite3.connect(args.db, timeout=5)) as connection:
                connection.row_factory = sqlite3.Row
                connection.execute("PRAGMA foreign_keys = ON")
                payload = post(connection, args, body)
        else:
            if args.after < 0 or not 1 <= args.limit <= 500:
                raise ValueError("--after must be nonnegative and --limit must be 1–500")
            with closing(
                sqlite3.connect(args.db.resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
            ) as connection:
                connection.row_factory = sqlite3.Row
                payload = inbox(connection, args)
            if args.format == "markdown":
                print(markdown(payload))
                return 0
        print(json.dumps(payload, ensure_ascii=False))
    except (OSError, OverflowError, ValueError, sqlite3.Error) as error:
        print(f"agent board: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
