"""デコレータ: 設定を変えて同じデータフローを 2 回実行する。"""

import pandas as pd
from hamilton import driver
from hamilton.data_quality.base import DataValidationError

from decorators import dataflow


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

    # pandera のスキーマに合わないデータ(120 点)を渡すと、実行が失敗する。
    raw_answers = pd.DataFrame({"user_id": ["alice", "bob"], "score": [92.0, 120.0]})
    print("--- pandera")
    try:
        dr.execute(["answers"], inputs={"raw_answers": raw_answers})
    except DataValidationError as error:
        print(f"DataValidationError: {error}")


if __name__ == "__main__":
    main()
