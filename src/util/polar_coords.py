import math
from math import cos, sin
from typing import Union
from glm import ivec2, vec2
import glm

from mc.vectorUtil import distance


class PolarCoords:
    def __init__(self, r, theta):
        self.r = r
        # Between 0 and 1
        self.theta = theta

    def to_cartesian(self):
        return vec2(
            self.r * cos(2 * math.pi * self.theta),
            self.r * sin(2 * math.pi * self.theta)
        )

    def from_cartesian(coord: Union[vec2,ivec2]):
        r = glm.distance(vec2(coord), vec2(0,0))
        theta = math.atan2(coord.y, coord.x) / math.pi
        return PolarCoords(r, theta)
