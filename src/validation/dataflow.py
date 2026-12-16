"""出力を検証するデータフロー。

``@check_output`` を付けると、Driver 経由で実行したときにノードの出力を検証する。
入力は scores(0〜100 点の得点)と raw_answers(ユーザーごとの得点の表)。
"""

import pandas as pd
import pandera.pandas as pa
from hamilton.function_modifiers import check_output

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
