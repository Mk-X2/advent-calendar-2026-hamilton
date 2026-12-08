"""pandas の特徴量作成: 結果を 1 つの DataFrame にまとめる。"""

import pandas as pd
from hamilton import base, driver

from advent_calendar_2026_hamilton.features import dataflow


def main() -> None:
    # PandasDataFrameResult を付けると、実行結果が 1 つの DataFrame になる。
    dr = (
        driver.Builder()
        .with_modules(dataflow)
        .with_adapters(base.PandasDataFrameResult())
        .build()
    )

    result = dr.execute(
        [
            "quantity",
            "unit_price",
            "revenue",
            "revenue_zero_mean",
            "revenue_share",
            "revenue_rolling_mean",
        ],
        inputs={
            "quantity": pd.Series([2, 1, 4, 3, 5]),
            "unit_price": pd.Series([100, 250, 80, 120, 60]),
        },
    )
    print(result.to_string())


if __name__ == "__main__":
    main()
