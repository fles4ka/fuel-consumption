import pytest
from fastapi.testclient import TestClient
from flask import Flask

from fuel_consumption.ml_api import app
from fuel_consumption.web.forms import PredictionForm

client = TestClient(app)
web = Flask(__name__)
web.config["WTF_CSRF_ENABLED"] = False


@pytest.mark.parametrize("field", ["cylinders", "horsepower", "weight_kg", "model_year"])
@pytest.mark.parametrize("value", [0, -1, "abc", "", None, True])
def test_invalid_vehicle_rejected_by_form_and_api(field: str, value: object) -> None:
    data: dict[str, object] = {
        "cylinders": 8,
        "horsepower": 130,
        "weight_kg": 1589.39,
        "model_year": 1970,
    }
    data[field] = value
    with web.test_request_context("/", method="POST", data=data):
        form = PredictionForm()
        assert not form.validate_on_submit()
        assert field in form.errors
    response = client.post("/predict", json=data)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["body", field]


@pytest.mark.parametrize("field", ["cylinders", "model_year"])
def test_integer_fields_reject_fractions(field: str) -> None:
    data = {"cylinders": 8, "horsepower": 130, "weight_kg": 1589.39, "model_year": 1970}
    data[field] = 3.5
    with web.test_request_context("/", method="POST", data=data):
        assert not PredictionForm().validate_on_submit()
    assert client.post("/predict", json=data).status_code == 422


@pytest.mark.parametrize(
    "values", [(8, 130, 1589.39, 1970), (12, 550.5, 2450.75, 2025), (2, 35, 510, 1960)]
)
def test_positive_vehicle_inputs(values: tuple[int, float, float, int]) -> None:
    data = dict(zip(("cylinders", "horsepower", "weight_kg", "model_year"), values, strict=True))
    with web.test_request_context("/", method="POST", data=data):
        assert PredictionForm().validate_on_submit()
    assert client.post("/predict", json=data).status_code == 200
