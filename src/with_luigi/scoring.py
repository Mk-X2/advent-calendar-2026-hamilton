"""QuestionStats タスクの中身: 問題ごとの正答率と平均回答時間を求める。

cleaning.py にも mean_seconds があるが、タスクごとに Driver が別なので衝突しない。
入力は answers(CleanAnswers が出力した表)。
"""

import pandas as pd


def correct_rate(answers: pd.DataFrame) -> pd.Series:
    """問題ごとの正答率。"""
    return answers.groupby("question_id")["correct"].mean()


def mean_seconds(answers: pd.DataFrame) -> pd.Series:
    """問題ごとの平均回答時間(秒)。"""
    return answers.groupby("question_id")["seconds"].mean()


def question_stats(correct_rate: pd.Series, mean_seconds: pd.Series) -> pd.DataFrame:
    """正答率と平均回答時間を 1 つの表にまとめる。"""
    return pd.DataFrame(
        {"correct_rate": correct_rate, "mean_seconds": mean_seconds}
    ).reset_index()
