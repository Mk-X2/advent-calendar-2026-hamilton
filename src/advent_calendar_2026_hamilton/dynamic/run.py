"""動的な DAG: 設定とデータの両方で DAG の形が変わる様子を見る。"""

from collections.abc import Sequence

import pandas as pd
from hamilton import driver, settings

from advent_calendar_2026_hamilton.dynamic import dataflow


def build_driver(windows: Sequence[int]) -> driver.Driver:
    return (
        driver.Builder()
        .with_modules(dataflow)
        # @resolve は強力なぶん読みにくくなりやすいので、明示的に有効化が必要。
        .with_config({settings.ENABLE_POWER_USER_MODE: True, "windows": list(windows)})
        # Parallelizable / Collect を使うには動的実行を有効にする。
        .enable_dynamic_execution(allow_experimental_mode=True)
        .build()
    )


def main() -> None:
    sales = pd.DataFrame(
        {
            "tokyo": [120, 135, 150, 110, 160, 175, 140],
            "osaka": [80, 95, 70, 105, 90, 85, 100],
            "nagoya": [60, 55, 75, 65, 70, 80, 60],
        }
    )

    # 構築時: windows を変えると、できあがるノードそのものが変わる。
    for windows in ([3], [2, 3, 5]):
        dr = build_driver(windows)
        nodes = sorted(
            v.name
            for v in dr.list_available_variables()
            if v.name.startswith("rolling_mean_")
        )
        print(f"--- windows={windows} -> {nodes}")
        print(pd.DataFrame(dr.execute(nodes, inputs={"sales": sales})).to_string())

    # 実行時: 同じ Driver のまま、データの列数に応じて枝の数が変わる。
    dr = build_driver([3])
    for columns in (["tokyo", "osaka"], ["tokyo", "osaka", "nagoya"]):
        result = dr.execute(["total_by_store"], inputs={"sales": sales[columns]})
        print(f"--- stores={columns}")
        print(result["total_by_store"].to_string())


if __name__ == "__main__":
    main()
