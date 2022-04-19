import math
from math import cos, sin
from glm import vec2


class PolarCoords:
    def __init__(self, r, theta):
        self.r = r
        self.theta = theta

    def to_cartesian(self):
        return vec2(
            self.r * cos(2 * math.pi * self.theta),
            self.r * sin(2 * math.pi * self.theta)
        )
