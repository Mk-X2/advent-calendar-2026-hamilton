from pathlib import Path

import pandas as pd

from advent_calendar_2026_hamilton.caching.run import build_driver, executed_nodes

ALL_NODES = ["daily_total", "report", "sales", "taxed_total"]


def _run(tmp_path: Path, sales: list[int], tax_rate: float) -> list[str]:
    """新しい Driver で report まで実行し、実際に実行されたノードを返す。"""
    sales_path = tmp_path / "sales.csv"
    pd.DataFrame({"a": sales}).to_csv(sales_path, index=False)
    dr = build_driver(tmp_path / "cache")
    dr.execute(
        ["report"],
        inputs={
            "sales_path": str(sales_path),
            "tax_rate": tax_rate,
            "report_path": str(tmp_path / "report.csv"),
        },
    )
    return executed_nodes(dr)


def _report(tmp_path: Path) -> list[float]:
    return pd.read_csv(tmp_path / "report.csv")["taxed_total"].tolist()


def test_first_run_executes_all_nodes(tmp_path: Path) -> None:
    assert _run(tmp_path, [100], 0.5) == ALL_NODES
    assert _report(tmp_path) == [150.0]


def test_same_inputs_execute_only_io_across_drivers(tmp_path: Path) -> None:
    _run(tmp_path, [100], 0.5)

    assert _run(tmp_path, [100], 0.5) == ["report", "sales"]


def test_changed_tax_rate_reuses_daily_total(tmp_path: Path) -> None:
    _run(tmp_path, [100], 0.5)

    assert _run(tmp_path, [100], 0.25) == ["report", "sales", "taxed_total"]
    assert _report(tmp_path) == [125.0]


def test_updated_sales_file_is_read_again(tmp_path: Path) -> None:
    _run(tmp_path, [100], 0.5)

    # パスは同じまま、中身だけが変わる。
    assert _run(tmp_path, [200], 0.5) == ALL_NODES
    assert _report(tmp_path) == [300.0]


def test_deleted_report_is_written_again(tmp_path: Path) -> None:
    _run(tmp_path, [100], 0.5)
    (tmp_path / "report.csv").unlink()

    assert _run(tmp_path, [100], 0.5) == ["report", "sales"]
    assert _report(tmp_path) == [150.0]
