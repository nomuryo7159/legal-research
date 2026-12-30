# legal-research

法務相談事項のリーガルリサーチを行うプロジェクト。

- リサーチ依頼（相談文＋参照資料）を受けたら **`legal-research-flow` スキル**を使う
  （4段階のサブエージェント委任パイプライン。手順はスキル側に記載）。
- サブエージェント定義: `.claude/agents/`（fact-structuring / issue-spotting /
  source-research / legal-analysis）
- 調査結果を匿名化して Obsidian wiki に残すときは **`wiki-feedback` スキル**を使う
  （ユーザーの承認なしに wiki へ保存しない）。
- 成果物の出力先: `output/`（ルート直下に置かない）
