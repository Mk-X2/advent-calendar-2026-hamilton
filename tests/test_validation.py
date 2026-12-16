import pandas as pd
import pytest
from hamilton import driver
from hamilton.data_quality.base import DataValidationError

from validation import dataflow as validation


@pytest.fixture
def dr() -> driver.Driver:
    return driver.Builder().with_modules(validation).build()


def test_normalized() -> None:
    result = validation.normalized(pd.Series([90, 70, 50, 80]))

    assert result.tolist() == [0.9, 0.7, 0.5, 0.8]


def test_check_output_is_skipped_when_called_directly() -> None:
    result = validation.normalized(pd.Series([120, 50]))

    assert result.tolist() == [1.2, 0.5]


def test_check_output_fails_on_out_of_range_scores(dr: driver.Driver) -> None:
    with pytest.raises(DataValidationError):
        dr.execute(["normalized"], inputs={"scores": pd.Series([120, 50])})


def test_pandera_schema_accepts_valid_answers(dr: driver.Driver) -> None:
    raw_answers = pd.DataFrame({"user_id": ["alice"], "score": [92.0]})

    result = dr.execute(["answers"], inputs={"raw_answers": raw_answers})

    assert result["answers"].equals(raw_answers)


def test_pandera_schema_fails_on_out_of_range_score(dr: driver.Driver) -> None:
    raw_answers = pd.DataFrame({"user_id": ["alice"], "score": [120.0]})

    with pytest.raises(DataValidationError):
        dr.execute(["answers"], inputs={"raw_answers": raw_answers})
