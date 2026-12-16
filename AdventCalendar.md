# Apache Hamilton入門

## はじめに
データパイプラインを書くとき、私はこれまでLuigiを使ってきました。中間生成物がファイルとして残るのは便利なのですが、タスク同士の配線や、テストのたびに入出力ファイルを差し替える作業がつらいと感じることもありました。

そこで気になったのがApache Hamiltonです。Pythonの関数を書くだけで、関数名と引数名から依存関係を組み立ててくれます。

この記事では、Apache Hamiltonの基本的な使い方を紹介し、実際に使ってみて嬉しかったところと気になったところを、Luigiとも比べながらまとめます。Pythonでデータ処理を書いていて、パイプラインツールに興味がある方向けの記事です。公式の方がチュートリアルは丁寧で正確だと思うので、この記事では私が使ってみて詰まったところや嬉しかったところについて書いていきます。

## Apache Hamiltonとは
[Apache Hamilton](https://hamilton.apache.org/)は、Pythonの普通の関数でデータフローを書くためのライブラリです。現在はApache Incubatorで育成中（incubating）のプロジェクトです。

一番の特徴は、関数の定義がそのまま依存関係の定義になることです。

{{PLACEHOLDER(basic/dataflow.py)}}



`total`の引数名が`doubled`と`squared`なので、Hamiltonは「`total`は`doubled`と`squared`の結果を使う」と判断し、自動でDAG（有向非巡回グラフ）を組み立てます。組み立てと実行を担当するのがDriverで、欲しい結果の名前を渡すと、それに必要な関数だけを実行してくれます。


なお、HamiltonはAirflowのようなオーケストレーターではありません。スケジュール実行や計算環境の用意は守備範囲外で、必要ならAirflowなどのタスクの中からHamiltonを呼び出して組み合わせます（[公式の比較](https://hamilton.apache.org/get-started/why-hamilton/)）。

## 動かしてみる
まずは、先ほどの`basic/dataflow.py`を動かしてみます。ものすごく単純なパイプラインですが、Hamiltonの基本はこれだけで掴めます。

実行する側のコードはこちらです。Driverに`dataflow.py`を渡してDAGを組み立て、欲しい結果の名前（`total`）と入力の値（`value`）を指定して実行します。

{{PLACEHOLDER(basic/run.py)}}

実行すると、`total`の結果が返ってきます。

{{PLACEHOLDER(実行結果)}}

`value`が3なので、2倍した6と2乗した9を足して15です。`doubled`や`squared`を呼び出すコードはどこにも書いていませんが、`total`に必要な関数としてHamiltonが実行してくれました。

となると、関数同士がどうつながっているのか気になりますよね。Hamilton UIを使うと、DAGをブラウザで確認できます。コードの変更は、Driverに`HamiltonTracker`を足すだけです。

{{PLACEHOLDER(basic/run_ui.py)}}

`uv run hamilton ui`でUIを起動し、ブラウザでプロジェクトを作ってからこのコードを実行すると、Dataflow画面に次のようなDAGが表示されます。

![Hamilton UIのDataflow画面に表示したbasicのDAG](images/webui_dag.png)

`value`から枝分かれした`doubled`と`squared`が、`total`に合流しています。引数名を合わせただけで、この形が組み上がりました。

図には`cubed`もありますが、`total`の計算には必要ないので、今回は実行されていません。欲しい結果を指定すれば、必要なところだけを動かしてくれるわけです。

## Apache Hamiltonの嬉しいところ
これはあくまでも自分目線での話ですが、Apache Hamiltonを使ってみて以下の点が嬉しいです。
* 特定のプラットフォームへの依存なしで、ローカルでの開発がやりやすい
* 関数としてタスクを定義できる（これはPrefectでもできますが）
    * 単純な関数なので単体テストが容易（Luigiだと入出力ファイルの差し替えなどが必要でつらい）
* 引数名を合わせるだけで、配線コードが不要（Luigiだと`requires`メソッドを使い、Prefectだと普通のPythonコードっぽく命令的に書く必要があります。）
* 実行時にアサーションをかけることも可能
    * panderaとの組み合わせも可
    * データがちょっと変な状態になっている時にパイプラインを停止可能
* `with_cache()`を付けると多くのパイプラインツールと同様に重い処理を再実行しなくても済む
* パイプラインを実行しなくても、タスクの依存関係を図で確認できる（Luigiでは[依存関係を抽出してGraphvizで描くコードを自作](https://blog.nnn.dev/entry/luigi-pipeline-visualization)していました……）

## 実行時アサーション

## `with_cache()`

## graphvizを使った可視化
以前Luigiを使っていたときは、`requires()`を再帰的にたどって依存関係を取り出し、Graphvizで描くコードを[自分で書いていました](https://blog.nnn.dev/entry/luigi-pipeline-visualization)。Hamiltonなら、基本的な図はメソッド1つで描けます。

Hamilton UIを起動しなくても、DriverからDAGを画像に書き出せます。パイプラインを実行する必要もありません。

{{PLACEHOLDER(basic/visualize.py)}}

`display_all_functions()`はDAG全体を、`visualize_execution()`は指定した結果に必要なノードだけを描きます。

![basicのDAG全体](images/basic_all.png)

![totalに必要なノードだけのDAG](images/basic_total.png)

実行には、Pythonの`graphviz`パッケージ（`apache-hamilton[visualization]`で入ります）と、Graphviz本体のインストールが必要です。

## 本格的なパイプラインを作ってみる

## さらに進んだ使い方

## 気になったところ
中間生成物を残すのに手間がいるのは面倒ですね……Luigiだと各タスクの出力ファイルを保存する設計になっているので後からバグの原因を探す時に助かることが多いです。

| | Luigi | Hamilton |
| --- | --- | --- |
| 永続化の位置づけ | 基本機能（`output()`） | 後付け（`with_cache()`や`@datasaver`） |
| 完了の判定 | 出力ファイルがあるか | ノードのコードと入力データが前回と同じか |
| 保存先 | 自分で決めたパスなので、見つけやすい | キャッシュは`.hamilton_cache`内で、人が直接見る用途には不向き |
| 出力を消すと | そのタスクを再実行（依存関係を見て下流タスクが実行済みであれば実行されないが） | キャッシュは出力ファイルの有無を見ない |
| コードや入力の変更 | 既定では検知せず、古い結果が残りうる | ノードの関数と入力の変更は検知する（中で呼ぶ補助関数の変更は検知しない） |

Hamiltonのキャッシュキーはノード名・関数のソースコードのハッシュ・引数の値のハッシュから作られます（[`create_cache_key()`](https://github.com/apache/hamilton/blob/e84ed90b4428d777449b9bfc413ed86ee41a77c9/hamilton/caching/cache_key.py#L60-L70)）。どれかが変わるとキーも変わりそのノードが再計算されるのですが、**補助関数の変更までは検知できない**ところが気になりました。これはHamiltonではノードの関数のみを[`source = inspect.getsource(source)`](https://github.com/apache/hamilton/blob/e84ed90b4428d777449b9bfc413ed86ee41a77c9/hamilton/graph_types.py#L99)で取り出すので、その中の補助関数の変更を検知しないからです。


## まとめ
