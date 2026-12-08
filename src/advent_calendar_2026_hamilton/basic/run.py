"""基本: 関数名がノード、引数名が依存になる。"""

from hamilton import driver

from advent_calendar_2026_hamilton.basic import dataflow


def main() -> None:
    # dataflow.py の関数からデータフロー(DAG)を組み立てる。
    dr = driver.Builder().with_modules(dataflow).build()

    # 欲しいノードの名前と、入力の値を渡して実行する。
    result = dr.execute(["doubled", "squared", "total"], inputs={"value": 3})
    print(result)


if __name__ == "__main__":
    main()
