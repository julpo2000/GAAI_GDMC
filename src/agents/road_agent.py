import math
from typing import List
import numpy as np
from glm import ivec2

from agents.building import Building
from mc.vectorUtil import Rect
from .agent import Agent


class RoadAgent(Agent):
    def __init__(self, world):
        super().__init__(world)
        self.service_distance = 10
        self.max_develop_distance = 40

    def collides(self, road_pixels: List[ivec2], bulldoze=False):
        collision_count = 0
        buildings_to_destroy = []
        for px in road_pixels:

            if self.world.road_map.map[px.x, px.y] > 0 or self.world.wall_map.map[px.x, px.y] > 0:
                collision_count += 1

            max_overlap = 0.2
            if bulldoze:
                max_overlap = 0.5

            if collision_count > max_overlap*len(road_pixels):
                return True

            # don't build over existing structures
            if self.world.world_data.structure_map[px.x, px.y] > 0:
                return True

            # don't build over boats
            if self.world.water_plot_map.map[px.x, px.y] > 0:
                return True

            # don't build over decorations
            if self.world.decoration_plot_map.map[px.x, px.y] > 0:
                return True

            if self.world.plot_map.get(px) > 0:
                if not bulldoze:
                    return True
                else:
                    buildings_to_destroy.append(px)

        if len(buildings_to_destroy) > 0:
            print("bulldozing building(s)")

        for building in buildings_to_destroy:
            self.world.remove_plot(building)

        return False

    def is_serviced(self, point: ivec2):
        return self.world.road_map.point_dist_to_non_zero(point) < self.service_distance

    def evaluate_location(self, road_pixels, nodes):
        slope_score = 0
        water = 0
        for px in road_pixels:
            slope_score -= 3*self.world.world_data.slope_map[px.x, px.y] / len(road_pixels)
            water += self.world.world_data.water_map[px.x, px.y]

        road_lenght = abs(nodes[0].x - nodes[1].x) + abs(nodes[0].y - nodes[1].y)
        height_score = -0.1*abs(self.world.world_data.heightmap[nodes[0].x, nodes[0].y] - self.world.world_data.heightmap[nodes[1].x, nodes[1].y])**2 / road_lenght

        if water > 15:
            # print("road touched water, TODO: bridge?")
            return -math.inf

        # print("slope score: ", slope_score, ", water score: ", -water * 0.03, ", height score: ", height_score)
        score = slope_score - water * 0.03 + height_score
        return score
