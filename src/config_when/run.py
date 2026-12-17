"""実装の切り替え: 設定を変えて、同じデータフローを 2 回実行する。"""

import pandas as pd
from hamilton import driver

from config_when import dataflow


def main() -> None:
    scores = pd.Series(
        [92, 78, 65, 88, 54], index=["alice", "bob", "carol", "dave", "eve"]
    )

    for grading in ("strict", "lenient"):
        # with_config の値で、使われる passed の実装が切り替わる。
        dr = (
            driver.Builder()
            .with_modules(dataflow)
            .with_config({"grading": grading})
            .build()
        )

        result = dr.execute(["passed", "pass_rate"], inputs={"scores": scores})
        print(f"--- grading={grading}")
        print(result["passed"].to_string())
        print(f"pass_rate={result['pass_rate']}")


if __name__ == "__main__":
    main()
