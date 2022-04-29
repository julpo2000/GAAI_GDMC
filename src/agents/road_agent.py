from typing import List

from glm import ivec2

from mc.vectorUtil import Rect
from .agent import Agent

class RoadAgent(Agent):
    def __init__(self, world):
        super().__init__(world)
        self.service_distance = 6
        self.max_develop_distance = 20

    def collides(self, road_pixels: List[ivec2]):
        collision_count = 0
        for px in road_pixels:
            if self.world.plot_map.get(px) == 1:
                return True

            if self.world.road_map.get(px) == 1:
                collision_count += 1

            if collision_count > 0.1*len(road_pixels):
                return True
        return False

    def is_serviced(self, point: ivec2):
        return self.world.road_map.point_dist_to_non_zero(point, self.service_distance) < self.service_distance

    def too_distant_from_plots(self, point: ivec2):
        return self.world.plot_map.point_dist_to_non_zero(point, self.max_develop_distance) >= self.max_develop_distance
