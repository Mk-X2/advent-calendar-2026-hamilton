# advent-calendar-2026-hamilton

[Apache Hamilton](https://hamilton.apache.org/) を使ったサンプルプロジェクト(Advent Calendar 2026)。

## セットアップ

[uv](https://docs.astral.sh/uv/) 0.13.13 以上が必要です。

```bash
uv sync --locked
```

## 実行

```bash
uv run advent-calendar-2026-hamilton
```

## テスト

```bash
uv run pytest
```

## フォーマット・リント・型チェック

```bash
uv run ruff format .
```

```bash
uv run ruff check --fix .
```

型チェック:

```bash
uv run mypy
```

VS Code では推奨拡張機能(Ruff)を入れると、保存時に自動でフォーマットと import の整理が行われます(`.vscode/settings.json`)。

## CI

GitHub Actions(`.github/workflows/ci.yml`)が `develop` への push と Pull Request で、ruff(フォーマット・リント)、mypy、pytest を実行します。

## 構成

```
src/advent_calendar_2026_hamilton/
├── __init__.py
├── dataflow.py   # Hamilton のデータフロー(ノード)定義
└── main.py       # Driver を組み立てて実行するエントリポイント
tests/
└── test_dataflow.py
```

## サプライチェーン攻撃対策

`pyproject.toml` の `[tool.uv]` で次を設定しています。

| 設定 | 目的 |
| --- | --- |
| `exclude-newer = "7 days"` | 公開から 7 日未満のリリースを使わない(クールダウン) |
| `no-build = true` | sdist のビルドを禁止し、インストール時の任意コード実行を避ける |
| `index-strategy = "first-index"` + PyPI を `default` に固定 | dependency confusion 対策 |
| `required-version` | 上記設定を解釈できる uv を強制 |

運用ルール:

- `uv.lock` は必ずコミットする(全パッケージの sha256 ハッシュが記録される)。
- インストールは `uv sync --locked` を使う。`uv.lock` が `pyproject.toml` とずれていたら失敗し、暗黙の再解決を防げる。
- 依存の更新は `uv lock --upgrade-package <name>` で明示的に行い、`uv.lock` の差分をレビューする。
- クールダウンを待てない緊急のセキュリティ修正は、`exclude-newer-package = { <name> = "<日時>" }` で対象パッケージだけ緩める。
