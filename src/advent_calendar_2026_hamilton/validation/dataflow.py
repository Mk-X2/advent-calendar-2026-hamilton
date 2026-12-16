"""Pandera のスキーマでノードの出力を検証するデータフロー。

``@check_output`` の ``schema`` に Pandera のスキーマを渡す。

- ``raw_data``: DataFrame を列ごとに検証する。違反があれば実行を止める(fail)
- ``target``: Series を検証する。違反があってもログに出すだけで続行する(warn)

入力はなく、scikit-learn 付属の糖尿病データセットを読み込む。
"""

import pandas as pd
import pandera.pandas as pa
from hamilton.function_modifiers import check_output
from sklearn.datasets import load_diabetes

# 期待するデータの形。ここに書いていない列は検証されない。
raw_schema = pa.DataFrameSchema(
    {
        "age": pa.Column(float, pa.Check.in_range(-1, 1)),
        "bmi": pa.Column(float, nullable=False),
        "target": pa.Column(float, pa.Check.ge(0)),
    }
)


@check_output(schema=raw_schema, importance="fail")
def raw_data() -> pd.DataFrame:
    """糖尿病データセット。特徴量は標準化済みで、target は 1 年後の進行度。"""
    frame: pd.DataFrame = load_diabetes(as_frame=True).frame
    return frame


@check_output(schema=pa.SeriesSchema(float, pa.Check.ge(0)), importance="warn")
def target(raw_data: pd.DataFrame) -> pd.Series:
    """目的変数。Series 単位でも検証できる。"""
    return raw_data["target"]
