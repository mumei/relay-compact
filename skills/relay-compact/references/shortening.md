# Shortest faithful form

These are writing rules, not wire-format changes.

| Remove | Keep |
| --- | --- |
| `out:` text that repeats the verb or reply format | Extra requirements such as language, file type, or acceptance criteria |
| Task wording that only repeats the write target in `at:` (Relay 2) | The action, the item being changed, and any read target or distinction needed to identify it |
| Sentence framing that adds no meaning | Explicit conditions and consequences; use `→` to connect them |

For a rewrite, compare the action, targets, prohibitions, conditions, and approval references against the original. Keep enough text to make the instruction unambiguous without guessing or inventing abbreviations. `at:` sets a boundary; it does not authorize writes. `ok:` still requires independent verification.

## Examples

**A. Remove only redundant output instructions.** The `do` verb already asks for an outcome, and Q2 already calls for R2. The language is still required.

```text
Q2|DEMO-A|do|Rename draft to wip|at:DEMO-7 labels|out:Report the outcome in R2, in Japanese
Q2|DEMO-A|do|Rename draft to wip|at:DEMO-7 labels|out:Japanese
```

**B. Remove a repeated write path.** Keep the distinct source, the write boundary, and the publication prohibition.

```text
Q2|DEMO-B|make|Write a release note draft based on changes.md and save it to docs/release-draft.md|at:docs/release-draft.md|!publish
Q2|DEMO-B|make|Release note draft from changes.md|at:docs/release-draft.md|!publish
```

**C. Shorten phrasing, not the decision.** The question, stop condition, required output on mismatch, and prohibition all remain.

```text
Q2|DEMO-C|check|Please check whether the invoice totals match the ledger|if:If the totals differ, stop and list all mismatched lines|!edit ledger
Q2|DEMO-C|check|Invoice totals match ledger?|if:totals differ → stop and list all mismatched lines|!edit ledger
```
