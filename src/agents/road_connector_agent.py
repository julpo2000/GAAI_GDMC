import random
from typing import List
from glm import ivec2, vec2
import numpy as np
from mc.vectorUtil import line_to_pixels, length2

from util.polar_coords import PolarCoords

from util.range import Range

from .road_agent import RoadAgent
from .building import Building
from util.a_star import AStarNumpyArray
from .plot import Road


class RoadConnectorAgent(RoadAgent):
    def __init__(self, world, min_improvement_factor=3):
        super().__init__(world)
        self.min_improvement_factor = min_improvement_factor

    def step(self):
        if len(self.world.road_nodes) < 5:
            return

        best_improvement_factor = 0
        current_node1 = None
        current_node2 = None
        for node1 in self.world.road_nodes:
            for node2 in self.world.road_nodes:
                if node1 != node2:
                    direct_distance = self.direct_distance(node1, node2)
                    if direct_distance > 80:
                        continue
                    improvement_factor = self.road_distance(node1, node2) / direct_distance
                    # print("improvement_factor: ", improvement_factor)
                    if improvement_factor > best_improvement_factor:
                        best_improvement_factor = improvement_factor
                        current_node1 = node1
                        current_node2 = node2

        print("best improvement found: ", best_improvement_factor)
        if best_improvement_factor < self.min_improvement_factor:
            return

        width = self.get_road_from_node(current_node1).width - 1
        new_road = True
        extending_road2 = False
        if self.is_end_node(current_node1):
            new_road = False
            width = self.get_road_from_node(current_node1).width

        if self.is_end_node(current_node2):
            new_road = False
            width = self.get_road_from_node(current_node2).width
            extending_road2 = True

        road_pixel_range: Range[ivec2] = Range(current_node1, current_node2)
        road_pixels = line_to_pixels(road_pixel_range, width)

        if not self.collides(road_pixels, bulldoze=True):
            for i, px in enumerate(road_pixels):
                self.world.road_map.set(px, 1)

            if new_road:
                self.world.roads.append(Road(id=len(self.world.roads) + 1, nodes=[], pixels=road_pixels, width=width))
            else:
                if extending_road2:
                    self.world.assign_pixels_to_road(road_id=self.get_road_from_node(current_node2).id, new_pixels=road_pixels)
                else:
                    self.world.assign_pixels_to_road(road_id=self.get_road_from_node(current_node1).id, new_pixels=road_pixels)
            print("ROAD CONNECTED!@!!@!@")
            return

    def direct_distance(self, start: ivec2, end: ivec2):
        len = abs(start.x - end.x) + abs(start.y - end.y)
        return len

    def road_distance(self, start: ivec2, end: ivec2):
        offset = self.world.road_map.rect.middle
        return AStarNumpyArray(self.world.road_map.map, start + offset, end + offset).get_path_length()

    def is_end_node(self, node: ivec2):
        for road in self.world.roads:
            if road.nodes[-1] == node or road.nodes[0] == node:
                return True
        return False

    def get_road_from_node(self, node: ivec2):
        for road in self.world.roads:
            if node in road.nodes:
                return road
        return None

    def evaluate_location(self, building: Building):
        return np.random.uniform()
