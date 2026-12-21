# Relay Compact

[日本語](README.ja.md)

An Agent Skill for short, readable task handoffs between AI agents. It adds a message format to the channel you already use. It does not require an MCP server, a runtime encoder, or a decoder.

## Installation

### Recommended: skills CLI

From the root of the project where you want to use Relay Compact, run:

```sh
npx skills add mumei/relay-compact --skill relay-compact -a codex claude-code
```

This installs for Codex and Claude Code in the current project. Add `-g` to make it available across your projects, or specify only `-a codex` or `-a claude-code` to install for one agent. See the [skills CLI requirements and options](https://github.com/vercel-labs/skills#quick-start). After installation, use `$relay-compact` in Codex or `/relay-compact` in Claude Code.

### Alternative: manual installation

Run these commands in a macOS or Linux terminal with Git installed. Clone the repository once:

```sh
relay_src="$(mktemp -d)"
git clone --depth 1 https://github.com/mumei/relay-compact.git "$relay_src/repo"
```

Choose an installation scope. The commands below install for the current user. To install for a single project, run the matching block from that project's root and replace the first line with the project path in the table.

| Agent | Current user | One project | Invocation |
| --- | --- | --- | --- |
| Codex | `$HOME/.agents/skills/relay-compact` | `.agents/skills/relay-compact` | `$relay-compact` |
| Claude Code | `$HOME/.claude/skills/relay-compact` | `.claude/skills/relay-compact` | `/relay-compact` |

**Codex**

```sh
relay_dest="$HOME/.agents/skills/relay-compact"
mkdir -p "$(dirname "$relay_dest")" &&
mkdir "$relay_dest" &&
cp -R "$relay_src/repo/skills/relay-compact/." "$relay_dest/"
```

**Claude Code**

```sh
relay_dest="$HOME/.claude/skills/relay-compact"
mkdir -p "$(dirname "$relay_dest")" &&
mkdir "$relay_dest" &&
cp -R "$relay_src/repo/skills/relay-compact/." "$relay_dest/"
```

The commands stop rather than overwrite an existing installation. If the directory already exists, review it before replacing or updating it. The installed folder must contain `SKILL.md` directly. Start a new session if the skill does not appear. In Codex CLI, use `/skills` or type `$relay-compact`; in Claude Code, type `/relay-compact`. Install on both agents before exchanging Relay messages.

See [Codex skills](https://learn.chatgpt.com/docs/build-skills) and [Claude Code skills](https://code.claude.com/docs/en/skills).

## Quick start

Use Relay 1 only after both agents agree they support it. Send one plain-text line over the existing messaging channel, without a code fence.

```text
Q1|T42|review|PR DEMO-42|!post to GitHub|+report regressions and missing tests
R0|T42|d|Reviewed the diff. No regressions found; cancellation coverage is missing.
```

A Relay 1 request combines an ID, a task type, the task, and optional constraints. Task types are `find`, `explain`, `status`, `check`, `review`, `choose`, `plan`, `make`, and `do`. Constraints are independent: `!` marks a prohibition, `+` a requirement, and `?` a preference; additional prefixes express scope, output, deadline, cap, or a conditional rule. The transport and action permissions do not change. Drafting a message is not permission to send it.

See the [skill](skills/relay-compact/SKILL.md) for the wire rules and the [Relay 1 examples](skills/relay-compact/references/relay-1.md) for profiles and fallback. Relay 0 remains supported. Use plain language when the recipient does not support Relay or when it is shorter or clearer.

### Relay 2

When both agents support Relay 2, use `Q2` and `R2`. They add explicit write targets (`at:`), earlier-task links (`re:`), approval record references (`ok:`), a draft-question verb (`ask`), and a human-decision wait state (`u`). Use each only where it helps; a reference or quoted approval never grants permission. [Relay 2 specification and examples](skills/relay-compact/references/relay-2.md).

For shorter requests without dropping constraints, see the [shortening rules and examples](skills/relay-compact/references/shortening.md).

## Measurements and checks

In four illustrative Japanese requests, the message bodies totaled **113 tokens for concise Japanese, 120 for Relay 0, and 114 for Relay 1** with `o200k_base`. This excludes skill loading, tool calls and follow-up questions. Relay is designed to reduce repeated wording, not to guarantee lower costs for every request. Savings on repeated long handoffs and live Orca exchanges have not been verified.

The optional Python tools validate Relay 0 and Relay 2 syntax; the benchmark still covers Relay 0 only. They are not used in normal skill operation. From `skills/relay-compact/scripts`, run `python3 -m unittest -v`.
