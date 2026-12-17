# LuigiユーザーがApache Hamiltonを使ってみた

## はじめに
データパイプラインを書くとき、私はこれまでLuigiを使ってきました。中間生成物がファイルとして残るのは便利なのですが、タスク同士の配線や、テストのたびに入出力ファイルを差し替える作業がつらいと感じることもありました。そこで気になったのがApache Hamiltonです。Pythonの関数を書くだけで関数名と引数名から依存関係を組み立ててくれます。

この記事では、Apache Hamiltonの基本的な使い方を紹介し、実際に使ってみて嬉しかったところと気になったところをLuigiとも比べながらまとめます。Pythonでデータ処理を書いていてパイプラインツールに興味がある方向けの記事です。公式の方がチュートリアルは丁寧で正確だと思うので、この記事では私が使ってみた感想を中心に書いていきます。

## Apache Hamiltonとは
[Apache Hamilton](https://hamilton.apache.org/)は、Pythonの普通の関数でデータフローを書くためのライブラリです。現在はApache Incubatorで育成中のプロジェクトです。

一番の特徴は、関数の定義がそのまま依存関係の定義になることです。

```python
# basic/dataflow.py
def doubled(value: int) -> int:
    """入力 value を 2 倍にする。"""
    return value * 2


def squared(value: int) -> int:
    """入力 value を 2 乗する。"""
    return value**2


def total(doubled: int, squared: int) -> int:
    """doubled と squared の合計。"""
    return doubled + squared


def cubed(value: int) -> int:
    """入力 value を 3 乗する。"""
    return value**3
```

`total`の引数名が`doubled`と`squared`なので、Hamiltonは「`total`は`doubled`と`squared`の結果を使う」と判断し、自動でDAG（有向非巡回グラフ）を組み立てます。組み立てと実行を担当するのがDriverで欲しい結果の名前を渡すとそれに必要な関数だけを実行してくれます。


なお、HamiltonはAirflowのようなオーケストレーターではありません。スケジュール実行や計算環境の用意は守備範囲外で、必要ならAirflowなどのタスクの中からHamiltonを呼び出して組み合わせます（[公式の比較](https://hamilton.apache.org/get-started/why-hamilton/)）。

## 動かしてみる
まずは、先ほどの`basic/dataflow.py`を動かしてみます。ものすごく単純なパイプラインですがHamiltonの基本はこれだけで掴めます。

`uv add "apache-hamilton[cli,sdk,ui]"`でインストールできます（Hamilton UIを使わないなら`apache-hamilton`だけで十分です）。

実行する側のコードはこちらです。Driverに`dataflow.py`を渡してDAGを組み立て、欲しい結果の名前（`total`）と入力の値（`value`）を指定して実行します。

```python
# basic/run.py
from hamilton import driver

from basic import dataflow

# dataflow.py の関数からデータフロー(DAG)を組み立てる。
dr = driver.Builder().with_modules(dataflow).build()

# 欲しいノードの名前と、入力の値を渡して実行する。
result = dr.execute(["total"], inputs={"value": 3})
print(result)
```

実行すると、`total`の結果が返ってきます。

```text
{'total': 15}
```

`value`が3なので、2倍した6と2乗した9を足して15です。`doubled`や`squared`を呼び出すコードはどこにも書いていませんが、`total`に必要な関数としてHamiltonが実行してくれました。

となると、関数同士がどうつながっているのか気になりますよね。Hamilton UIを使うと、DAGをブラウザで確認できます。コードの変更はDriverに`HamiltonTracker`を足すだけです。

```python
from hamilton_sdk import adapters

tracker = adapters.HamiltonTracker(
    project_id=1,  # UIで作ったプロジェクトのID
    username="demo",  # UIで入力したユーザー名
    dag_name="basic",
)
dr = driver.Builder().with_modules(dataflow).with_adapters(tracker).build()
dr.execute(["total"], inputs={"value": 3})
```

`uv run hamilton ui`でUIを起動し、ブラウザでプロジェクトを作ってからこのコードを実行すると、Dataflow画面に次のようなDAGが表示されます。

![Hamilton UIのDataflow画面に表示したbasicのDAG](images/webui_dag.png)

`value`から枝分かれした`doubled`と`squared`が、`total`に合流しています。引数名を合わせただけで、この形が組み上がりました。

図には`cubed`もありますが、`total`の計算には必要ないので、今回は実行されていません。指定した結果に必要なところだけを動かしてくれていますね。

## Apache Hamiltonの嬉しいところ
これはあくまでも自分目線での話ですが、Apache Hamiltonを使ってみて以下の点が嬉しいです。
* 特定のプラットフォームへの依存なしで、ローカルでの開発がやりやすい
* 関数としてタスクを定義できる（これはPrefectでもできますが）
    * 単純な関数なので単体テストが容易（Luigiだと入出力ファイルの差し替えなどが必要でつらい）
* 引数名を合わせるだけで、配線コードが不要（Luigiだと`requires`メソッドを使い、Prefectだと普通のPythonコードっぽく命令的に書く必要があります。）
    * パラメータのバケツリレーも不要で、使う関数の引数に書くだけで値が届く（Luigiだと上流のタスクで使うパラメータを、途中のタスクにも書いて渡していくことが多くてつらい。`@requires`で書く手間は減らせますが、途中のタスクが上流のパラメータも持つことは変わりません）
* 実行時にアサーションをかけることも可能
    * panderaとの組み合わせも可
    * データがちょっと変な状態になっている時にパイプラインを停止可能
* `with_cache()`を付けると多くのパイプラインツールと同様に重い処理を再実行しなくても済む
* パイプラインを実行しなくても、タスクの依存関係を図で確認できる（Luigiでは[依存関係を抽出してGraphvizで描くコードを自作](https://blog.nnn.dev/entry/luigi-pipeline-visualization)していました……）

それでは後ろ三つについて以下の例で確認してみましょう。

### 実行時アサーション
データ処理では、エラーは出ていないのに結果がおかしい、ということがよくあります。元のデータがおかしいこともあれば、悲しいことに自分のコードが間違っていることもあります（こちらは本来、単体テストで検出すべきことな気もしますが……）。Hamiltonでは、関数に`@check_output`を付けるだけで、その関数の出力を実行時に検証できるので、どちらの場合でも早めに気づきやすくなります。

```python
import pandas as pd
from hamilton.function_modifiers import check_output


@check_output(range=(0.0, 1.0), importance="fail")
def normalized(scores: pd.Series, max_score: float = 100.0) -> pd.Series:
    """得点を 0〜1 に正規化する。"""
    return scores / max_score
```

たとえば100点満点のはずの得点に120点が混ざっていると、次のようなエラーでパイプラインが止まります（読みやすいように一部省略しています）。

```text
DataValidationError: [normalized:range_validator] validator failed.
Message was: Series contains 1 values in range (0.0,1.0), and 1 outside.
```

どの関数の、どの検証で引っかかったのかが分かるので、原因を追いやすいです。

注意したいのは、**既定では警告がログに出るだけで、パイプラインは止まらない**ことです。止めたい場合は、上の例のように`importance="fail"`を指定します。

DataFrameの列ごとの型や値の範囲を検証したい場合は、[pandera](https://pandera.readthedocs.io/)のスキーマをそのまま渡せます（`apache-hamilton[pandera]`で一緒に入ります）。

```python
import pandera.pandas as pa

answers_schema = pa.DataFrameSchema(
    {
        "user_id": pa.Column(str),
        "score": pa.Column(float, pa.Check.in_range(0, 100)),
    }
)


@check_output(schema=answers_schema, importance="fail")
def answers(raw_answers: pd.DataFrame) -> pd.DataFrame:
    return raw_answers
```

検証のコードが関数の中に混ざらないのも嬉しいところです。検証が動くのはDriver経由で実行したときだけなので、単体テストで関数を直接呼ぶ分には、今まで通り普通の関数として扱えます。

### `with_cache()`
Hamiltonは、既定では`execute()`のたびに必要な関数をすべて実行します。重い処理があると毎回待つことになりますが、Driverに`with_cache()`を付けると、前回と同じ計算は保存済みの結果で済ませてくれます。

売上のCSVを読み込み、日ごとに合計し、税込みにしてCSVに書き出すパイプラインで試してみます。

```python
# caching/dataflow.py
from typing import Any

import pandas as pd
from hamilton.function_modifiers import dataloader, datasaver
from hamilton.io import utils


# (データ, メタデータ) を返す。下流のノードに渡るのはデータだけ。
@dataloader()
def sales(sales_path: str) -> tuple[pd.DataFrame, dict[str, Any]]:
    """店舗ごとの売上を CSV から読み込む。"""
    df = pd.read_csv(sales_path)
    return df, utils.get_file_and_dataframe_metadata(sales_path, df)


def daily_total(sales: pd.DataFrame) -> pd.Series:
    """全店舗を合計した日ごとの売上。"""
    return sales.sum(axis=1)


def taxed_total(daily_total: pd.Series, tax_rate: float) -> pd.Series:
    """税込みの売上。"""
    return daily_total * (1 + tax_rate)


# 書き出したファイルのメタデータを返す。
@datasaver()
def report(taxed_total: pd.Series, report_path: str) -> dict:
    """税込みの売上を CSV に書き出す。"""
    taxed_total.to_csv(report_path, header=["taxed_total"], index_label="day")
    metadata: dict[str, Any] = utils.get_file_metadata(report_path)
    return metadata
```

`@dataloader`と`@datasaver`は、ファイルなどの読み込みと書き出しを担当する関数に付けるデコレータです。どちらも、ファイルの場所やサイズなどのメタデータを返すように書きます。

Driverの方はこうなります。

```python
dr = (
    driver.Builder()
    .with_modules(dataflow)
    .with_cache(
        # ファイルの読み書きは毎回行う
        default_loader_behavior="recompute",
        default_saver_behavior="recompute",
    )
    .build()
)
```

条件を変えながら何度か実行すると、計算されるノードは次のように変わります。

| 実行 | 計算されたノード |
| --- | --- |
| 1回目 | `daily_total`、`taxed_total` |
| 同じ入力でもう一度 | なし |
| 税率だけ変更 | `taxed_total` |
| 売上のCSVを更新 | `daily_total`、`taxed_total` |

税率だけを変えたときに、`daily_total`が計算し直されていないのがポイントです。

ファイルの読み書きに`"recompute"`を指定しているのは、Hamiltonのキャッシュが**ファイルの中身や有無を見ない**からです。既定のままだと、入力のCSVを更新しても、ファイルのパスが同じなら読み直してくれません。

#### 中間生成物も残る
キャッシュは`.hamilton_cache`フォルダに保存され、最終結果だけではなく途中のノードの結果も残ります。そのため、次のようなことができます。

* 途中のノードで失敗しても、原因を直して実行し直せば、成功していたところまでの結果は再利用される
* `dr.execute(["daily_total"], inputs=...)`のように途中のノードを指定すれば、計算し直さずに中間の結果を取り出せる

一方で、人が見るためのファイルを残すのには向いていません。これについては「気になったところ」で触れます。

### graphvizを使った可視化
以前Luigiを使っていたときは、`requires()`を再帰的にたどって依存関係を取り出し、Graphvizで描くコードを[自分で書いていました](https://blog.nnn.dev/entry/luigi-pipeline-visualization)。Hamiltonなら、基本的な図はメソッド1つで描けます。

Hamilton UIを起動しなくても、DriverからDAGを画像に書き出せます。パイプラインを実行する必要もありません。

```python
dr = driver.Builder().with_modules(dataflow).build()

# DAG全体
dr.display_all_functions("images/basic_all.png", deduplicate_inputs=True)

# totalを求めるときに実行されるノードだけ
dr.visualize_execution(
    ["total"],
    "images/basic_total.png",
    inputs={"value": 3},
    deduplicate_inputs=True,
)
```

`display_all_functions()`はDAG全体を、`visualize_execution()`は指定した結果に必要なノードだけを描きます。`deduplicate_inputs=True`は同じ入力を1つにまとめて描くための指定です。

![basicのDAG全体](images/basic_all.png)

![totalに必要なノードだけのDAG](images/basic_total.png)

DAG全体を見たいだけならDriverを書かずともコマンド1つでも出せます。

```bash
uv run hamilton view --output basic.png src/basic/dataflow.py
```

どちらの方法でも、Pythonの`graphviz`パッケージ（`apache-hamilton[cli,visualization]`で入ります。`cli`は`hamilton view`用です）と、Graphviz本体（macOSなら`brew install graphviz`）のインストールが必要です。

## さらに進んだ使い方
ここまでに紹介したもの以外にも、次のような機能があります。動くサンプルを[リポジトリ](https://github.com/Mk-X2/advent-calendar-2026-hamilton)に置いています。

* `@parameterize`（`parameterize`）：1つの関数から、引数の値だけが違う複数のノードを作る
* `@config.when`（`config_when`）：設定に応じて、使う関数を切り替える
* `@resolve`、`Parallelizable` / `Collect`（`dynamic`）：設定や実行時のデータに応じて、DAGの形を変える

## 気になったところ
中間生成物を人が見やすい形で残すのに手間がいるのは面倒に感じました。`with_cache()`でも残りはするのですが、ファイル名がハッシュ値なのでフォルダを見てもどれがどのノードの結果か分かりません。分かりやすい場所に残したいならノードごとに`@datasaver`で書き出す必要があります。Luigiだと各タスクの出力ファイルを保存する設計になっているので後からバグの原因を探す時に助かることが多いです。

| | Luigi | Hamilton |
| --- | --- | --- |
| 永続化の位置づけ | 基本機能（`output()`） | 後付け（`with_cache()`や`@datasaver`） |
| 完了の判定 | 出力ファイルがあるか | ノードのコードと入力データが前回と同じか |
| 保存先 | 自分で決めたパスなので、見つけやすい | キャッシュは`.hamilton_cache`内で、人が直接見る用途には不向き |
| クラウドへの保存 | `GCSTarget`などを`output()`で返すだけ。完了の判定もそのまま働く | `@datasaver`の中で書き出す。キャッシュの保存先は標準ではローカルのみ |
| 出力を消すと | そのタスクを再実行（依存関係を見て下流タスクが実行済みであれば実行されないが） | キャッシュは出力ファイルの有無を見ない |
| コードや入力の変更 | 既定では検知せず、古い結果が残りうる | ノードの関数と入力の変更は検知する（中で呼ぶ補助関数の変更は検知しない） |

Hamiltonのキャッシュキーはノード名・関数のソースコードのハッシュ・引数の値のハッシュから作られます（[`create_cache_key()`](https://github.com/apache/hamilton/blob/e84ed90b4428d777449b9bfc413ed86ee41a77c9/hamilton/caching/cache_key.py#L58-L68)）。どれかが変わるとキーも変わりそのノードが再計算されるのですが、**補助関数の変更までは検知できない**ところが気になりました。これはHamiltonではノードの関数のみを[`source = inspect.getsource(source)`](https://github.com/apache/hamilton/blob/e84ed90b4428d777449b9bfc413ed86ee41a77c9/hamilton/graph_types.py#L99)で取り出すので、その中の補助関数の変更を検知しないからです。

また、モジュールを分けても関数名は全体で重複できません。`@subdag`を使えば接頭辞を付けて分けられるので名前空間としてはまあ十分なのですが、「Luigiなら`task_namespace`や出力先のルールを基底クラスに書いて、継承するだけで簡単に揃えられたのにな……」とは思いました。ただの関数で書ける手軽さの裏返しなので仕方ないところかもしれません。

ここはLuigiのようなオーケストレーターとApache Hamiltonを組み合わせると良さそうです。大きな単位の分割と中間生成物の保存はLuigiに任せ、各タスクの中の計算をHamiltonで書けば、関数名の重複は各タスクの中だけ気にすればよくなります。

実際に、回答データから回答が速すぎるユーザーを除き、問題ごとに集計する[小さなパイプライン](https://github.com/Mk-X2/advent-calendar-2026-hamilton/tree/develop/src/with_luigi)を作ってみました。Driverの実行とCSVへの保存を基底クラス`HamiltonTask`にまとめておくと、各タスクはこれだけで書けます。

```python
@requires(CleanAnswers)
class QuestionStats(HamiltonTask):
    """問題ごとの正答率と平均回答時間を求める。"""

    task_namespace = "scoring"
    dataflow = scoring  # Hamiltonの関数を書いたモジュール
    node = "question_stats"  # 欲しい結果の名前

    def dataflow_inputs(self) -> dict[str, Any]:
        return {"answers": pd.read_csv(self.input().path)}
```

`@requires(CleanAnswers)`はLuigiの機能で、前のタスクへの依存とパラメータの受け渡しを引き受けてくれます。

出力先のルールは継承で揃い、出力ファイルがあるタスクは飛ばされ、タスクの中の計算はただの関数のままテストできました。公式でも[オーケストレーターのタスクの中からHamiltonを呼び出す使い方](https://hamilton.apache.org/get-started/why-hamilton/)が紹介されています。


## まとめ
Apache Hamiltonは、普通のPythonの関数を書くだけで、依存関係の組み立てから実行・検証・キャッシュ・可視化までしてくれるライブラリでした。特に、Luigiでつらかった配線とテストそして自分でコードを書いていた可視化が楽になるのは嬉しいところです。

一方で、中間生成物を分かりやすい場所に残すことや処理を大きな単位で分けて管理することは、Luigiの方が得意だと感じました。どちらかに乗り換えるというより大枠はLuigi、タスクの中の計算はHamiltonという使い分けが良さそうです。小さな例ではうまく役割分担できました。

Hamiltonは関数を数個書くだけで試せるので配線やテストのつらさに心当たりのある方はぜひ触ってみてください。