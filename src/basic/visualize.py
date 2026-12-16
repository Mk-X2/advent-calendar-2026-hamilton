"""基本(Graphviz 版): データフローを実行せずに、DAG を画像にする。

Graphviz 本体(dot コマンド)が必要。macOS なら brew install graphviz で入る。
"""

from pathlib import Path

from hamilton import driver

from basic import dataflow

OUTPUT_DIR = Path("images")


def main() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)

    # run.py と同じ Driver。execute() は呼ばないので、関数は実行されない。
    dr = driver.Builder().with_modules(dataflow).build()

    # DAG 全体を画像にする。deduplicate_inputs で、入力 value を 1 つにまとめて描く。
    dr.display_all_functions(str(OUTPUT_DIR / "basic_all.png"), deduplicate_inputs=True)

    # total を求めるときに実行されるノードだけを画像にする。
    dr.visualize_execution(
        ["total"],
        str(OUTPUT_DIR / "basic_total.png"),
        inputs={"value": 3},
        deduplicate_inputs=True,
    )


if __name__ == "__main__":
    main()
