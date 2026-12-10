import requests


class FuelApiClient:
    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")

    def predict(
        self,
        cylinders: int,
        horsepower: float,
        weight_kg: float,
        model_year: int,
    ) -> float:
        response = requests.post(
            f"{self.base_url}/predict",
            json={
                "cylinders": cylinders,
                "horsepower": horsepower,
                "weight_kg": weight_kg,
                "model_year": model_year,
            },
            timeout=10,
        )
        response.raise_for_status()
        return float(response.json()["liters_per_100_km"])
