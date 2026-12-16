"""Pandera による検証: 正しいデータと壊れたデータで fail と warn の違いを見る。"""

import pandas as pd
from hamilton import driver
from hamilton.data_quality.base import DataValidationError

from advent_calendar_2026_hamilton.validation import dataflow


def build_driver() -> driver.Driver:
    return driver.Builder().with_modules(dataflow).build()


def main() -> None:
    dr = build_driver()

    print("--- 正しいデータ")
    result = dr.execute(["raw_data", "target"])
    print(result["raw_data"][["age", "bmi", "target"]].head(3))
    print(f"target の平均={result['target'].mean():.1f}")

    # target に、スキーマに反する負の値を混ぜる。
    broken = pd.DataFrame(
        {"age": [0.01, 0.02], "bmi": [0.03, 0.04], "target": [-1.0, 150.0]}
    )

    # @check_output を付けると、検証前の値は <関数名>_raw というノードになる。
    # そこを差し替えると、壊れたデータを読み込んだ時と同じように検証が働く。
    print("--- 壊れたデータ(fail): 例外で止まる")
    try:
        dr.execute(["target"], overrides={"raw_data_raw": broken})
    except DataValidationError as e:
        print(f"{type(e).__name__}: raw_data の検証に失敗")

    # raw_data 自体を差し替えると raw_data の検証は通らず、target の検証だけが働く。
    print("--- 壊れたデータ(warn): 警告のログを出して続行する")
    result = dr.execute(["target"], overrides={"raw_data": broken})
    print(result["target"])


if __name__ == "__main__":
    main()
