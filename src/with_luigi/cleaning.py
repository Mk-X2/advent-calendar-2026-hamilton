"""CleanAnswers タスクの中身: 回答が速すぎるユーザーの回答を取り除く。

入力は answers(1 行が 1 回答の表。列は user_id、question_id、correct、seconds)。
"""

import pandas as pd


def mean_seconds(answers: pd.DataFrame) -> pd.Series:
    """ユーザーごとの平均回答時間(秒)。"""
    return answers.groupby("user_id")["seconds"].mean()


def careless_users(mean_seconds: pd.Series, min_seconds: float) -> list[str]:
    """平均回答時間が min_seconds 秒より短いユーザー。"""
    return mean_seconds[mean_seconds < min_seconds].index.tolist()


def cleaned_answers(answers: pd.DataFrame, careless_users: list[str]) -> pd.DataFrame:
    """careless_users を除いた回答。"""
    return answers[~answers["user_id"].isin(careless_users)]
