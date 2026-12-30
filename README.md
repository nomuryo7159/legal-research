# リーガルリサーチ自動化プロジェクト

Claude CodeまたはCodexのマルチエージェント機能を使って、法務相談を受け取り、事実整理、論点抽出、法源調査、リスク分析の4段階を順番に実行するリーガルリサーチシステムです。

---

## このプロジェクトでできること

法務担当者や事業部からの相談文を入力すると、以下の4つの専門エージェントが順番に動作し、構造化された法務分析レポートを `output/` フォルダに生成します。

| ステップ | エージェント     | 出力ファイル            | 内容                                     |
| -------- | ---------------- | ----------------------- | ---------------------------------------- |
| 1        | fact-structuring | `output/01_fact.md`     | 事実関係の整理（関係主体・行為・不明点） |
| 2        | issue-spotting   | `output/02_issues.md`   | 法的論点の網羅的な抽出                   |
| 3        | source-research  | `output/03_sources.md`  | 関連条文・判例・ガイドラインの調査       |
| 4        | legal-analysis   | `output/04_analysis.md` | 評価軸ごとのリスク分析・判定表           |

---

## 環境構築

このプロジェクトは **uv**（高速な Python パッケージマネージャー）を使用しています。Python 3.10 以上が必要です。

### 1. uv のインストール

**macOS / Linux**

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

**Windows（PowerShell）**

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

インストール後、ターミナル（またはPowerShell）を再起動して `uv --version` でバージョンが表示されれば完了です。

### 2. 依存パッケージのインストール

プロジェクトルート（`legal-research/`）で以下を実行します。

```bash
uv sync
```

`uv.lock` の内容をもとに仮想環境（`.venv/`）が自動作成され、依存パッケージ（`requests` 等）がインストールされます。

### 3. 法令・判例の検索サービスの接続

法源調査では、次の MCP サーバーを使います。設定はこのリポジトリに含まれていないため、利用者ごとに Claude Code または Codex へ登録してください。

| サーバー名 | 用途 | 提供形態 |
| ---------- | ---- | -------- |
| `labor-law` | 労働法令・通達、一般法令の条文 | npm パッケージ `labor-law-mcp` |
| `tax-law` | 税法令・通達・裁決事例 | npm パッケージ `tax-law-mcp` |
| `hourei` | 法令本文の補助的な取得 | npm パッケージ `hourei-mcp-server` |
| Legal Leap（Codex では `seishorei`） | 裁判例の書誌、告示・ガイドライン | 外部サービス（アカウントが必要。無料枠には回数の上限があります） |

- npm パッケージは `npx -y <パッケージ名>` で起動するため、Node.js が必要です。エージェント定義がサーバー名を参照するので、表の名前で登録してください。
- Claude Code では、Legal Leap を claude.ai のコネクタとして接続します。`.claude/agents/source-research.md` の `tools` には、作成者の環境のコネクタ ID（`mcp__671f7d88-…`）が書かれています。自分の環境のツール名と違う場合は書き換えてください。
- Legal Leap がなくても、公式サイトの Web 検索で調査できます。
- API キーなどの認証情報は、リポジトリに書き込まないでください。

### 4. 動作確認

```bash
uv run python main.py
# => Hello from legal-reserach!
```

上記が表示されれば環境構築は完了です。
Claude CodeとCodexは、このプロジェクトにある指示、スキル、サブエージェント定義をそれぞれ読み取ってリサーチを実行します。

---

## Claude Codeからの操作

### 1. 拡張機能のインストール

VS Code のマーケットプレイスで **Claude Code** を検索してインストールします。

```
拡張機能 ID: anthropic.claude-code
```

インストール後、VS Code を再起動するか、コマンドパレットから `Developer: Reload Window` を実行します。

- macOS：`Cmd+Shift+P`
- Windows：`Ctrl+Shift+P`

### 2. Claude Code パネルを開く

左サイドバーに Claude Code のアイコン（Anthropicロゴ）が表示されます。クリックしてパネルを開きます。

または、コマンドパレットから以下を選択します：

```
Claude Code: Open in Primary Editor
```

- macOS：`Cmd+Shift+P` → `Claude Code: Open in Primary Editor`
- Windows：`Ctrl+Shift+P` → `Claude Code: Open in Primary Editor`

これでエディタの中央にチャットパネルが表示されます。

### 3. リサーチ内容を入力する

チャットパネルに相談文を貼り付けて送信します。

**入力例：**

```
以下の件についてリーガルリサーチをお願いします。

【相談事項】
当社は取引先A社との間で、独占的な販売代理店契約を締結しています。
このたび、A社が当社の競合であるB社とも同様の代理店契約を締結しようとしていることが判明しました。
契約書には独占条項が含まれていますが、A社は「地域が異なるので問題ない」と主張しています。
当社としてどのような対応が可能か検討したいと思います。

【参照情報】
（あれば、関連資料の内容やURLを貼り付ける）
```

