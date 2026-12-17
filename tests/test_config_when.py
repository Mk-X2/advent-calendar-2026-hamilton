import pandas as pd
import pytest
from hamilton import driver

from config_when import dataflow as config_when


@pytest.mark.parametrize(
    ("grading", "expected_passed", "expected_rate"),
    [
        ("strict", [True, False, False, True], 0.5),
        ("lenient", [True, True, False, True], 0.75),
    ],
)
def test_config_when_switches_grading(
    grading: str, expected_passed: list[bool], expected_rate: float
) -> None:
    dr = (
        driver.Builder()
        .with_modules(config_when)
        .with_config({"grading": grading})
        .build()
    )
    scores = pd.Series([90, 70, 50, 80])

    result = dr.execute(["passed", "pass_rate"], inputs={"scores": scores})

    assert result["passed"].tolist() == expected_passed
    assert result["pass_rate"] == expected_rate
