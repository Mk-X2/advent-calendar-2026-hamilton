# advent-calendar-2026-hamilton

[Apache Hamilton](https://hamilton.apache.org/) を使ったサンプルプロジェクト(Advent Calendar 2026)。

## セットアップ

[uv](https://docs.astral.sh/uv/) 0.13.13 以上が必要です。

```bash
uv sync --locked
```

## 実行

サンプルは 1 フォルダに 1 つで、どれも次の 2 ファイルでできています。

- `dataflow.py`: データフローの定義(ノードになる関数)
- `run.py`: Driver を組み立てて実行するスクリプト

```bash
uv run python -m advent_calendar_2026_hamilton.basic.run
```

```bash
uv run python -m advent_calendar_2026_hamilton.features.run
```

```bash
uv run python -m advent_calendar_2026_hamilton.decorators.run
```

```bash
uv run python -m advent_calendar_2026_hamilton.dynamic.run
```

```bash
uv run python -m advent_calendar_2026_hamilton.caching.run
```

```bash
uv run python -m advent_calendar_2026_hamilton.validation.run
```

| サンプル | 内容 |
| --- | --- |
| `basic` | 関数名がノード、引数名が依存になる、という基本 |
| `features` | pandas の列(Series)ごとに関数を書く特徴量作成 |
| `decorators` | `@check_output`(出力の検証)、`@parameterize`(ノードの量産)、`@config.when`(実装の切り替え) |
| `dynamic` | DAG を動的に構築する。`@resolve`(設定からノードを作る)、`Parallelizable` / `Collect`(実行時にデータに応じて枝を増やす) |
| `caching` | 入力もコードも前回と同じノードを実行せず、結果を再利用する(`with_cache`)。ファイルの読み書きは `@dataloader` / `@datasaver` |
| `validation` | [Pandera](https://pandera.readthedocs.io/) のスキーマで DataFrame / Series を検証する(`@check_output(schema=...)`) |
| `ui_tracking` | `features` のデータフローを Hamilton UI に送って可視化する(次節) |

### DAG を動的に構築する(`dynamic`)

DAG の形が決まるタイミングが違う 2 つの方法を、1 つのデータフローで使っています。

| 方法 | 形が決まる時 | 何で決まるか | 有効化 |
| --- | --- | --- | --- |
| `@resolve` | Driver の `build()` 時 | 設定(`with_config`) | 設定に `hamilton.enable_power_user_mode: True` |
| `Parallelizable` / `Collect` | `execute()` の実行中 | データの中身 | `enable_dynamic_execution(allow_experimental_mode=True)` |

- `@resolve` は、設定の `windows` から `@parameterize` を組み立てます。`windows=[2, 3, 5]` なら `rolling_mean_2`、`rolling_mean_3`、`rolling_mean_5` の 3 ノードができます。ノードは `build()` の時点で確定するので、`list_available_variables()` や可視化にもそのまま現れます。
- `Parallelizable[str]` を返す `store` が店舗名を `yield` すると、`Collect` で受ける `total_by_store` までの区間が店舗の数だけ実行されます。Driver は作り直さず、渡すデータを変えるだけで枝の数が変わります。

### 結果をキャッシュする(`caching`)

Hamilton は既定では、`execute()` のたびに必要なノードをすべて実行します。Driver に `with_cache()` を付けると、ノードのコードと入力データが前回と同じなら、保存済みの結果を使います。

サンプルは `sales` → `daily_total` → `taxed_total` → `report` の DAG を、条件を変えながら 5 回実行します。両端の `sales`(`@dataloader`)と `report`(`@datasaver`)は CSV の読み書き、間の 2 つは計算です。読み書きは毎回行い、計算は必要な時だけ行います。

| 実行 | 読み書き(`sales`、`report`) | 計算 |
| --- | --- | --- |
| 1 回目 | 実行 | `daily_total`、`taxed_total` |
| 同じ入力 | 実行 | なし |
| `tax_rate` を変更 | 実行 | `taxed_total` |
| `report.csv` を削除 | 実行 | なし |
| `sales.csv` を更新 | 実行 | `daily_total`、`taxed_total` |

- キャッシュはディスクに保存されるので、Driver を作り直しても引き継がれます。保存先の既定は `./.hamilton_cache` ですが、サンプルでは一時フォルダを使います。
- キャッシュはファイルの中身や有無を見ません。出力ファイルがあれば完了とみなす luigi とは違う点です。`@dataloader` / `@datasaver` も既定ではキャッシュの対象なので、`with_cache()` に `default_loader_behavior="recompute"` と `default_saver_behavior="recompute"` を渡して、毎回実行しています。

### Pandera でデータを検証する(`validation`)

`@check_output` の `schema` に [Pandera](https://pandera.readthedocs.io/) のスキーマを渡すと、ノードの出力を検証できます。違反があった時の動きは `importance` で決まります。

| ノード | 検証の対象 | `importance` | 違反があった時 |
| --- | --- | --- | --- |
| `raw_data` | DataFrame(列ごとの型、範囲、欠損) | `fail` | `DataValidationError` で実行を止める |
| `target` | Series | `warn` | 警告のログを出して続行する |

- `@check_output` を付けた関数は、検証前の値(`raw_data_raw`)、検証結果(`raw_data_pandera_schema_validator`)、検証後の値(`raw_data`)の 3 ノードになります。サンプルでは `overrides` で `raw_data_raw` を壊れたデータに差し替えて、検証が失敗する様子を見ています。

## Hamilton UI で DAG を可視化する

[Hamilton UI](https://hamilton.apache.org/concepts/ui/) を使うと、DAG の形、実行履歴、ノードごとの結果や所要時間をブラウザで確認できます。

1. UI を起動します(既定では `http://localhost:8241`、データは `~/.hamilton/db` の SQLite に保存されます)。

   ```bash
   uv run hamilton ui
   ```

2. ブラウザで任意のユーザー名を入力し、「New Project」でプロジェクトを作成します。一覧に表示される Project ID を控えます。

3. 別のターミナルで、Project ID とユーザー名を付けて `ui_tracking` サンプルを実行します。

   ```bash
   uv run python -m advent_calendar_2026_hamilton.ui_tracking.run --project-id 1 --username <ユーザー名>
   ```

   実行ログに出る URL(`.../dashboard/project/1/runs/<run id>`)を開くと実行結果が、サイドバーの「Dataflow」を開くと DAG が表示されます。

`ui_tracking/run.py` は `features/run.py` に `HamiltonTracker` を足しただけです。ほかのサンプルも、同じように adapter を 1 つ足せば UI に送れます。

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
├── basic/
│   ├── dataflow.py   # データフローの定義
│   └── run.py        # Driver を組み立てて実行する
├── features/
│   ├── dataflow.py
│   └── run.py
├── decorators/
│   ├── dataflow.py
│   └── run.py
├── dynamic/
│   ├── dataflow.py
│   └── run.py
├── caching/
│   ├── dataflow.py
│   └── run.py
├── validation/
│   ├── dataflow.py
│   └── run.py
└── ui_tracking/
    └── run.py        # features/dataflow.py を Hamilton UI 付きで実行する
tests/
├── test_basic.py
├── test_features.py
├── test_decorators.py
├── test_dynamic.py
├── test_caching.py
└── test_validation.py
```

`dataflow.py` には、ノードになる関数だけを置きます(Hamilton はモジュール内の公開関数をすべてノードとして扱うため)。Driver の組み立てや入力データの用意は `run.py` 側で行います。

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
