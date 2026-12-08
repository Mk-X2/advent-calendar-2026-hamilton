"""サンプルのデータフローを名前を指定して実行する。"""

import argparse
from collections.abc import Callable
from dataclasses import dataclass

import pandas as pd
from hamilton import base, driver

from advent_calendar_2026_hamilton.dataflows import basic, decorators, features


@dataclass(frozen=True)
class Tracking:
    """Hamilton UI への送信先。UI 上で作成したプロジェクトを指す。"""

    project_id: int
    username: str


def new_builder(
    dag_name: str, tracking: Tracking | None, tags: dict[str, str] | None = None
) -> driver.Builder:
    """Builder を作る。tracking があれば Hamilton UI に DAG と実行結果を送る。"""
    builder = driver.Builder()
    if tracking is None:
        return builder
    # UI を使わない実行では SDK を読み込まない。
    from hamilton_sdk import adapters

    tracker = adapters.HamiltonTracker(
        project_id=tracking.project_id,
        username=tracking.username,
        dag_name=dag_name,
        tags={"sample": dag_name, **(tags or {})},
    )
    return builder.with_adapters(tracker)


def run_basic(tracking: Tracking | None = None) -> None:
    """基本: 関数名がノード、引数名が依存になる。"""
    dr = new_builder("basic", tracking).with_modules(basic).build()
    result = dr.execute(["doubled", "squared", "total"], inputs={"value": 3})
    print(result)


def run_features(tracking: Tracking | None = None) -> None:
    """pandas の特徴量作成: 結果を 1 つの DataFrame にまとめる。"""
    dr = (
        new_builder("features", tracking)
        .with_modules(features)
        .with_adapters(base.PandasDataFrameResult())
        .build()
    )
    result = dr.execute(
        [
            "quantity",
            "unit_price",
            "revenue",
            "revenue_zero_mean",
            "revenue_share",
            "revenue_rolling_mean",
        ],
        inputs={
            "quantity": pd.Series([2, 1, 4, 3, 5]),
            "unit_price": pd.Series([100, 250, 80, 120, 60]),
        },
    )
    print(result.to_string())


def run_decorators(tracking: Tracking | None = None) -> None:
    """デコレータ: 設定を変えて同じデータフローを 2 回実行する。"""
    scores = pd.Series(
        [92, 78, 65, 88, 54], index=["alice", "bob", "carol", "dave", "eve"]
    )
    for grading in ("strict", "lenient"):
        dr = (
            new_builder("decorators", tracking, tags={"grading": grading})
            .with_modules(decorators)
            .with_config({"grading": grading})
            .build()
        )
        result = dr.execute(["top_3", "passed", "pass_rate"], inputs={"scores": scores})
        print(f"--- grading={grading}")
        print(result["top_3"])
        print(result["passed"])
        print(f"pass_rate={result['pass_rate']}")


SAMPLES: dict[str, Callable[[Tracking | None], None]] = {
    "basic": run_basic,
    "features": run_features,
    "decorators": run_decorators,
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sample", choices=sorted(SAMPLES), help="実行するサンプル")
    parser.add_argument(
        "--project-id",
        type=int,
        help="Hamilton UI のプロジェクト ID。指定すると DAG と実行結果を UI に送る",
    )
    parser.add_argument(
        "--username",
        help="Hamilton UI のユーザー名(--project-id と一緒に指定する)",
    )
    args = parser.parse_args()
    if (args.project_id is None) != (args.username is None):
        parser.error("--project-id と --username は両方指定してください")
    tracking = (
        Tracking(project_id=args.project_id, username=args.username)
        if args.project_id is not None
        else None
    )
    SAMPLES[args.sample](tracking)


if __name__ == "__main__":
    main()
