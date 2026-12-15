"""キャッシュ: ファイルの読み書きは毎回行い、計算は前回と同じなら結果を再利用する。"""

from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd
from hamilton import driver
from hamilton.caching.adapter import CachingEventType

from advent_calendar_2026_hamilton.caching import dataflow


def build_driver(cache_dir: Path) -> driver.Driver:
    return (
        driver.Builder()
        .with_modules(dataflow)
        # path を省略すると、カレントディレクトリの .hamilton_cache に保存される。
        .with_cache(
            path=cache_dir,
            # キャッシュが見るのは引数(ここではパスの文字列)とコードだけで、
            # ファイルの中身や有無は見ない。既定のままでは、入力の CSV を更新しても
            # 読み直されず、出力の CSV を消しても作り直されないので、毎回実行させる。
            default_loader_behavior="recompute",
            default_saver_behavior="recompute",
        )
        .build()
    )


def executed_nodes(dr: driver.Driver) -> list[str]:
    """直近の execute() で、キャッシュを使わず実際に実行されたノードの名前。"""
    logs = dr.cache.logs(dr.cache.last_run_id, level="debug")
    return sorted(
        name
        for name, events in logs.items()
        # @dataloader は sales.loader(読み込み)と sales(データの取り出し)の
        # 2 ノードになるので、sales だけを数える。
        if not name.endswith(".loader")
        and any(e.event_type is CachingEventType.EXECUTE_NODE for e in events)
    )


def main() -> None:
    sales = pd.DataFrame({"tokyo": [120, 135, 150], "osaka": [80, 95, 70]})

    # 何度動かしても同じ結果になるように、キャッシュもファイルも一時フォルダに置く。
    with TemporaryDirectory() as tmp:
        sales_path = Path(tmp) / "sales.csv"
        report_path = Path(tmp) / "report.csv"

        def run(label: str, tax_rate: float) -> None:
            # 毎回 Driver を作り直しても、キャッシュはディスクにあるので引き継がれる。
            dr = build_driver(Path(tmp) / "cache")
            dr.execute(
                ["report"],
                inputs={
                    "sales_path": str(sales_path),
                    "tax_rate": tax_rate,
                    "report_path": str(report_path),
                },
            )
            print(f"--- {label}: 実行されたノード={executed_nodes(dr)}")

        sales.to_csv(sales_path, index=False)
        run("1 回目", tax_rate=0.10)
        run("同じ入力", tax_rate=0.10)
        run("tax_rate を変更", tax_rate=0.08)

        report_path.unlink()
        run("report.csv を削除", tax_rate=0.08)

        sales.assign(nagoya=[60, 55, 75]).to_csv(sales_path, index=False)
        run("sales.csv を更新", tax_rate=0.08)
        print(report_path.read_text())


if __name__ == "__main__":
    main()
