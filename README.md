# advent-calendar-2026-hamilton

[Apache Hamilton](https://hamilton.apache.org/) を使ったサンプルプロジェクト(Advent Calendar 2026)。

## セットアップ

[uv](https://docs.astral.sh/uv/) 0.13.13 以上が必要です。

```bash
uv sync --locked
```

## 実行

サンプルは 1 フォルダに 1 つで、基本は次の 2 ファイルでできています。

- `dataflow.py`: データフローの定義(ノードになる関数)
- `run.py`: Driver を組み立てて実行するスクリプト

```bash
uv run python -m basic.run
```

```bash
uv run python -m features.run
```

```bash
uv run python -m validation.run
```

```bash
uv run python -m parameterize.run
```

```bash
uv run python -m config_when.run
```

```bash
uv run python -m dynamic.run
```

```bash
uv run python -m caching.run
```

```bash
uv run python -m with_luigi.run
```

| サンプル | 内容 |
| --- | --- |
| `basic` | 関数名がノード、引数名が依存になる、という基本 |
| `features` | pandas の列(Series)ごとに関数を書く特徴量作成 |
| `validation` | `@check_output` で出力を検証する。pandera のスキーマも使う |
| `parameterize` | `@parameterize` で 1 つの関数から複数のノードを作る |
| `config_when` | `@config.when` で設定に応じて実装を切り替える |
| `dynamic` | DAG を動的に構築する。`@resolve`(設定からノードを作る)、`Parallelizable` / `Collect`(実行時にデータに応じて枝を増やす) |
| `caching` | 入力もコードも前回と同じノードを実行せず、結果を再利用する(`with_cache`)。ファイルの読み書きは `@dataloader` / `@datasaver` |
| `with_luigi` | Luigi と併用する。タスクの分割と出力ファイルの管理は Luigi、タスクの中の計算は Hamilton |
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

### Luigi と併用する(`with_luigi`)

解答データから回答が速すぎるユーザーを除き(`CleanAnswers`)、問題ごとに集計する(`QuestionStats`)パイプラインです。このサンプルだけ、データフローが 2 つあります。

- `tasks.py`: Luigi のタスク。基底クラス `HamiltonTask` が、Driver の実行と CSV への保存を引き受けます。
- `cleaning.py`、`scoring.py`: 各タスクの中身になる Hamilton のデータフロー。

出力先は `task_namespace` ごとのフォルダに揃います。出力ファイルが残っているタスクは実行されないので、`question_stats.csv` だけを消すと `QuestionStats` だけが実行されます。`mean_seconds` という関数は両方のデータフローにありますが、Driver がタスクごとに別なので衝突しません。

Hamilton の DAG は、タスクごとに Luigi を動かさずに描けます(Graphviz が必要です)。

```bash
uv run hamilton view --output scoring.png src/with_luigi/scoring.py
```

## Hamilton UI で DAG を可視化する

[Hamilton UI](https://hamilton.apache.org/concepts/ui/) を使うと、DAG の形、実行履歴、ノードごとの結果や所要時間をブラウザで確認できます。

1. UI を起動します(既定では `http://localhost:8241`、データは `~/.hamilton/db` の SQLite に保存されます)。

   ```bash
   uv run hamilton ui
   ```

2. ブラウザで任意のユーザー名を入力し、「New Project」でプロジェクトを作成します。一覧に表示される Project ID を控えます。

3. 別のターミナルで、Project ID とユーザー名を付けて `ui_tracking` サンプルを実行します。

   ```bash
   uv run python -m ui_tracking.run --project-id 1 --username <ユーザー名>
   ```

   実行ログに出る URL(`.../dashboard/project/1/runs/<run id>`)を開くと実行結果が、サイドバーの「Dataflow」を開くと DAG が表示されます。

   `basic` のデータフローを送る場合は、次を実行します。

   ```bash
   uv run python -m basic.run_ui --project-id 1 --username <ユーザー名>
   ```

`ui_tracking/run.py` は `features/run.py` に、`basic/run_ui.py` は `basic/run.py` に `HamiltonTracker` を足しただけです。ほかのサンプルも、同じように adapter を 1 つ足せば UI に送れます。

## Graphviz で DAG を画像にする

UI を起動しなくても、Driver から DAG を画像に書き出せます。[Graphviz](https://graphviz.org/download/) 本体(`dot` コマンド)は別途インストールが必要です。

```bash
brew install graphviz
```

```bash
uv run python -m basic.visualize
```

- `images/basic_all.png`: DAG 全体(`display_all_functions()`)
- `images/basic_total.png`: `total` を求めるときに実行されるノードだけ(`visualize_execution()`)

どちらも DAG を組み立てるだけで、関数は実行しません。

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
src/
├── basic/
│   ├── dataflow.py   # データフローの定義
│   ├── run.py        # Driver を組み立てて実行する
│   ├── run_ui.py     # run.py と同じ実行を Hamilton UI 付きで行う
│   └── visualize.py  # DAG を Graphviz で画像にする
├── features/
│   ├── dataflow.py
│   └── run.py
├── validation/
│   ├── dataflow.py
│   └── run.py
├── parameterize/
│   ├── dataflow.py
│   └── run.py
├── config_when/
│   ├── dataflow.py
│   └── run.py
├── dynamic/
│   ├── dataflow.py
│   └── run.py
├── caching/
│   ├── dataflow.py
│   └── run.py
├── with_luigi/
│   ├── cleaning.py   # CleanAnswers の中身になるデータフロー
│   ├── scoring.py    # QuestionStats の中身になるデータフロー
│   ├── tasks.py      # Luigi のタスク定義
│   └── run.py
└── ui_tracking/
    └── run.py        # features/dataflow.py を Hamilton UI 付きで実行する
tests/
├── test_basic.py
├── test_features.py
├── test_validation.py
├── test_parameterize.py
├── test_config_when.py
├── test_dynamic.py
├── test_caching.py
└── test_with_luigi.py
```

`dataflow.py` には、ノードになる関数だけを置きます(Hamilton はモジュール内の公開関数をすべてノードとして扱うため)。Driver の組み立てや入力データの用意は `run.py` 側で行います。

サンプルを追加するときは、`pyproject.toml` の `[tool.uv.build-backend]` の `module-name` にもフォルダ名を足します。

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
