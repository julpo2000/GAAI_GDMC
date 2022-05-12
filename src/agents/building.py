from dataclasses import dataclass
from enum import Enum, auto
from agents.plot import Plot

# from util.polar_coords import PolarCoords

from mc.vectorUtil import Rect


@dataclass
class Building:
    class Type(Enum):
        Commerce      = auto()
        Entertainment = auto()
        Farm          = auto()
        Industry      = auto()
        Residential   = auto()

    # def __init__(self, rect: Rect, type):
    #     self.polar_coords = polar_coords
    #     self.coords = polar_coords.to_cartesian()
    #     self.radius = radius

    plot: Plot
    type: Type

    # def is_colliding(self, other) -> bool:
    #     dist_x = (self.coords[0] - other.coords[0]) ** 2
    #     dist_y = (self.coords[1] - other.coords[1]) ** 2
    #     dist = math.sqrt(dist_x + dist_y)
    #     radii = self.radius + other.radius
    #     return dist <= radii
