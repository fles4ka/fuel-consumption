from dataclasses import dataclass
from typing import Literal

# Диапазоны 313 автомобилей обучающей выборки Auto MPG.
CylinderCount = Literal[3, 4, 5, 6, 8]
MIN_HP, MAX_HP = 46, 230
MIN_WEIGHT_KG, MAX_WEIGHT_KG = 731.64, 2331.46
MIN_YEAR, MAX_YEAR = 1970, 1982


@dataclass(frozen=True)
class VehicleFeatures:
    cylinders: int
    horsepower: float
    weight_kg: float
    model_year: int

    def as_dict(self) -> dict[str, int | float]:
        return {
            "cylinders": self.cylinders,
            "horsepower": self.horsepower,
            "weight_kg": self.weight_kg,
            "model_year": self.model_year,
        }
