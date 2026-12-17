from hamilton import driver

from basic import dataflow as basic


def test_doubled() -> None:
    assert basic.doubled(3) == 6


def test_squared() -> None:
    assert basic.squared(3) == 9


def test_cubed() -> None:
    assert basic.cubed(3) == 27


def test_total() -> None:
    assert basic.total(doubled=6, squared=9) == 15


def test_driver_executes_dataflow() -> None:
    dr = driver.Builder().with_modules(basic).build()

    result = dr.execute(["total"], inputs={"value": 3})

    assert result == {"total": 15}
