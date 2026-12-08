"""DAG を動的に構築するデータフロー。

DAG の形が決まるタイミングが違う 2 つの方法を使う。

- ``@resolve``: Driver を組み立てる時に、設定(config)からノードを作る
- ``Parallelizable`` / ``Collect``: 実行時に、データの中身に応じて枝を増やす

入力は sales(行が日、列が店舗の売上)。
"""

import pandas as pd
from hamilton.function_modifiers import ResolveAt, parameterize, resolve, value
from hamilton.htypes import Collect, Parallelizable


def daily_total(sales: pd.DataFrame) -> pd.Series:
    """全店舗を合計した日ごとの売上。"""
    return sales.sum(axis=1)


# --- 構築時に決まる部分 -------------------------------------------------
# 設定の windows を受け取り、その内容から @parameterize を組み立てる。
# windows=[3, 7] なら rolling_mean_3 と rolling_mean_7 の 2 ノードになる。
@resolve(
    when=ResolveAt.CONFIG_AVAILABLE,
    decorate_with=lambda windows: parameterize(
        **{f"rolling_mean_{w}": {"window": value(w)} for w in windows}
    ),
)
def rolling_mean(daily_total: pd.Series, window: int) -> pd.Series:
    """日ごとの売上の移動平均。"""
    return daily_total.rolling(window).mean()


# --- 実行時に決まる部分 -------------------------------------------------
# store が yield した値の数だけ、Collect までの区間が複製されて実行される。
# 店舗の数は sales を見るまで分からないので、DAG を作る時点では決められない。
def store(sales: pd.DataFrame) -> Parallelizable[str]:
    """店舗名を 1 つずつ流す。"""
    yield from sales.columns


def store_total(store: str, sales: pd.DataFrame) -> tuple[str, float]:
    """1 店舗分の売上合計。店舗ごとに 1 回ずつ実行される。"""
    return store, float(sales[store].sum())


def total_by_store(store_total: Collect[tuple[str, float]]) -> pd.Series:
    """店舗ごとの結果を 1 つの Series にまとめる。"""
    return pd.Series(dict(store_total), name="total").sort_index()
