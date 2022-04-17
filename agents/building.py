
import math
import numpy as np

# from polar_coords import PolarCoords

class Building:
    def __init__(self, start: np.array, end: np.array, type):
        # self.polar_coords = polar_coords
        # self.coords = polar_coords.to_cartesian()
        # self.radius = radius
        self.type = type
        self.start = start
        self.end = end
        self.size = abs(end[0] - start[0] + 1)


    # def is_colliding(self, other) -> bool:
    #     dist_x = (self.coords[0] - other.coords[0]) ** 2
    #     dist_y = (self.coords[1] - other.coords[1]) ** 2
    #     dist = math.sqrt(dist_x + dist_y)
    #     radii = self.radius + other.radius
    #     return dist <= radii