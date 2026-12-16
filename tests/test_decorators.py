import pandas as pd
import pytest
from hamilton import driver
from hamilton.data_quality.base import DataValidationError

from decorators import dataflow as decorators


@pytest.fixture
def scores() -> pd.Series:
    return pd.Series([90, 70, 50, 80], index=["a", "b", "c", "d"])


def _driver(grading: str) -> driver.Driver:
    return (
        driver.Builder()
        .with_modules(decorators)
        .with_config({"grading": grading})
        .build()
    )


def test_normalized(scores: pd.Series) -> None:
    result = decorators.normalized(scores)

    assert result.tolist() == [0.9, 0.7, 0.5, 0.8]


def test_parameterize_creates_top_1_and_top_3(scores: pd.Series) -> None:
    result = _driver("strict").execute(["top_1", "top_3"], inputs={"scores": scores})

    assert result["top_1"].index.tolist() == ["a"]
    assert result["top_3"].index.tolist() == ["a", "d", "b"]


@pytest.mark.parametrize(
    ("grading", "expected_passed", "expected_rate"),
    [
        ("strict", [True, False, False, True], 0.5),
        ("lenient", [True, True, False, True], 0.75),
    ],
)
def test_config_when_switches_grading(
    scores: pd.Series, grading: str, expected_passed: list[bool], expected_rate: float
) -> None:
    result = _driver(grading).execute(
        ["passed", "pass_rate"], inputs={"scores": scores}
    )

    assert result["passed"].tolist() == expected_passed
    assert result["pass_rate"] == expected_rate


def test_pandera_schema_accepts_valid_answers() -> None:
    raw_answers = pd.DataFrame({"user_id": ["alice"], "score": [92.0]})

    result = _driver("strict").execute(["answers"], inputs={"raw_answers": raw_answers})

    assert result["answers"].equals(raw_answers)


def test_pandera_schema_fails_on_out_of_range_score() -> None:
    raw_answers = pd.DataFrame({"user_id": ["alice"], "score": [120.0]})

    with pytest.raises(DataValidationError):
        _driver("strict").execute(["answers"], inputs={"raw_answers": raw_answers})


def test_check_output_fails_on_out_of_range_scores() -> None:
    out_of_range = pd.Series([120, 50])

    with pytest.raises(DataValidationError):
        _driver("strict").execute(["normalized"], inputs={"scores": out_of_range})
