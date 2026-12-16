"""デコレータを使ったデータフロー。

- ``@check_output``: ノードの出力を検証する(pandera のスキーマも使える)
- ``@parameterize``: 1 つの関数から複数のノードを作る
- ``@config.when``: Driver の設定に応じて実装を切り替える

入力は scores(0〜100 点の得点)と raw_answers(ユーザーごとの得点の表)。
"""

import pandas as pd
import pandera.pandas as pa
from hamilton.function_modifiers import check_output, config, parameterize, value

answers_schema = pa.DataFrameSchema(
    {
        "user_id": pa.Column(str),
        "score": pa.Column(float, pa.Check.in_range(0, 100)),
    }
)


# 出力に範囲外の値があれば、Driver 経由の実行を失敗させる。
@check_output(range=(0.0, 1.0), importance="fail")
def normalized(scores: pd.Series, max_score: float = 100.0) -> pd.Series:
    """得点を 0〜1 に正規化する。"""
    return scores / max_score


# 列の型と値の範囲を pandera のスキーマで検証する。
@check_output(schema=answers_schema, importance="fail")
def answers(raw_answers: pd.DataFrame) -> pd.DataFrame:
    """ユーザーごとの得点の表。"""
    return raw_answers


@parameterize(
    top_1={"n": value(1)},
    top_3={"n": value(3)},
)
def top_n(normalized: pd.Series, n: int) -> pd.Series:
    """上位 n 件。top_1 と top_3 の 2 つのノードになる。"""
    return normalized.nlargest(n)


@config.when(grading="strict")
def passed__strict(normalized: pd.Series) -> pd.Series:
    """合否(厳しめ): 8 割以上で合格。"""
    return normalized >= 0.8


@config.when(grading="lenient")
def passed__lenient(normalized: pd.Series) -> pd.Series:
    """合否(緩め): 6 割以上で合格。"""
    return normalized >= 0.6


def pass_rate(passed: pd.Series) -> float:
    """合格率。"""
    return float(passed.mean())
