import pickle
from functools import lru_cache
from pathlib import Path

from sklearn.ensemble import RandomForestRegressor


MODEL_PATH = Path(__file__).resolve().parents[2] / "models" / "fuel_model.pkl"


@lru_cache(maxsize=1)
def load_model() -> RandomForestRegressor:
    with MODEL_PATH.open("rb") as file:
        model = pickle.load(file)

    if not isinstance(model, RandomForestRegressor):
        raise TypeError("Файл должен содержать модель RandomForestRegressor")

    return model