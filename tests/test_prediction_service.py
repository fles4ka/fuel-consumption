from unittest.mock import create_autospec

import pytest

from fuel_consumption.domain import VehicleFeatures
from fuel_consumption.services import FuelPredictor, PredictionService, PredictionWriter


def test_prediction_is_saved_for_current_user() -> None:
    predictor = create_autospec(FuelPredictor, instance=True)
    writer = create_autospec(PredictionWriter, instance=True)
    vehicle = VehicleFeatures(8, 130.0, 1589.39, 1970)
    predictor.predict.return_value = 13.66

    result = PredictionService(predictor, writer).calculate_and_save(7, vehicle)

    assert result == 13.66
    predictor.predict.assert_called_once_with(**vehicle.as_dict())
    writer.save.assert_called_once_with(7, vehicle.as_dict(), 13.66)


def test_failed_prediction_is_not_saved() -> None:
    predictor = create_autospec(FuelPredictor, instance=True)
    writer = create_autospec(PredictionWriter, instance=True)
    predictor.predict.side_effect = TimeoutError

    with pytest.raises(TimeoutError):
        PredictionService(predictor, writer).calculate_and_save(
            7, VehicleFeatures(8, 130, 1589, 1970)
        )

    writer.save.assert_not_called()
