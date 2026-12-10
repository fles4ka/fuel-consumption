def mpg_to_liters_per_100_km(mpg: float) -> float:
    """Переводит мили на американский галлон в литры на 100 км."""
    if mpg <= 0:
        raise ValueError("Значение mpg должно быть больше нуля")
    return 235.214583 / mpg
