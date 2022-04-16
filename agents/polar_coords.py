import math
import numpy as np
from math import cos, sin

class PolarCoords:
    def __init__(self, r, theta):
        self.r = r
        self.theta = theta
    
    def to_cartesian(self) -> np.array:
        x = self.r * cos(2 * math.pi * self.theta)
        y = self.r * sin(2 * math.pi * self.theta)
        return np.array([x, y])
