from glm import ivec2
import numpy as np

from mc.vectorUtil import Rect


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
        # sum = 0
        # for i in rect.inner:
        #     try:
        #         sum += self.get(i)
        #     except IndexError:
        #         continue
        # return sum

    def set_rect(self, rect: Rect, value):
        for i in rect.inner:
            self.set(i, value)

    def point_dist_to_non_zero(self, point: ivec2, search_dist=20):
        for i in range(0, search_dist + 1):
            rect_start = point - ivec2(i, i)
            rect_size = (2 * i) + 1
            rect = Rect(rect_start, ivec2(rect_size, rect_size))
            if self.get_rect_sum(rect) > 0:
                return i
        return search_dist

    def rect_dist_to_non_zero(self, rect: Rect, search_dist=20):
        if self.get_rect_sum(rect) > 0:
            return 0

        for i in range(1, search_dist + 1):
            rect_start = rect.begin - ivec2(i,i)
            rect_size = rect.size + ivec2(2,2) * i
            search_rect = Rect(rect_start, rect_size)
            if self.get_rect_sum(search_rect) > 0:
                return i
        return search_dist
