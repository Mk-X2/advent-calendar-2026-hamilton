"""設定に応じて実装を切り替えるデータフロー。

``@config.when`` の条件に合う関数だけがノードになる。
関数名の ``__`` より後ろは無視されるので、どちらが選ばれてもノード名は passed。
入力は scores(0〜100 点の得点)。
"""

import pandas as pd
from hamilton.function_modifiers import config


@config.when(grading="strict")
def passed__strict(scores: pd.Series) -> pd.Series:
    """合否(厳しめ): 80 点以上で合格。"""
    return scores >= 80


@config.when(grading="lenient")
def passed__lenient(scores: pd.Series) -> pd.Series:
    """合否(緩め): 60 点以上で合格。"""
    return scores >= 60


def pass_rate(passed: pd.Series) -> float:
    """合格率。"""
    return float(passed.mean())
