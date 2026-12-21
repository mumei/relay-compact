# Relay Compact

[English](README.md)

AIエージェント同士の依頼と返信を短く伝えるスキルです。今使っているメッセージ経路はそのまま。MCPサーバーの追加や、やり取りのたびに変換スクリプトを動かす必要はありません。

## インストール

### 推奨：skillsコマンド

Relay Compactを使うプロジェクトのルートで、次のコマンドを実行します。

```sh
npx skills add mumei/relay-compact --skill relay-compact -a codex claude-code
```

現在のプロジェクトのCodexとClaude Codeに追加されます。全プロジェクトで使うなら末尾に `-g` を追加し、片方だけなら `-a codex` または `-a claude-code` にします。[skills CLIの動作要件とオプション](https://github.com/vercel-labs/skills#quick-start)も参照してください。追加後は、Codexで `$relay-compact`、Claude Codeで `/relay-compact` を呼び出します。

### 代替：手動インストール

Gitが入ったmacOSまたはLinuxのターミナルで、まずリポジトリを取得します。CodexとClaude Codeの両方に入れる場合も、取得は1回だけで構いません。

```sh
relay_src="$(mktemp -d)"
git clone --depth 1 https://github.com/mumei/relay-compact.git "$relay_src/repo"
```

下のコマンドは、現在のユーザーの全プロジェクトで使う場合の手順です。特定のプロジェクトだけで使う場合は、そのプロジェクトのルートで実行し、1行目のパスを表の「プロジェクト限定」に置き換えてください。

| Agent | 全プロジェクト | プロジェクト限定 | 呼び出し |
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

同じ名前のフォルダがあれば、上書きせずに止まります。すでに導入済みの場合は、既存の内容を確認してから更新してください。置いたフォルダの直下に `SKILL.md` があれば配置は完了です。スキルが表示されない場合は、新しいセッションを開いてください。Codex CLIでは `/skills` または `$relay-compact`、Claude Codeでは `/relay-compact` で呼び出せます。Relayでやり取りするには、送る側と受け取る側の両方に追加してください。

公式ガイド：[Codexのスキル](https://learn.chatgpt.com/docs/build-skills)・[Claude Codeのスキル](https://code.claude.com/docs/en/skills)。

## 使い方

双方がRelay 1に対応していることを確認してから、既存のメッセージ経路で1行のテキストとして送ります。コードブロックは付けません。

```text
Q1|T42|review|PR DEMO-42|!GitHubへ投稿|+既存機能への影響とテスト不足を報告
R0|T42|d|既存機能への影響は見つからず。キャンセル時のテストが不足。
```

依頼は「ID・依頼の種類・作業内容・制約」で構成します。依頼の種類は、検索、説明、状況確認、検証、レビュー、比較・選定、計画、作成・修正、実行の9種類。制約は依頼の種類に依存しません。`!` は禁止、`+` は必須、`?` は希望。対象範囲、成果物、期限、上限、条件付きルールも指定できます。下書きの作成と送信は別の操作です。書式を使っても権限は増えません。

詳しくは[スキルの仕様](skills/relay-compact/SKILL.md)と[Relay 1の例](skills/relay-compact/references/relay-1.md)を参照してください。旧書式のRelay 0も使えます。相手が未対応の場合や、自然文の方が短く明確な場合は自然文で送ります。

### Relay 2

双方がRelay 2に対応している場合は `Q2` と `R2` を使えます。書き込み先（`at:`）、元の依頼（`re:`）、承認記録の参照（`ok:`）、質問の下書き（`ask`）、人の判断待ち（`u`）を必要に応じて指定できます。承認の参照や引用だけで実行が許可されるわけではありません。[Relay 2の仕様と例](skills/relay-compact/references/relay-2.md)。

制約を残したまま依頼を短くする方法は、[短文化のルールと例](skills/relay-compact/references/shortening.md)を参照してください。

## 計測と検証

日本語の依頼4例を `o200k_base` で測ると、本文の合計は **簡潔な自然文113、Relay 0は120、Relay 1は114トークン**でした。スキルの読み込み、ツール呼び出し、聞き返しは含みません。繰り返しの多い指示を短くする設計ですが、すべての依頼で安くなるわけではありません。長い依頼の反復やOrcaでの実通信は未検証です。

Pythonの補助ツールはRelay 0とRelay 2の書式を検証します。ベンチマークの対象はRelay 0のみです。通常のやり取りでは使いません。テストは `skills/relay-compact/scripts` で `python3 -m unittest -v` を実行します。
