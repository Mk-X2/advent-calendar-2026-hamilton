from hamilton import driver

from advent_calendar_2026_hamilton import dataflow


def main() -> None:
    dr = driver.Builder().with_modules(dataflow).build()
    result = dr.execute(["doubled", "squared", "total"], inputs={"value": 3})
    print(result)


if __name__ == "__main__":
    main()
