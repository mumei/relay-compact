#!/usr/bin/env python3
"""Relay 0: strict, reversible, line-oriented AI task messages."""
import argparse
import json
import re
import sys

STATES = dict(zip(("accepted", "working", "blocked", "done", "failed"), "awbdf"))
REVERSE = {v: k for k, v in STATES.items()}
ESCAPE = {"\\": "\\", "|": "|", "n": "\n", "r": "\r", "t": "\t"}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}\Z")
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ud800-\udfff\u2028\u2029]")
MAX_BYTES = 65_536


def field(value):
    if not isinstance(value, str) or CONTROL.search(value):
        raise ValueError("field must be valid Unicode text without control characters")
    return (value.replace("\\", "\\\\").replace("|", "\\|").replace("\n", "\\n")
            .replace("\r", "\\r").replace("\t", "\\t"))


def encode(msg):
    if not isinstance(msg, dict):
        raise ValueError("message must be an object")
    kind = msg.get("type")
    if kind == "request":
        required, optional = {"type", "id", "task"}, "constraints"
        if not isinstance(msg.get("task"), str) or not msg["task"].strip():
            raise ValueError("empty task")
        parts = ["Q0", field(msg.get("id")), field(msg["task"])]
    elif kind == "reply":
        required, optional = {"type", "id", "status"}, "detail"
        status = msg.get("status")
        if not isinstance(status, str) or status not in STATES:
            raise ValueError("unknown status")
        parts = ["R0", field(msg.get("id")), STATES[status]]
    else:
        raise ValueError("unknown message type")
    if not required <= msg.keys() <= required | {optional}:
        raise ValueError("unexpected or missing fields")
    if not ID.fullmatch(msg["id"]):
        raise ValueError("invalid ID")
    if optional in msg:
        parts.append(field(msg[optional]))
    line = "|".join(parts)
    if len(line.encode("utf-8")) > MAX_BYTES:
        raise ValueError("message too long")
    return line


def decode(line):
    if not isinstance(line, str) or CONTROL.search(line) or any(c in line for c in "\r\n\t"):
        raise ValueError("invalid raw character")
    if len(line.encode("utf-8")) > MAX_BYTES:
        raise ValueError("message too long")
    parts, current, escaped = [], [], False
    for c in line:
        if escaped:
            if c not in ESCAPE:
                raise ValueError("unknown escape")
            current.append(ESCAPE[c])
            escaped = False
        elif c == "\\":
            escaped = True
        elif c == "|":
            parts.append("".join(current))
            current = []
        else:
            current.append(c)
    if escaped:
        raise ValueError("incomplete escape")
    parts.append("".join(current))
    if len(parts) not in (3, 4):
        raise ValueError("wrong field count")
    head, ident, value = parts[:3]
    if head == "Q0":
        out = {"type": "request", "id": ident, "task": value}
        optional = "constraints"
    elif head == "R0" and value in REVERSE:
        out = {"type": "reply", "id": ident, "status": REVERSE[value]}
        optional = "detail"
    else:
        raise ValueError("unknown version, type or status")
    if len(parts) == 4:
        out[optional] = parts[3]
    if encode(out) != line:
        raise ValueError("noncanonical message")
    return out


def strict_object(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("duplicate JSON key: " + key)
        out[key] = value
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("encode", "decode"))
    mode = parser.parse_args().mode
    try:
        payload = sys.stdin.buffer.read(MAX_BYTES * 8 + 1)
        if len(payload) > MAX_BYTES * 8:
            raise ValueError("input too long")
        raw = payload.decode("utf-8")
        if mode == "encode":
            result = encode(json.loads(raw, object_pairs_hook=strict_object))
        else:
            # Strip the CLI record terminator, never field whitespace.
            raw = raw.removesuffix("\n").removesuffix("\r") if raw.endswith("\r\n") else raw.removesuffix("\n")
            result = json.dumps(decode(raw), ensure_ascii=False, separators=(",", ":"))
        sys.stdout.buffer.write((result + "\n").encode("utf-8"))
    except (ValueError, RecursionError) as e:
        print(f"relay: {e}", file=sys.stderr)
        raise SystemExit(2)


if __name__ == "__main__":
    main()
