"""Luigi のタスク定義。

タスクの分割、出力ファイル、完了の判定は Luigi が担当する。
タスクの中の計算は Hamilton が担当する。
"""

from abc import abstractmethod
from pathlib import Path
from types import ModuleType
from typing import Any, ClassVar

import luigi
import pandas as pd
from hamilton import driver
from luigi.util import requires

from with_luigi import cleaning, scoring


class HamiltonTask(luigi.Task):
    """Hamilton のノードを 1 つ計算して、CSV に保存するタスクの抽象基底クラス。

    出力先は output_dir/task_namespace/ノード名.csv に揃う。
    """

    output_dir = luigi.Parameter()

    dataflow: ClassVar[ModuleType]
    node: str

    @abstractmethod
    def dataflow_inputs(self) -> dict[str, Any]:
        """Hamilton のデータフローに渡す入力。"""

    def output(self) -> luigi.LocalTarget:
        path = Path(self.output_dir) / self.task_namespace / f"{self.node}.csv"
        return luigi.LocalTarget(str(path))

    def run(self) -> None:
        dr = driver.Builder().with_modules(self.dataflow).build()
        result = dr.execute([self.node], inputs=self.dataflow_inputs())[self.node]
        with self.output().open("w") as f:
            result.to_csv(f, index=False)


class CleanAnswers(HamiltonTask):
    """回答が速すぎるユーザーの解答を取り除く。"""

    task_namespace = "cleaning"
    dataflow = cleaning
    node = "cleaned_answers"

    answers_path = luigi.Parameter()
    min_seconds = luigi.FloatParameter(default=3.0)

    def dataflow_inputs(self) -> dict[str, Any]:
        return {
            "answers": pd.read_csv(self.answers_path),
            "min_seconds": self.min_seconds,
        }


# @requires が、CleanAnswers への依存と、そのパラメータの受け渡しを引き受ける。
@requires(CleanAnswers)
class QuestionStats(HamiltonTask):
    """問題ごとの正答率と平均解答時間を求める。"""

    task_namespace = "scoring"
    dataflow = scoring
    node = "question_stats"

    def dataflow_inputs(self) -> dict[str, Any]:
        return {"answers": pd.read_csv(self.input().path)}
