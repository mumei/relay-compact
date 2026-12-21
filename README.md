# Relay Compact

[日本語](README.ja.md)

An Agent Skill for short, readable task handoffs between AI agents. It adds a message format to the channel you already use. It does not require an MCP server, a runtime encoder, or a decoder.

## Quick start

Install or copy [the relay-compact skill directory](skills/relay-compact/) into the Agent Skills location supported by **both** agents. Use Relay 1 only after both agents agree they support it. Use the existing messaging channel and send one plain-text line, without a code fence.

```text
Q1|T42|review|PR DEMO-42|!post to GitHub|+report regressions and missing tests
R0|T42|d|Reviewed the diff. No regressions found; cancellation coverage is missing.
```

A Relay 1 request combines an ID, a task type, the task, and optional constraints. Task types are `find`, `explain`, `status`, `check`, `review`, `choose`, `plan`, `make`, and `do`. Constraints are independent: `!` marks a prohibition, `+` a requirement, and `?` a preference; additional prefixes express scope, output, deadline, cap, or a conditional rule. The transport and action permissions do not change. Drafting a message is not permission to send it.

See the [skill](skills/relay-compact/SKILL.md) for the wire rules and the [Relay 1 examples](skills/relay-compact/references/relay-1.md) for profiles and fallback. Relay 0 remains supported. Use plain language when the recipient does not support Relay or when it is shorter or clearer.

## Measurements and checks

In four illustrative Japanese requests, the message bodies totaled **113 tokens for concise Japanese, 120 for Relay 0, and 114 for Relay 1** with `o200k_base`. This excludes skill loading, tool calls and follow-up questions. Relay is designed to reduce repeated wording, not to guarantee lower costs for every request. Savings on repeated long handoffs and live Orca exchanges have not been verified.

The Python utilities test and benchmark **Relay 0 only**; they are not part of normal skill operation. From `skills/relay-compact/scripts`, run `python3 -m unittest -v`.
