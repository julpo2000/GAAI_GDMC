from glm import ivec2
import numpy as np

from mc.vectorUtil import Rect


class CenterMappedMatrix:
    def __init__(self, true_world_rect: Rect) -> None:
        self.map = np.zeros(true_world_rect.size.to_tuple())
        self.rect = Rect(ivec2(0,0), true_world_rect.size)

    def get(self, position: ivec2):
        map_pos = self.rect.middle + position
        return self.map[map_pos.x][map_pos.y]

    def set(self, position: ivec2, value):
        map_pos = self.rect.middle + position
        self.map[map_pos.x][map_pos.y] = value