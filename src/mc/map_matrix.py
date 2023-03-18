from glm import ivec2
import numpy as np
import math
from gdpc.vector_tools import Rect


class NormalMappedMatrix:
    def __init__(self, true_world_rect: Rect) -> None:
        self.map = np.zeros(true_world_rect.size.to_tuple(), dtype=int)
        self.rect = Rect(ivec2(0,0), true_world_rect.size)

    def get(self, position: ivec2):
        return self.map[position.x][position.y]

    def set(self, position: ivec2, value):
        self.map[position.x][position.y] = value

    def get_rect_sum(self, rect: Rect):
        x_offset = rect.offset.x
        if rect.offset.x < 0:
            x_offset = 0

        y_offset = rect.offset.y
        if rect.offset.y < 0:
            y_offset = 0

        return np.sum(self.map[x_offset:x_offset + rect.size.x][y_offset:y_offset + rect.size.y])

    def set_rect(self, rect: Rect, value):
        for i in rect.inner:
            self.set(i, value)

    def point_dist_to_non_zero(self, point: ivec2):
        idx = np.nonzero(self.map)
        if len(idx[0]) == 0:
            return math.inf
        return np.sqrt(min((idx[0] - point.x)**2 + (idx[1] - point.y)**2))
