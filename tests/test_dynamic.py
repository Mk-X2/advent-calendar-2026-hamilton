import pandas as pd
import pytest

from advent_calendar_2026_hamilton.dynamic.run import build_driver


@pytest.fixture
def sales() -> pd.DataFrame:
    return pd.DataFrame({"a": [1, 2, 3, 4], "b": [10, 20, 30, 40]})


def _rolling_mean_nodes(windows: list[int]) -> list[str]:
    return sorted(
        v.name
        for v in build_driver(windows).list_available_variables()
        if v.name.startswith("rolling_mean")
    )


def test_resolve_creates_nodes_from_config() -> None:
    assert _rolling_mean_nodes([2]) == ["rolling_mean_2"]
    assert _rolling_mean_nodes([2, 3]) == ["rolling_mean_2", "rolling_mean_3"]


def test_rolling_mean_uses_window_from_config(sales: pd.DataFrame) -> None:
    result = build_driver([2]).execute(["rolling_mean_2"], inputs={"sales": sales})

    assert result["rolling_mean_2"].tolist()[1:] == [16.5, 27.5, 38.5]


def test_parallelizable_fans_out_per_store(sales: pd.DataFrame) -> None:
    dr = build_driver([2])

    two = dr.execute(["total_by_store"], inputs={"sales": sales})
    one = dr.execute(["total_by_store"], inputs={"sales": sales[["a"]]})

    assert two["total_by_store"].to_dict() == {"a": 10.0, "b": 100.0}
    assert one["total_by_store"].to_dict() == {"a": 10.0}
