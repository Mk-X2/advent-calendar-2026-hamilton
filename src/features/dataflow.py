"""pandas を使った特徴量作成のデータフロー。

1 つの関数が 1 つの列(Series)またはスカラー値を作る。
入力は quantity(数量)と unit_price(単価)の 2 列。
"""

import pandas as pd


def revenue(quantity: pd.Series, unit_price: pd.Series) -> pd.Series:
    """売上 = 数量 × 単価。"""
    return quantity * unit_price


def revenue_mean(revenue: pd.Series) -> float:
    """売上の平均。"""
    return float(revenue.mean())


def revenue_zero_mean(revenue: pd.Series, revenue_mean: float) -> pd.Series:
    """平均を引いた売上。"""
    return revenue - revenue_mean


def revenue_share(revenue: pd.Series) -> pd.Series:
    """売上全体に占める割合。"""
    return revenue / revenue.sum()


def revenue_rolling_mean(revenue: pd.Series, window: int = 3) -> pd.Series:
    """売上の移動平均。window は入力で上書きできる(既定は 3)。"""
    return revenue.rolling(window).mean()
