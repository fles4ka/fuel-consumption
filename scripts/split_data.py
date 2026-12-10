import csv
from pathlib import Path
from random import Random


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def write_rows(path: Path, header: list[str], rows: list[list[str]]) -> None:
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def main() -> None:
    with (DATA_DIR / "fuel_consumption.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        reader = csv.reader(file)
        header = next(reader)
        rows = list(reader)

    Random(42).shuffle(rows)
    train_size = int(len(rows) * 0.8)
    train_rows = rows[:train_size]
    test_rows = rows[train_size:]

    write_rows(DATA_DIR / "train.csv", header, train_rows)
    write_rows(DATA_DIR / "test.csv", header, test_rows)

    print(f"Всего автомобилей: {len(rows)}")
    print(f"Для обучения (train.csv): {len(train_rows)}")
    print(f"Для проверки (test.csv): {len(test_rows)}")


if __name__ == "__main__":
    main()