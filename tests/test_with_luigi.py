from collections.abc import Iterator
from pathlib import Path

import luigi
import pandas as pd
import pytest

from with_luigi import cleaning, scoring
from with_luigi.run import ANSWERS
from with_luigi.tasks import HamiltonTask, QuestionStats


@pytest.fixture
def executed() -> Iterator[list[str]]:
    """実行されたタスクの名前。"""
    names: list[str] = []

    @HamiltonTask.event_handler(luigi.Event.SUCCESS)
    def record(task: luigi.Task) -> None:
        names.append(task.task_family)

    yield names
    HamiltonTask.remove_event_handler(luigi.Event.SUCCESS, record)


@pytest.fixture
def task(tmp_path: Path) -> QuestionStats:
    answers_path = tmp_path / "answers.csv"
    ANSWERS.to_csv(answers_path, index=False)
    return QuestionStats(
        output_dir=str(tmp_path / "data"), answers_path=str(answers_path)
    )


def _build(task: luigi.Task) -> bool:
    return bool(luigi.build([task], local_scheduler=True, log_level="WARNING"))


def test_hamilton_task_requires_dataflow_inputs() -> None:
    class Incomplete(HamiltonTask):
        dataflow = scoring
        node = "question_stats"

    with pytest.raises(TypeError, match="dataflow_inputs"):
        Incomplete(output_dir="data")  # type: ignore[abstract]


def test_careless_users() -> None:
    mean_seconds = pd.Series({"alice": 21.0, "carol": 1.1})

    assert cleaning.careless_users(mean_seconds, min_seconds=3.0) == ["carol"]


def test_correct_rate() -> None:
    answers = pd.DataFrame({"question_id": ["q1", "q1"], "correct": [1, 0]})

    assert scoring.correct_rate(answers).to_dict() == {"q1": 0.5}


def test_pipeline_writes_files_by_namespace(task: QuestionStats) -> None:
    assert _build(task)

    output_dir = Path(task.output_dir)
    assert (output_dir / "cleaning" / "cleaned_answers.csv").exists()
    result = pd.read_csv(output_dir / "scoring" / "question_stats.csv")
    assert result["correct_rate"].tolist() == [1.0, 0.5]
    assert result["mean_seconds"].tolist() == [15.0, 36.0]


def test_only_tasks_without_output_are_executed(
    task: QuestionStats, executed: list[str]
) -> None:
    assert _build(task)
    assert executed == ["cleaning.CleanAnswers", "scoring.QuestionStats"]

    executed.clear()
    assert _build(task)
    assert executed == []

    Path(task.output().path).unlink()
    assert _build(task)
    assert executed == ["scoring.QuestionStats"]
