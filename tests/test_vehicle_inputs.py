import pytest
from fastapi.testclient import TestClient
from flask import Flask

from fuel_consumption.ml_api import app
from fuel_consumption.web.forms import PredictionForm

client = TestClient(app)
web = Flask(__name__)
web.config["WTF_CSRF_ENABLED"] = False


@pytest.mark.parametrize(
    ("field", "value"),
    [
        ("model_year", 1000),
        ("model_year", 1983),
        ("model_year", 1970.5),
        ("cylinders", 7),
        ("cylinders", 100),
        ("weight_kg", 731.63),
        ("weight_kg", 2331.47),
        ("horsepower", 45),
        ("horsepower", 231),
    ],
)
def test_invalid_vehicle_rejected_by_form_and_api(field: str, value: float) -> None:
    data = {"cylinders": 8, "horsepower": 130, "weight_kg": 1589.39, "model_year": 1970}
    data[field] = value
    with web.test_request_context("/", method="POST", data=data):
        form = PredictionForm()
        assert not form.validate_on_submit()
        assert field in form.errors
    response = client.post("/predict", json=data)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


@pytest.mark.parametrize("values", [(3, 46, 731.64, 1970), (8, 230, 2331.46, 1982)])
def test_limits_are_inclusive(values: tuple[int, int, float, int]) -> None:
    data = dict(zip(("cylinders", "horsepower", "weight_kg", "model_year"), values, strict=True))
    with web.test_request_context("/", method="POST", data=data):
        assert PredictionForm().validate_on_submit()
    assert client.post("/predict", json=data).status_code == 200
