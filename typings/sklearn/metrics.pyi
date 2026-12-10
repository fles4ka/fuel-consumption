from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray

def mean_absolute_error(y_true: Sequence[float], y_pred: NDArray[np.float64]) -> float: ...
