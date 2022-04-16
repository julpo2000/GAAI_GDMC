from doctest import OutputChecker
import math
from turtle import Vec2D
import numpy as np

class Vector2D:
    def __init__(self, x, y):
        self.vector = np.array([x,y])

    @property
    def x(self):
        return self.vector[0]

    @x.setter
    def x(self, value):
        self.vector[0] = value

    @property
    def y(self):
        return self.vector[1]

    @x.setter
    def y(self, value):
        self.vector[1] = value

    def __add__(self, other):
        return self.vector + other.vector

    def __mul__(self, other):
        if isinstance(other, int):
            return self.vector * other
        else:
            return self * other.vector

a = np.array([1,1])
b = np.array([2,2])
dist_x = (a[0] - b[0]) ** 2
dist_y = (a[1] - b[1]) ** 2
dist = math.sqrt(dist_x + dist_y)

print(dist)