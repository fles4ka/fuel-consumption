from dataclasses import dataclass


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
