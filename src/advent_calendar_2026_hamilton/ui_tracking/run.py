"""Hamilton UI: features のデータフローを実行し、DAG と実行結果を UI に送る。

features/run.py との違いは、HamiltonTracker を adapter に足していることだけ。
"""

import argparse

import pandas as pd
from hamilton import base, driver
from hamilton_sdk import adapters

from advent_calendar_2026_hamilton.features import dataflow


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-id", type=int, required=True, help="UI で作ったプロジェクトの ID"
    )
    parser.add_argument("--username", required=True, help="UI で入力したユーザー名")
    args = parser.parse_args()

    # 送信先のプロジェクトと、UI 上での DAG の名前を指定する。
    tracker = adapters.HamiltonTracker(
        project_id=args.project_id,
        username=args.username,
        dag_name="features",
    )

    dr = (
        driver.Builder()
        .with_modules(dataflow)
        .with_adapters(tracker, base.PandasDataFrameResult())
        .build()
    )

    result = dr.execute(
        ["revenue", "revenue_zero_mean", "revenue_share", "revenue_rolling_mean"],
        inputs={
            "quantity": pd.Series([2, 1, 4, 3, 5]),
            "unit_price": pd.Series([100, 250, 80, 120, 60]),
        },
    )
    print(result.to_string())


if __name__ == "__main__":
    main()
