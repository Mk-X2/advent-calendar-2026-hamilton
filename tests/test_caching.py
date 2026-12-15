from pathlib import Path

import pandas as pd

from advent_calendar_2026_hamilton.caching.run import build_driver, executed_nodes


def _run(tmp_path: Path, sales: list[int], tax_rate: float) -> list[str]:
    """新しい Driver で report まで実行し、実際に実行されたノードを返す。"""
    dr = build_driver(tmp_path / "cache")
    dr.execute(
        ["report"],
        inputs={
            "sales": pd.DataFrame({"a": sales}),
            "tax_rate": tax_rate,
            "report_path": str(tmp_path / "report.csv"),
        },
    )
    return executed_nodes(dr)


def test_first_run_executes_all_nodes(tmp_path: Path) -> None:
    assert _run(tmp_path, [100], 0.5) == ["daily_total", "report", "taxed_total"]


def test_same_inputs_reuse_cache_across_drivers(tmp_path: Path) -> None:
    _run(tmp_path, [100], 0.5)

    # report は @cache(behavior="recompute") なので毎回実行される。
    assert _run(tmp_path, [100], 0.5) == ["report"]


def test_only_nodes_affected_by_changed_input_are_executed(tmp_path: Path) -> None:
    _run(tmp_path, [100], 0.5)

    assert _run(tmp_path, [100], 0.25) == ["report", "taxed_total"]
    assert _run(tmp_path, [200], 0.25) == ["daily_total", "report", "taxed_total"]


def test_deleted_report_is_written_again(tmp_path: Path) -> None:
    _run(tmp_path, [100], 0.5)
    report = tmp_path / "report.csv"
    report.unlink()

    _run(tmp_path, [100], 0.5)

    assert pd.read_csv(report)["taxed_total"].tolist() == [150.0]
