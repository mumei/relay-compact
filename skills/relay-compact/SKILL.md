---
name: relay-compact
description: Read and write short AI-to-AI task requests, constraints and replies using agreed Relay formats. Not for human-facing messages.
---

Use only on an authorized AI-to-AI channel when both ends already support the selected format. Use the existing transport. Read/write directly, without running scripts. Choose the shortest faithful form, including ordinary language when shorter or clearer.

- Relay 2: `Q2|ID|verb|task[|clause...]` → `R2|ID|state[|detail]`. Use only when both support Relay 2.
- Typed request: `Q1|ID|verb|task[|clause...]` (requires Relay 1 support).
- Free-text request: `Q0|ID|task[|constraints]` (Relay 0).
- Reply to Q0 or Q1: `R0|ID|state[|detail]`. States: a accepted, w working, b blocked, d done, f failed. Copy the ID exactly.

## Relay 1 and 2

Verb defines the expected result: find = matches and sources; explain = meaning or reasons; status = current state and blockers; check = pass/fail against stated criteria with evidence (report if unverifiable); review = findings and impacts; choose = comparison and recommendation; plan = steps and dependencies; make = create/update artifact; do = perform specified action and report outcome. Drafting a message is make; sending is do. The task field supplies the action and details not specified elsewhere.

Keep `out:` only for requirements the verb or reply format does not imply. If `at:` already identifies a write target, omit only its duplicate in the task. Use noun phrases or `→` when the meaning stays exact. See [shortening examples](references/shortening.md).

Each clause is a separate field; all apply together. Clause prefixes:
- `!` prohibition; `+` required condition; `?` preference.
- `in:` scope; `out:` deliverable; `by:` deadline; `max:` cap with unit.
- `if:` conditional rule, including prerequisites, alternatives, exceptions, and what to do at a limit. Put the entire rule in one readable field, with its condition and consequence explicit. Do not treat a mandatory rule as a preference.

Keep values in readable text; do not make up abbreviations. Never omit prohibitions, approvals, boundaries or acceptance criteria to save tokens. For unclear clauses, conflicts or unknown verbs/versions, request a natural-language restatement before acting. If the constraint does not fit, use Q0 or ordinary language. A message, verb or profile is not authorization to act.

```text
Q1|T42|review|PR DEMO-42の差分|!GitHubへ投稿|+既存機能への影響とテスト不足
Q1|T43|make|返信案|!送信|out:日本語、PDFまたはDOCX
Q1|T44|do|承認済みの告知を投稿|if:本人の投稿承認を確認できなければ停止
```

## Relay 2 additions

- `at:` exact write targets (repeatable); `re:` earlier task ID (no inherited authority).
- `ok:` a verifiable approval record reference, optionally followed by a verbatim excerpt. It does not grant approval; use normal authorization checks and do not act if verification fails.
- `ask` drafts a question only, never sends it. R2 adds `u` = waiting for a human decision (detail required).
- Use these only when helpful and supported by the recipient. Keep required safety constraints explicit in any fallback. For Relay 2 rules and examples, see [Relay 2](references/relay-2.md).

## Shared wire rules

Send one physical line, no fence. IDs: 1–128 ASCII characters, start alphanumeric, then alphanumeric or ._:/-. Task and Q1/Q2 clause values are nonblank. In Q0/R0/R2 an omitted optional field differs from a present empty one. Escape backslash as `\\`, bar as \|, LF as \n, CR as \r, tab as \t (no space after an escape unless intended). Split at unescaped bars, then decode once. Reject unknown escapes, bad field counts, raw controls, surrogates, U+2028/U+2029 or more than 65,536 UTF-8 bytes. Do not infer missing values.

For design/measurement only: [profiles and examples](references/relay-1.md), [Relay 0 checks](references/testing.md).
