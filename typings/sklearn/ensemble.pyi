from collections.abc import Sequence
from typing import Self

import numpy as np
from numpy.typing import NDArray

class RandomForestRegressor:
    def __init__(self, *, n_estimators: int, random_state: int) -> None: ...
    def fit(self, X: Sequence[Sequence[float]], y: Sequence[float]) -> Self: ...
    def predict(self, X: Sequence[Sequence[float]]) -> NDArray[np.float64]: ...
