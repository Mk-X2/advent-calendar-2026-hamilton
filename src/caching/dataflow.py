"""キャッシュの効き方を見るデータフロー。

sales -> daily_total -> taxed_total -> report の 4 ノードが一直線に並ぶ。
両端の sales と report がファイルの読み書き、間の 2 つが計算。
入力は sales_path(行が日、列が店舗の売上 CSV)、tax_rate、report_path。
"""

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
    """税込みの売上。tax_rate だけが変わった時は、計算はこのノードだけ実行される。"""
    return daily_total * (1 + tax_rate)


# 書き出したファイルのメタデータを返す。
# @datasaver は戻り値の型が dict そのものでないとエラーにする(dict[str, Any] は不可)。
@datasaver()
def report(taxed_total: pd.Series, report_path: str) -> dict:  # type: ignore[type-arg]
    """税込みの売上を CSV に書き出す。"""
    taxed_total.to_csv(report_path, header=["taxed_total"], index_label="day")
    metadata: dict[str, Any] = utils.get_file_metadata(report_path)
    return metadata
