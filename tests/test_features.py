import pandas as pd
import pytest
from hamilton import base, driver

from advent_calendar_2026_hamilton.features import dataflow as features


@pytest.fixture
def quantity() -> pd.Series:
    return pd.Series([2, 1, 4])


@pytest.fixture
def unit_price() -> pd.Series:
    return pd.Series([100, 250, 50])


def test_revenue(quantity: pd.Series, unit_price: pd.Series) -> None:
    result = features.revenue(quantity, unit_price)

    pd.testing.assert_series_equal(result, pd.Series([200, 250, 200]))


def test_revenue_mean() -> None:
    assert features.revenue_mean(pd.Series([100, 200, 300])) == 200.0


def test_revenue_zero_mean() -> None:
    result = features.revenue_zero_mean(pd.Series([100, 200, 300]), 200.0)

    pd.testing.assert_series_equal(result, pd.Series([-100.0, 0.0, 100.0]))


def test_revenue_share_sums_to_one() -> None:
    result = features.revenue_share(pd.Series([100, 300]))

    pd.testing.assert_series_equal(result, pd.Series([0.25, 0.75]))


def test_revenue_rolling_mean() -> None:
    result = features.revenue_rolling_mean(pd.Series([10, 20, 30, 40]), window=2)

    pd.testing.assert_series_equal(result, pd.Series([float("nan"), 15.0, 25.0, 35.0]))


def test_driver_builds_dataframe(quantity: pd.Series, unit_price: pd.Series) -> None:
    dr = (
        driver.Builder()
        .with_modules(features)
        .with_adapters(base.PandasDataFrameResult())
        .build()
    )

    result = dr.execute(
        ["revenue", "revenue_zero_mean"],
        inputs={"quantity": quantity, "unit_price": unit_price},
    )

    assert list(result.columns) == ["revenue", "revenue_zero_mean"]
    assert result["revenue"].tolist() == [200, 250, 200]
    assert result["revenue_zero_mean"].sum() == pytest.approx(0.0)


def test_driver_overrides_window_input(
    quantity: pd.Series, unit_price: pd.Series
) -> None:
    dr = driver.Builder().with_modules(features).build()

    result = dr.execute(
        ["revenue_rolling_mean"],
        inputs={"quantity": quantity, "unit_price": unit_price, "window": 2},
    )

    assert result["revenue_rolling_mean"].tolist()[1:] == [225.0, 225.0]
