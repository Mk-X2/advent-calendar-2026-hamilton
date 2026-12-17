"""ノードの量産: top_n という 1 つの関数から、top_1 と top_3 ができる。"""

import pandas as pd
from hamilton import driver

from parameterize import dataflow


def main() -> None:
    dr = driver.Builder().with_modules(dataflow).build()

    scores = pd.Series(
        [92, 78, 65, 88, 54], index=["alice", "bob", "carol", "dave", "eve"]
    )
    result = dr.execute(["top_1", "top_3"], inputs={"scores": scores})

    for name, top in result.items():
        print(f"--- {name}")
        print(top.to_string())


if __name__ == "__main__":
    main()
