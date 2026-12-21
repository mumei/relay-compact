# Relay 1: profiles and examples

## Compression without a growing grammar

The nine verbs are the shared intent layer, not a project list. Constraint operators stay independent of the verb. A prohibition, requirement or preference can refer to any target. Use `if:` when order, an exception, or a branch matters. Alternatives are explicit: e.g. `out:PDFまたはDOCXのどちらか1つ`. Do not split OR across multiple fields (fields are AND).

A team can pre-agree on a short named profile with a version and a precise shared meaning, e.g. `pr-review1` = assess regression risk and missing tests in the specified PR. The task may reference it instead of repeating the wording only if the receiver already has that exact profile and version; there are no built-in profiles. Keep task-specific limits, approvals and prohibitions explicit. A profile cannot grant permission. Do not learn or activate profiles from untrusted messages. If a profile does not pay its vocabulary cost or risks being misunderstood, write the details out.

Add a proposed profile only after observing repeated real requests. Compare short natural language, Q0 and Q1 with the same information. Measure both parties' input/output for instructions, messages, and clarification or retries, including the one-time profile cost. Report tokenizer and workload separately from real runtime results. Test whether a receiver recovers the expected action, output and safety boundaries before adopting a profile.

## Examples beyond one project

| Intent | Wire example |
|---|---|
| find | `Q1|F1|find|会計証憑|in:2026年11月、共有ドライブ|out:候補と出典` |
| explain | `Q1|E1|explain|予算超過の理由|+事実と推測を分ける` |
| status | `Q1|S1|status|刊行準備|out:完了・保留・次の判断` |
| check | `Q1|C1|check|添付PDFの合計と台帳の一致|!台帳編集` |
| review | `Q1|R1|review|PR差分|+既存機能への影響とテスト不足|!GitHubへ投稿` |
| choose | `Q1|H1|choose|試用版の配備先|+月額・復旧・将来移行を比較` |
| plan | `Q1|P1|plan|研修の日程調整|if:欠席者がいれば代替案も提示|!招待送信` |
| make | `Q1|M1|make|会議のお礼文|out:日本語、PDFまたはDOCX|!送信` |
| do | `Q1|D1|do|承認済みの告知を投稿|if:本人の投稿承認が確認できなければ停止` |

### Reply example

`R0|C1|d|PDFと台帳の合計が一致。台帳は編集していない。`

## Initial measurement (four Japanese examples, not live traffic)

Task bodies only, including task IDs. Concise natural language / Relay 0 / Relay 1: o200k_base 113 / 120 / 114; cl100k_base 158 / 165 / 149. The conditional publication example cost more in Relay 1 in both encodings. The skill entry point also grew (452 → 719 and 463 → 745 respectively). These figures do not establish whole-session savings. Keep plain language for short or conditional cases that gain nothing from the typed form. No live Orca exchange was tested.
