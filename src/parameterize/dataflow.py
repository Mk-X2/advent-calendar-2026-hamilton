"""1 つの関数から複数のノードを作るデータフロー。

``@parameterize`` に、ノードの名前と、そのノードで使う引数の値を並べる。
入力は scores(0〜100 点の得点)。
"""

import pandas as pd
from hamilton.function_modifiers import parameterize, value


@parameterize(
    top_1={"n": value(1)},
    top_3={"n": value(3)},
)
def top_n(scores: pd.Series, n: int) -> pd.Series:
    """得点の上位 n 件。"""
    return scores.nlargest(n)
