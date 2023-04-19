import math
from math import cos, sin
from typing import Union
from glm import ivec2, vec2
import glm

from gdpc.vector_tools import distance


def from_cartesian(coord: Union[vec2, ivec2]):
    r = glm.distance(vec2(coord), vec2(0,0))
    theta = math.atan2(coord.y, coord.x) / math.tau
    return PolarCoords(r, theta)


class PolarCoords:
    def __init__(self, r, theta):
        self.r = r
        # Between 0 and 1
        self.theta = theta % 1

    def to_cartesian(self):
        return vec2(
            self.r * cos(math.tau * self.theta),
            self.r * sin(math.tau * self.theta)
        )


class SphereCoords:
    def __init__(self, r: float, polar_angle: float, azimuthal_angle: float):
        # radius r bigger or equal to 0
        self.r = r

        # polar_angle (theta) between 0 and 1 pi
        self.polar_angle = polar_angle % math.pi

        # azimuthal_angle (phi) between 0 and 2 pi
        self.azimuthal_angle = azimuthal_angle % math.tau

    def to_cartesian(self) -> glm.vec3:
        return glm.vec3(
            self.r * sin(self.polar_angle)*cos(self.azimuthal_angle),
            self.r * cos(self.polar_angle),
            self.r * sin(self.polar_angle)*sin(self.azimuthal_angle)

        )

