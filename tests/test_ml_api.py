from fastapi.testclient import TestClient

from fuel_consumption.ml_api import app

client = TestClient(app)


def test_health_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_model_info_describes_inputs_and_output() -> None:
    response = client.get("/model-info")

    assert response.status_code == 200
    info = response.json()
    assert info["name"] == "RandomForestRegressor"
    assert info["version"] == "1.0.0"
    assert [feature["name"] for feature in info["features"]] == [
        "cylinders",
        "horsepower",
        "weight_kg",
        "model_year",
    ]
    assert info["prediction_unit"] == "л/100 км"


def test_predict_returns_fuel_consumption() -> None:
    response = client.post(
        "/predict",
        json={
            "cylinders": 8,
            "horsepower": 130,
            "weight_kg": 1589.39,
            "model_year": 1970,
        },
    )

    assert response.status_code == 200
    prediction = response.json()["liters_per_100_km"]
    assert isinstance(prediction, (int, float))
    assert prediction > 0


def test_predict_rejects_negative_weight() -> None:
    response = client.post(
        "/predict",
        json={
            "cylinders": 8,
            "horsepower": 130,
            "weight_kg": -100,
            "model_year": 1970,
        },
    )

    assert response.status_code == 422
    errors = response.json()["detail"]
    assert any(error["loc"] == ["body", "weight_kg"] for error in errors)
