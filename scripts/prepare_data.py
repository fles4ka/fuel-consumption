import csv
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]
SOURCE = PROJECT_DIR / "data" / "auto-mpg.data"
OUTPUT = PROJECT_DIR / "data" / "fuel_consumption.csv"
KG_PER_POUND = 0.45359237


def main() -> None:
    saved = 0
    skipped = 0

    with (
        SOURCE.open(encoding="utf-8") as source,
        OUTPUT.open("w", encoding="utf-8", newline="") as output,
    ):
        writer = csv.writer(output)
        writer.writerow(["cylinders", "horsepower", "weight_kg", "model_year", "mpg"])

        for line in source:
            if not line.strip():
                continue

            # Первые восемь полей — числа, дальше идёт название автомобиля.
            fields = line.split(maxsplit=8)
            mpg, cylinders, _, horsepower, weight_lb, _, year, _, _ = fields

            if horsepower == "?":
                skipped += 1
                continue

            weight_kg = round(float(weight_lb) * KG_PER_POUND, 2)
            writer.writerow(
                [int(cylinders), float(horsepower), weight_kg, 1900 + int(year), float(mpg)]
            )
            saved += 1

    print(f"Всего исходных записей: {saved + skipped}")
    print(f"Пропущено строк без мощности: {skipped}")
    print(f"Подготовлено для обучения: {saved}")


if __name__ == "__main__":
    main()