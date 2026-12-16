"""検証: 正しいデータは通り、おかしなデータでは実行が失敗する。"""

from typing import Any

import pandas as pd
from hamilton import driver
from hamilton.data_quality.base import DataValidationError

from validation import dataflow


def main() -> None:
    dr = driver.Builder().with_modules(dataflow).build()

    def run(label: str, node: str, inputs: dict[str, Any]) -> None:
        print(f"--- {label}")
        try:
            print(dr.execute([node], inputs=inputs)[node])
        except DataValidationError as error:
            print(f"DataValidationError: {error}")

    run("範囲の検証: 正しい得点", "normalized", {"scores": pd.Series([92, 78])})
    run("範囲の検証: 120 点が混ざる", "normalized", {"scores": pd.Series([92, 120])})

    valid = pd.DataFrame({"user_id": ["alice", "bob"], "score": [92.0, 78.0]})
    run("pandera: 正しい表", "answers", {"raw_answers": valid})
    invalid = valid.assign(score=[92.0, 120.0])
    run("pandera: 120 点が混ざる", "answers", {"raw_answers": invalid})


if __name__ == "__main__":
    main()
