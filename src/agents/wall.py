from typing import List, Tuple
from dataclasses import dataclass, field
import numpy as np
from glm import ivec2


@dataclass
class Wall:
    nodes:  Tuple[ivec2, ivec2]
    # These fields are in numpy index format; the result of a np.nonzero() call
    middle_points: Tuple[np.ndarray, np.ndarray]
    points:        Tuple[np.ndarray, np.ndarray]
