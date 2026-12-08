"""サンプルのデータフローを名前を指定して実行する。"""

import argparse
from collections.abc import Callable

import pandas as pd
from hamilton import base, driver

from advent_calendar_2026_hamilton.dataflows import basic, decorators, features


def run_basic() -> None:
    """基本: 関数名がノード、引数名が依存になる。"""
    dr = driver.Builder().with_modules(basic).build()
    result = dr.execute(["doubled", "squared", "total"], inputs={"value": 3})
    print(result)


def run_features() -> None:
    """pandas の特徴量作成: 結果を 1 つの DataFrame にまとめる。"""
    dr = (
        driver.Builder()
        .with_modules(features)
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


def run_decorators() -> None:
    """デコレータ: 設定を変えて同じデータフローを 2 回実行する。"""
    scores = pd.Series(
        [92, 78, 65, 88, 54], index=["alice", "bob", "carol", "dave", "eve"]
    )
    for grading in ("strict", "lenient"):
        dr = (
            driver.Builder()
            .with_modules(decorators)
            .with_config({"grading": grading})
            .build()
        )
        result = dr.execute(["top_3", "passed", "pass_rate"], inputs={"scores": scores})
        print(f"--- grading={grading}")
        print(result["top_3"])
        print(result["passed"])
        print(f"pass_rate={result['pass_rate']}")


SAMPLES: dict[str, Callable[[], None]] = {
    "basic": run_basic,
    "features": run_features,
    "decorators": run_decorators,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=sorted(SAMPLES), help="実行するサンプル")
    args = parser.parse_args()
    SAMPLES[args.sample]()


if __name__ == "__main__":
    main()
