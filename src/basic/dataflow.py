"""Hamilton のデータフロー定義。

関数名がノード名、引数名が依存するノード(または入力)名になる。
"""


def doubled(value: int) -> int:
    """入力 value を 2 倍にする。"""
    return value * 2


def squared(value: int) -> int:
    """入力 value を 2 乗する。"""
    return value**2


def total(doubled: int, squared: int) -> int:
    """doubled と squared の合計。"""
    return doubled + squared


def cubed(value: int) -> int:
    """入力 value を 3 乗する。total は依存しないので、total だけなら実行されない。"""
    return value**3
