"""Luigi との併用: 出力ファイルが残っているタスクは実行されない。"""

from pathlib import Path
from tempfile import TemporaryDirectory

import luigi
import pandas as pd

from with_luigi.tasks import HamiltonTask, QuestionStats

ANSWERS = pd.DataFrame(
    {
        "user_id": ["alice", "alice", "bob", "bob", "carol", "carol"],
        "question_id": ["q1", "q2", "q1", "q2", "q1", "q2"],
        "correct": [1, 0, 1, 1, 0, 0],
        # carol は 1 問 1 秒ほどで答えているので、集計から除かれる。
        "seconds": [12.0, 30.0, 18.0, 42.0, 1.0, 1.2],
    }
)


def main() -> None:
    executed: list[str] = []

    @HamiltonTask.event_handler(luigi.Event.SUCCESS)
    def record(task: luigi.Task) -> None:
        executed.append(task.task_family)

    with TemporaryDirectory() as tmp:
        answers_path = Path(tmp) / "answers.csv"
        ANSWERS.to_csv(answers_path, index=False)

        task = QuestionStats(
            output_dir=str(Path(tmp) / "data"), answers_path=str(answers_path)
        )

        def run(label: str) -> None:
            executed.clear()
            if not luigi.build([task], local_scheduler=True, log_level="WARNING"):
                raise RuntimeError("パイプラインの実行に失敗しました")
            print(f"--- {label}: 実行されたタスク={executed}")

        run("1 回目")
        run("2 回目")

        Path(task.output().path).unlink()
        run("question_stats.csv を削除")

        for path in sorted((Path(tmp) / "data").rglob("*.csv")):
            print(f"--- {path.relative_to(tmp)}")
            print(path.read_text())


if __name__ == "__main__":
    main()
