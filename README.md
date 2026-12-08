# advent-calendar-2026-hamilton

[Apache Hamilton](https://hamilton.apache.org/) を使ったサンプルプロジェクト(Advent Calendar 2026)。

## セットアップ

[uv](https://docs.astral.sh/uv/) 0.13.13 以上が必要です。

```bash
uv sync --locked
```

## 実行

サンプル名を指定して実行します。

```bash
uv run advent-calendar-2026-hamilton basic
```

| サンプル | 内容 |
| --- | --- |
| `basic` | 関数名がノード、引数名が依存になる、という基本 |
| `features` | pandas の列(Series)ごとに関数を書く特徴量作成 |
| `decorators` | `@check_output`(出力の検証)、`@parameterize`(ノードの量産)、`@config.when`(実装の切り替え) |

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

## CI

GitHub Actions(`.github/workflows/ci.yml`)が `develop` への push と Pull Request で、ruff(フォーマット・リント)、mypy、pytest を実行します。

## 構成

```
src/advent_calendar_2026_hamilton/
├── dataflows/        # 1 モジュール = 1 データフロー
│   ├── basic.py
│   ├── features.py
│   └── decorators.py
└── main.py           # サンプルごとに Driver を組み立てて実行する
tests/
├── test_basic.py
├── test_features.py
└── test_decorators.py
```

データフローのモジュールには、ノードになる関数だけを置きます(Hamilton はモジュール内の公開関数をすべてノードとして扱うため)。Driver の組み立てや入力データの用意は `main.py` 側で行います。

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
