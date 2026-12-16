import logging

import pandas as pd
import pytest
from hamilton.data_quality.base import DataValidationError

from advent_calendar_2026_hamilton.validation.run import build_driver


def _frame(**columns: list[float | None]) -> pd.DataFrame:
    """スキーマを満たす 2 行のデータ。columns で列を上書きする。"""
    valid: dict[str, list[float | None]] = {
        "age": [0.1, 0.2],
        "bmi": [0.1, 0.2],
        "target": [100.0, 200.0],
    }
    return pd.DataFrame(valid | columns)


def test_diabetes_dataset_passes_validation() -> None:
    result = build_driver().execute(["raw_data", "target"])

    assert len(result["raw_data"]) == 442
    assert result["target"].equals(result["raw_data"]["target"])


def test_valid_frame_passes_validation() -> None:
    result = build_driver().execute(["target"], overrides={"raw_data_raw": _frame()})

    assert result["target"].tolist() == [100.0, 200.0]


@pytest.mark.parametrize(
    "broken",
    [
        _frame(age=[0.1, 2.0]),
        _frame(bmi=[0.1, None]),
        _frame(target=[-1.0, 200.0]),
        _frame().drop(columns="bmi"),
    ],
    ids=["age_out_of_range", "bmi_null", "target_negative", "bmi_missing"],
)
def test_invalid_raw_data_fails(broken: pd.DataFrame) -> None:
    with pytest.raises(DataValidationError):
        build_driver().execute(["raw_data"], overrides={"raw_data_raw": broken})


def test_invalid_target_only_warns(caplog: pytest.LogCaptureFixture) -> None:
    broken = _frame(target=[-1.0, 200.0])

    with caplog.at_level(logging.WARNING):
        result = build_driver().execute(["target"], overrides={"raw_data": broken})

    assert result["target"].tolist() == [-1.0, 200.0]
    assert "[target:pandera_schema_validator] validator failed" in caplog.text
