#!/usr/bin/env python3
"""Relay 0 and Relay 2: strict, reversible, line-oriented AI task messages."""
import argparse
import json
import re
import sys

STATES = dict(zip(("accepted", "working", "blocked", "done", "failed"), "awbdf"))
REVERSE = {v: k for k, v in STATES.items()}
STATES2 = dict(STATES, waiting_human="u")
REVERSE2 = {v: k for k, v in STATES2.items()}
VERBS2 = frozenset("find explain status check review choose plan make do ask".split())
PREFIXES2 = ("in:", "out:", "by:", "max:", "if:", "at:", "ok:", "re:", "!", "+", "?")

ESCAPE = {"\\": "\\", "|": "|", "n": "\n", "r": "\r", "t": "\t"}
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9._:/-]{0,127}\Z")
CONTROL = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f\ud800-\udfff\u2028\u2029]")
MAX_BYTES = 65_536


def field(value):
    if not isinstance(value, str) or CONTROL.search(value):
        raise ValueError("field must be valid Unicode text without control characters")
    return (value.replace("\\", "\\\\").replace("|", "\\|").replace("\n", "\\n")
            .replace("\r", "\\r").replace("\t", "\\t"))


def typed_parts(msg):
    ident = field(msg.get("id"))
    if not ID.fullmatch(ident):
        raise ValueError("invalid ID")
    base = {"type", "id", "version"}
    if msg.get("type") == "request":
        if msg.keys() != base | {"verb", "task", "clauses"}:
            raise ValueError("unexpected or missing request fields")
        verb = field(msg["verb"])
        if verb not in VERBS2:
            raise ValueError("unknown verb")
        task = field(msg["task"])
        if not task.strip() or not isinstance(msg["clauses"], list):
            raise ValueError("invalid task or clauses")
        parts = ["Q2", ident, verb, task]
        seen = set()
        for clause in msg["clauses"]:
            encoded = field(clause)
            key = next((x for x in PREFIXES2 if clause.startswith(x)), None)
            if key is None or not clause[len(key):].strip():
                raise ValueError("unknown or empty clause")
            value = clause[len(key):]
            if key in {"ok:", "re:"}:
                if key in seen:
                    raise ValueError("duplicate reference clause")
                seen.add(key)
            if key == "re:" and (not ID.fullmatch(value) or ident == value):
                raise ValueError("invalid earlier request ID")
            if key == "ok:" and value[0].isspace():
                raise ValueError("missing approval record reference")
            parts.append(encoded)
        return parts
    if msg.get("type") == "reply":
        required = base | {"status"}
        if not required <= msg.keys() <= required | {"detail"}:
            raise ValueError("unexpected or missing reply fields")
        state = field(msg["status"])
        if state not in STATES2:
            raise ValueError("unknown status")
        parts = ["R2", ident, STATES2[state]]
        if "detail" in msg:
            parts.append(field(msg["detail"]))
        if state == "waiting_human" and (len(parts) != 4 or not parts[3].strip() or not msg["detail"].strip()):
            raise ValueError("human decision detail required")
        return parts
    raise ValueError("unknown message type")


def encode(msg):
    if not isinstance(msg, dict):
        raise ValueError("message must be an object")
    if "version" in msg:
        if type(msg["version"]) is not int or msg["version"] != 2:
            raise ValueError("unsupported explicit version")
        line = "|".join(typed_parts(msg))
        if len(line.encode("utf-8")) > MAX_BYTES:
            raise ValueError("message too long")
        return line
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
    if parts[0] == "Q2":
        if len(parts) < 4:
            raise ValueError("wrong Q2 field count")
        out = {"type": "request", "version": 2, "id": parts[1],
               "verb": parts[2], "task": parts[3], "clauses": parts[4:]}
        if encode(out) != line:
            raise ValueError("noncanonical Q2 message")
        return out
    if len(parts) not in (3, 4):
        raise ValueError("wrong field count")
    head, ident, value = parts[:3]
    if head == "Q0":
        out = {"type": "request", "id": ident, "task": value}
        optional = "constraints"
    elif head == "R2" and value in REVERSE2:
        out = {"type": "reply", "version": 2, "id": ident, "status": REVERSE2[value]}
        optional = "detail"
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
