import pytest

from fuel_consumption.units import mpg_to_liters_per_100_km


def test_converts_25_mpg() -> None:
    result = mpg_to_liters_per_100_km(25.0)
    assert result == pytest.approx(9.41, abs=0.01)


@pytest.mark.parametrize("mpg", [0.0, -5.0])
def test_rejects_nonpositive_mpg(mpg: float) -> None:
    with pytest.raises(ValueError):
        mpg_to_liters_per_100_km(mpg)
