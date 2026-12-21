// Trusted local inputs only. Keep a separate snapshot per task.
import { createHash } from "node:crypto";
import { closeSync, openSync, readSync, realpathSync, statSync } from "node:fs";
import { isAbsolute } from "node:path";

function identity(path) {
  const s = statSync(path, { bigint: true });
  if (!s.isFile()) throw Error("Expected a regular file");
  return [s.dev, s.ino, s.size, s.mtimeNs, s.ctimeNs].join("/");
}

function freeze(value) {
  if (value && typeof value === "object") {
    for (const child of Object.values(value)) freeze(child);
    Object.freeze(value);
  }
  return value;
}

export function snapshot(path, { expected, maxBytes = 32 * 1024 * 1024 } = {}) {
  if (!isAbsolute(path)) throw Error("Supply an absolute path");
  const target = realpathSync(path);
  const key = identity(target);
  const size = statSync(target).size;
  if (!Number.isSafeInteger(maxBytes) || maxBytes < 1 || size > maxBytes)
    throw Error("Use a streaming reader or smaller snapshot");
  function check() {
    if (realpathSync(path) !== target || identity(target) !== key)
      throw Error("File changed. Reload explicitly.");
  }
  function read() {
    check();
    const bytes = Buffer.alloc(size);
    const fd = openSync(target, "r");
    try {
      let offset = 0;
      while (offset < size) {
        const n = readSync(fd, bytes, offset, size - offset, null);
        if (!n) throw Error("Short read");
        offset += n;
      }
    } finally {
      closeSync(fd);
    }
    check();
    return bytes;
  }
  const sha = b => createHash("sha256").update(b).digest("hex");
  function parse() {
    const bytes = read();
    const digest = sha(bytes);
    if (expected !== undefined && expected !== digest) throw Error("Unexpected input digest");
    const text = new TextDecoder("utf-8", { fatal: true }).decode(bytes);
    const rows = /\.(jsonl|ndjson)$/i.test(target)
      ? text.split(/\r?\n/).filter(s => s.trim()).map(s => JSON.parse(s))
      : JSON.parse(text);
    return { digest, rows: freeze(rows) };
  }
  let { digest, rows } = parse();
  return Object.freeze({
    digest, size,
    query(fn) {
      if (rows === undefined) throw Error("Closed");
      check();
      const answer = fn(rows);
      if (answer && typeof answer.then === "function") throw Error("Only synchronous queries");
      check();
      return answer;
    },
    verify() {
      if (rows === undefined) throw Error("Closed");
      if (sha(read()) !== digest) throw Error("Digest changed");
      return digest;
    },
    close() { rows = undefined; }
  });
}
