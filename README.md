# Repo Digest Audit

Prevent AI from hallucinating when reading repositories. Treat the repo as the source of truth, limit summaries, wikis, RAG, and notebooks to search and ideation, and use commit-pinned digests with adversarial tests for critical checks.

AIにリポジトリを読ませるとき、要約や検索結果の欠落から作り話をさせないためのスキルです。

リポジトリを正本とし、要約メモ、Wiki、RAG、Notebookなどの派生ビューは
検索や論点出しに限定します。重要な照合では、必要な原本をコミット固定ダイジェストとして渡し、
根拠がなければ「根拠不足」と明示させます。

派生ビューは便利ですが、例外条件が落ちると、LLMが不足分を補完して
存在しないファイル名・数値・仕様を作ることがあります。

このスキルでは、次の運用を扱います。

- リポジトリを唯一の正本にする
- 要約メモ、Wiki、RAG、Notebookなどは派生ビューとして用途を限定する
- 重要な照合では、必要な原本をパス付きで連結したコミット固定ダイジェストを使う
- 根拠がなければ「根拠不足」と明示させる
- 反証テストで、誤前提・例外条件・未確定事項・版の境界を確認する
- 入力SHA、ファイル一覧、判定基準、モデル、合否を監査記録に残す

## 使い方

`SKILL.md` をエージェント向けスキルとして読み込ませてください。

ダイジェスト生成スクリプトは単体でも使えます。

```bash
python3 scripts/build_digest.py \
  --repository owner/repo \
  --commit <full-commit-sha> \
  --out digest-<short-sha>.md \
  --manifest manifest-<short-sha>.json \
  README.md=path/to/README.md \
  docs/spec.md=path/to/docs/spec.md
```

スクリプトは、秘密情報らしいパターンを検出したら生成を止めます。
ただし検出は完全ではないため、投入前にファイル一覧と内容範囲を確認してください。

## 含まないもの

別AIへ改善案を出させて承認まで回すレビューループは含みません。
それはこのスキルを作って検証するための進め方であり、スキル本体とは分けて扱います。

## ライセンス

MIT License
