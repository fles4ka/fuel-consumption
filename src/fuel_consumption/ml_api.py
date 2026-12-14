import logging

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from fuel_consumption.model_repository import load_model

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
app = FastAPI(title="Прогноз расхода топлива", version="1.0.0")


class FeatureInfo(BaseModel):
    name: str
    type: str
    unit: str


class ModelInfo(BaseModel):
    name: str
    version: str
    features: list[FeatureInfo]
    prediction_unit: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/model-info")
def model_info() -> ModelInfo:
    return ModelInfo(
        name="RandomForestRegressor",
        version="1.0.0",
        features=[
            FeatureInfo(name="cylinders", type="integer", unit="цилиндры"),
            FeatureInfo(name="horsepower", type="number", unit="л. с."),
            FeatureInfo(name="weight_kg", type="number", unit="кг"),
            FeatureInfo(name="model_year", type="integer", unit="год"),
        ],
        prediction_unit="л/100 км",
    )


class PredictionRequest(BaseModel):
    cylinders: int = Field(gt=0, strict=True)
    horsepower: float = Field(gt=0, allow_inf_nan=False, strict=True)
    weight_kg: float = Field(gt=0, allow_inf_nan=False, strict=True)
    model_year: int = Field(gt=0, strict=True)


class PredictionResponse(BaseModel):
    liters_per_100_km: float


@app.post("/predict")
def predict(data: PredictionRequest) -> PredictionResponse:
    features = [
        data.cylinders,
        data.horsepower,
        data.weight_kg,
        data.model_year,
    ]

    try:
        model = load_model()
        prediction = float(model.predict([features])[0])
    except Exception as error:
        logger.exception("Не удалось получить прогноз модели")
        raise HTTPException(
            status_code=500,
            detail="Не удалось рассчитать расход топлива.",
        ) from error

    logger.info("Прогноз рассчитан: %.2f л/100 км", prediction)
    return PredictionResponse(liters_per_100_km=round(prediction, 2))
