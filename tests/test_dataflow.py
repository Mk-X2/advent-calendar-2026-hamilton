from hamilton import driver

from advent_calendar_2026_hamilton import dataflow


def test_doubled() -> None:
    assert dataflow.doubled(3) == 6


def test_squared() -> None:
    assert dataflow.squared(3) == 9


def test_total() -> None:
    assert dataflow.total(doubled=6, squared=9) == 15


def test_driver_executes_dataflow() -> None:
    dr = driver.Builder().with_modules(dataflow).build()

    result = dr.execute(["total"], inputs={"value": 3})

    assert result == {"total": 15}
