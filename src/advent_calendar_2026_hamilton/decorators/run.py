"""デコレータ: 設定を変えて同じデータフローを 2 回実行する。"""

import pandas as pd
from hamilton import driver

from advent_calendar_2026_hamilton.decorators import dataflow


def main() -> None:
    scores = pd.Series(
        [92, 78, 65, 88, 54], index=["alice", "bob", "carol", "dave", "eve"]
    )

    for grading in ("strict", "lenient"):
        # with_config の値で、@config.when の付いた実装が切り替わる。
        dr = (
            driver.Builder()
            .with_modules(dataflow)
            .with_config({"grading": grading})
            .build()
        )

        result = dr.execute(["top_3", "passed", "pass_rate"], inputs={"scores": scores})
        print(f"--- grading={grading}")
        print(result["top_3"])
        print(result["passed"])
        print(f"pass_rate={result['pass_rate']}")


if __name__ == "__main__":
    main()
