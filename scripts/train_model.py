import csv
import pickle
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error

from fuel_consumption.units import mpg_to_liters_per_100_km


PROJECT_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_DIR / "data"
MODEL_PATH = PROJECT_DIR / "models" / "fuel_model.pkl"
FEATURES = ("cylinders", "horsepower", "weight_kg", "model_year")


def read_dataset(path: Path) -> tuple[list[list[float]], list[float]]:
    features: list[list[float]] = []
    targets: list[float] = []

    with path.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            features.append([float(row[name]) for name in FEATURES])
            targets.append(mpg_to_liters_per_100_km(float(row["mpg"])))

    return features, targets


def main() -> None:
    train_features, train_targets = read_dataset(DATA_DIR / "train.csv")
    test_features, test_targets = read_dataset(DATA_DIR / "test.csv")

    model = RandomForestRegressor(n_estimators=100, random_state=42)
    model.fit(train_features, train_targets)

    predictions = model.predict(test_features)
    error = mean_absolute_error(test_targets, predictions)

    MODEL_PATH.parent.mkdir(exist_ok=True)
    with MODEL_PATH.open("wb") as file:
        pickle.dump(model, file)

    print(f"Автомобилей для обучения: {len(train_targets)}")
    print(f"Автомобилей для проверки: {len(test_targets)}")
    print(f"Средняя абсолютная ошибка (MAE): {error:.2f} л/100 км")
    print(f"Первый автомобиль из тестовой выборки:")
    print(f"  Фактический расход: {test_targets[0]:.2f} л/100 км")
    print(f"  Прогноз модели: {predictions[0]:.2f} л/100 км")
    print(f"Модель сохранена: {MODEL_PATH.relative_to(PROJECT_DIR)}")


if __name__ == "__main__":
    main()