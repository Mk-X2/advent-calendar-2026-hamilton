"""キャッシュの効き方を見るデータフロー。

daily_total -> taxed_total -> report の 3 ノードが一直線に並ぶ。
入力は sales(行が日、列が店舗の売上)、tax_rate、report_path。
"""

from pathlib import Path

import pandas as pd
from hamilton.function_modifiers import cache


def daily_total(sales: pd.DataFrame) -> pd.Series:
    """全店舗を合計した日ごとの売上。"""
    return sales.sum(axis=1)


def taxed_total(daily_total: pd.Series, tax_rate: float) -> pd.Series:
    """税込みの売上。tax_rate だけが変わった時は、このノードから下流が実行される。"""
    return daily_total * (1 + tax_rate)


# キャッシュが見るのは戻り値(ここではパスの文字列)で、書き出したファイルの有無は見ない。
# そのままではファイルを消しても作り直されないので、毎回実行させる。
@cache(behavior="recompute")
def report(taxed_total: pd.Series, report_path: str) -> str:
    """税込みの売上を CSV に書き出し、そのパスを返す。"""
    taxed_total.to_csv(Path(report_path), header=["taxed_total"], index_label="day")
    return report_path