### 4. エージェントの実行と確認

Claude Code が4つのエージェントを順番に実行します。各エージェントの完了時に確認プロンプトが表示されるので、内容を確認して次のステップに進みます。

実行完了後、`output/` フォルダ内に分析レポートが生成されます。

## Codexからの操作

### 1. プロジェクトを開く

Codexでこのリポジトリをワークスペースとして開きます。
Codexは `AGENTS.md`、`.agents/skills/legal-research-flow/SKILL.md`、`.codex/agents/` 以下の定義を使用します。

### 2. リサーチ内容を入力する

Claude Codeと同じ形式で、相談事項と参照情報を入力します。
たとえば、次のように依頼します。

```text
以下の相談事項についてリーガルリサーチをお願いします。

【相談事項】
（相談文を記載）

【参照情報】
（資料の内容、ファイル、URLなどを記載）
```

Codexは4つのサブエージェントを順番に実行します。
各工程の完了後に内容を確認し、次の工程へ進むよう指示してください。
実行完了後、`output/` フォルダ内に分析レポートが生成されます。

---

## 出力ファイルの読み方

### output/01_fact.md：事実整理

相談文から事実のみを抽出・整理したメモです。関係主体、行為の内容、相談者の主観評価、不明点が分離されており、「何がわかっていて何が足りないか」を把握できます。

### output/02_issues.md：論点抽出

以下の6つの評価軸から法的論点を網羅的に洗い出したリストです：

- 契約違反の可能性
- 優越的地位の濫用
- 消費者保護
- 商慣習との適合性
- ガバナンス・コンプライアンス
- 業法上の適合性

### output/03_sources.md：法源調査

各論点に関連する条文・判例・ガイドライン・行政資料の調査結果です。法源ごとに出典URL・確認日・確認状況（原文確認済み／二次資料のみ／未確認）が記載されます。判例・告示・ガイドラインは、Legal Leapと、裁判所・所管官庁の公式サイトのWeb検索で確認します。Legal Leapが使えない場合はWeb検索だけで調べます。検索語は外部サービスに送信されるため、案件の固有情報は使わない指示にしています。

### output/04_analysis.md：リスク分析

法源と事実を照合した評価軸ごとのリスク判定表です。リスク程度（高・中・低）、根拠とした法源の確認状況、判断理由が記載されています。原文を確認できていない法源に基づく判定には「暫定」と付きます。

---

## プロジェクト構成

```
legal-research/
├── CLAUDE.md                  # Claude Codeへの動作指示
├── AGENTS.md                  # Codexへの動作指示
├── README.md                  # このファイル
├── .claude/
│   ├── skills/
│   │   ├── legal-research-flow/
│   │   │   └── SKILL.md       # Claude Code用の調査フロー
│   │   └── wiki-feedback/
│   │       └── SKILL.md       # 匿名化してwikiに残す手順
│   └── agents/
│       ├── fact-structuring.md   # 事実整理エージェントの定義
│       ├── issue-spotting.md     # 論点抽出エージェントの定義
│       ├── source-research.md    # 法源調査エージェントの定義
│       └── legal-analysis.md     # リスク分析エージェントの定義
├── .agents/
│   └── skills/
│       ├── legal-research-flow/
│       │   └── SKILL.md       # Codex用の調査フロー
│       └── wiki-feedback/
│           └── SKILL.md       # 匿名化してwikiに残す手順（Codex用）
├── .codex/
│   └── agents/
│       ├── fact-structuring.toml
│       ├── issue-spotting.toml
│       ├── source-research.toml
│       └── legal-analysis.toml
├── scripts/
│   └── check_wiki_leaks.py    # wiki用の下書きに固有情報が残っていないかの点検
└── output/                    # 生成されるレポート（実行ごとに上書き）
    ├── 01_fact.md
    ├── 02_issues.md
    ├── 03_sources.md
    └── 04_analysis.md
```

---

## 注意事項

- 新しいリサーチを開始すると、前回の `output/` フォルダは削除されます。wikiへの還流が済んでいない成果物が残っている場合や、還流の後に成果物が変わっている場合は、削除前に確認します
- 「wikiに残して」と依頼すると、再利用できる知見を匿名化した下書きを論点ごとに分けて（`output/05_wiki_notes/`）作り、承認後にObsidian wikiの `raw/` へ保存します
- 過去のレポートを保存したい場合は、実行前に `output/` フォルダを別の場所にコピーしてください
- 本システムの出力はリサーチ補助を目的としており、最終的な法的判断は必ず弁護士等の専門家に確認してください
