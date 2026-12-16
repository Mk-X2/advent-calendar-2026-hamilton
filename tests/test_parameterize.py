import pandas as pd
from hamilton import driver

from parameterize import dataflow as parameterize


def test_parameterize_creates_top_1_and_top_3() -> None:
    dr = driver.Builder().with_modules(parameterize).build()
    scores = pd.Series([90, 70, 50, 80], index=["a", "b", "c", "d"])

    result = dr.execute(["top_1", "top_3"], inputs={"scores": scores})

    assert result["top_1"].index.tolist() == ["a"]
    assert result["top_3"].index.tolist() == ["a", "d", "b"]
