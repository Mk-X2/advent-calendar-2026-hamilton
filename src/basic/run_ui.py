"""基本(Hamilton UI 版): run.py と同じ実行をして、DAG と実行結果を UI に送る。

run.py との違いは、HamiltonTracker を adapter に足していることだけ。
"""

import argparse

from hamilton import driver
from hamilton_sdk import adapters

from basic import dataflow


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project-id", type=int, required=True, help="UI で作ったプロジェクトの ID"
    )
    parser.add_argument("--username", required=True, help="UI で入力したユーザー名")
    args = parser.parse_args()

    # 送信先のプロジェクトと、UI 上での DAG の名前を指定する。
    tracker = adapters.HamiltonTracker(
        project_id=args.project_id,
        username=args.username,
        dag_name="basic",
    )

    # dataflow.py の関数からデータフロー(DAG)を組み立てる。
    dr = driver.Builder().with_modules(dataflow).with_adapters(tracker).build()

    # 欲しいノードの名前と、入力の値を渡して実行する。
    result = dr.execute(["total"], inputs={"value": 3})
    print(result)


if __name__ == "__main__":
    main()
