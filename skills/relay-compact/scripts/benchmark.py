#!/usr/bin/env python3
"""Measure each payload independently; tokenizer support is optional."""
import argparse
import json
from pathlib import Path
from relay import encode, decode

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--encoding", action="append", default=[])
args = p.parse_args()
rows = [json.loads(x) for x in Path(__file__).with_name("examples.jsonl").read_text(encoding="utf-8").splitlines()]
jp_status = {"accepted": "受付", "working": "作業中", "blocked": "停止", "done": "完了", "failed": "失敗"}


def conversational(m):
    if m["type"] == "request":
        out = f'{m["id"]}の作業をお願いします。作業内容は「{m["task"]}」です。'
        if "constraints" in m:
            out += f'制約は「{m["constraints"]}」です。'
    else:
        out = f'{m["id"]}の作業について、現在の状態は「{jp_status[m["status"]]}」です。'
        if "detail" in m:
            out += f'詳細は「{m["detail"]}」です。'
    return out


variants = {
    "自然文（例）": [conversational(m) for m in rows],
    "最小化JSON": [json.dumps(m, ensure_ascii=False, separators=(",", ":")) for m in rows],
    "Relay 0": [encode(m) for m in rows],
}
assert list(map(decode, variants["Relay 0"])) == rows
metrics = [("UTF-8 bytes", lambda s: len(s.encode("utf-8")))]
if args.encoding:
    try:
        import tiktoken
    except ImportError:
        p.error("token counts need tiktoken; omit --encoding for byte counts")
    for name in args.encoding:
        enc = tiktoken.get_encoding(name)
        metrics.append((name + " tokens", lambda s, e=enc: len(e.encode_ordinary(s))))

print(f"synthetic messages: {len(rows)}")
for label, count in metrics:
    sizes = {k: sum(map(count, v)) for k, v in variants.items()}
    base = sizes["最小化JSON"]
    print(label + ": " + ", ".join(f"{k} {v:,}" for k, v in sizes.items()))
    print(f"  vs 最小化JSON: {(1 - sizes['Relay 0'] / base):.1%} reduction")
