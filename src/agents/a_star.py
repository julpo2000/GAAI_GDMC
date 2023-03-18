from typing import List
from abc import abstractmethod

import numpy as np
from scipy import ndimage
from glm import ivec2
from astar import AStar
import astar

from util.range import Range

from gdpc.vector_tools import Rect, l1Distance
from mc.legacy_functions import line_to_pixels
from mc.worldData import WorldData

from agents.plot import RoadPiece


# This function is called an ungodly amount of times. Optimizations here are very impactful.
def neighbors(point: ivec2, bounding_rect: Rect, diagonal: bool = False, stride: int = 1):
    """ Returns the neighbors of [point] within [bounding_rect]. Useful for custom astar calls. """

    # The common case of [diagonal]=False might be sped up by computing these booleans only for the
    # diagonal part.

    end = bounding_rect.end

    left   = point.x - stride >= bounding_rect.offset.x
    bottom = point.y - stride >= bounding_rect.offset.y
    right  = point.x + stride <  end.x
    top    = point.y + stride <  end.y

    if left:   yield ivec2(point.x - stride, point.y         )
    if bottom: yield ivec2(point.x         , point.y - stride)
    if right:  yield ivec2(point.x + stride, point.y         )
    if top:    yield ivec2(point.x         , point.y + stride)

    if not diagonal:
        return

    if left  and bottom: yield ivec2(point.x - stride, point.y - stride)
    if left  and top:    yield ivec2(point.x - stride, point.y + stride)
    if right and bottom: yield ivec2(point.x + stride, point.y - stride)
    if right and top:    yield ivec2(point.x + stride, point.y + stride)


class AStarNumpyArray(AStar):
    def __init__(self, map: np.ndarray, start: ivec2, goal: ivec2):
        self.map = map
        self.start = start
        self.goal = goal

    @abstractmethod
    def neighbors(self, node: ivec2):
        return (
            node
            for node in neighbors(node, Rect(size=ivec2(*self.map.shape)))
            if self.map[node.x, node.y] > 0
        )

    @abstractmethod
    def distance_between(self, n1, n2):
        return 1

    @abstractmethod
    def heuristic_cost_estimate(self, current, goal):
        return abs(current.x - goal.x) + abs(current.y - goal.y)

    def get_path_length(self):
        path = list(astar.find_path(start=self.start, goal=self.goal, neighbors_fnct=self.neighbors,
                                    heuristic_cost_estimate_fnct=self.heuristic_cost_estimate,
                                    distance_between_fnct=self.distance_between))
        return len(path)

    def get_path(self):
        return list(astar.find_path(start=self.start, goal=self.goal, neighbors_fnct=self.neighbors,
                                    heuristic_cost_estimate_fnct=self.heuristic_cost_estimate,
                                    distance_between_fnct=self.distance_between))


class AStarRoadPath(AStar):
    def __init__(self, road_map: np.array, building_map, world_data: WorldData, start: ivec2, goal: ivec2, width=2,
                 avoid_roads=False, avoid_plots=True, diagonal=False, soft_avoid_map=None):
        self.world_data = world_data

        self.building_map = building_map
        self.road_map = road_map
        self.water_map = self.world_data.water_map
        self.soft_avoid_map = soft_avoid_map
        if width > 1:
            self.building_map = ndimage.binary_dilation(self.building_map, iterations=width-1)
            # self.road_map = ndimage.binary_dilation(self.road_map, iterations=width-1)
            self.water_map = ndimage.binary_dilation(self.water_map, iterations=width-1)
            if self.soft_avoid_map is not None:
                for _ in range(width-1):
                    self.soft_avoid_map = ndimage.grey_dilation(self.soft_avoid_map, footprint=[[0,1,0],[1,1,1],[0,1,0]])

        self.start = start
        self.goal = goal
        self.avoid_roads = avoid_roads
        self.avoid_plots = avoid_plots
        self.diagonal = diagonal

    @abstractmethod
    def neighbors(self, node):
        margin = 6
        return (
            node
            for node in neighbors(node, Rect(size=ivec2(*self.building_map.shape)).eroded(margin), diagonal=self.diagonal)
            if (
                not (self.avoid_plots and self.building_map[node.x, node.y] > 0) and
                not (self.avoid_roads and self.road_map[node.x, node.y] > 0)
            )
        )

    @abstractmethod
    def distance_between(self, n1, n2):
        base_cost = l1Distance(n1, n2)
        slope_cost = 5*self.world_data.slope_map[n2.x, n2.y]
        road_cost = 2 if self.road_map[n2.x, n2.y] == 0 else 1
        water_cost = 0 if self.water_map[n2.x, n2.y] == 0 else 20
        height_difference_cost = 4*abs(self.world_data.heightmap[n1.x, n1.y] - self.world_data.heightmap[n2.x, n2.y])**2

        extra_cost = 0
        if self.soft_avoid_map is not None:
            extra_cost = self.soft_avoid_map[n2.x, n2.y]

        return base_cost + slope_cost + road_cost + water_cost + height_difference_cost + extra_cost

    @abstractmethod
    def heuristic_cost_estimate(self, current, goal):
        return l1Distance(current, goal)

    def get_path_length(self):
        path = list(astar.find_path(start=self.start, goal=self.goal, neighbors_fnct=self.neighbors,
                                    heuristic_cost_estimate_fnct=self.heuristic_cost_estimate,
                                    distance_between_fnct=self.distance_between))
        if path:
            return len(path)
        else:
            return None

    def get_path(self):
        path = astar.find_path(start=self.start, goal=self.goal, neighbors_fnct=self.neighbors,
                                    heuristic_cost_estimate_fnct=self.heuristic_cost_estimate,
                                    distance_between_fnct=self.distance_between)
        if path:
            return list(path)
        else:
            return None


class AStarRoadPathAdvanced(AStar):
    def __init__(self, road_map: np.array, building_map, world_data: WorldData, start: ivec2, goal: ivec2,
                 road_width=4, road_piece_length=10):
        self.road_map = road_map
        self.building_map = building_map
        self.world_data = world_data
        self.start = start
        self.goal = goal

        self.road_piece_length = road_piece_length
        self.road_width = road_width

    @abstractmethod
    def neighbors(self, roadPiece):
        node: ivec2 = roadPiece.nodes[1]

        skewness = 2

        potential_nodes = []
        map_size = self.building_map.shape

        if node.x + self.road_piece_length + 1 < map_size[0] and self.building_map[node.x + 1, node.y] < 1:
            potential_nodes.append(ivec2(node.x + self.road_piece_length, node.y))
            if node.y + 3 < map_size[1]:
                potential_nodes.append(ivec2(node.x + self.road_piece_length - skewness, node.y + skewness))

            if node.y - 3 >= 0:
                potential_nodes.append(ivec2(node.x + self.road_piece_length - skewness, node.y - skewness))

        if node.x - self.road_piece_length - 1 >= 0 and self.building_map[node.x - 1, node.y] < 1:
            potential_nodes.append(ivec2(node.x - self.road_piece_length, node.y))

            if node.y + skewness + 1 < map_size[1]:
                potential_nodes.append(ivec2(node.x - self.road_piece_length + skewness, node.y + skewness))

            if node.y - skewness - 1 >= 0:
                potential_nodes.append(ivec2(node.x - self.road_piece_length + skewness, node.y - skewness))

        if node.y + self.road_piece_length + 1 < map_size[1] and self.building_map[node.x, node.y + 1] < 1:
            potential_nodes.append(ivec2(node.x, node.y + self.road_piece_length))

            if node.x + skewness + 1 < map_size[0]:
                potential_nodes.append(ivec2(node.x + skewness, node.y + self.road_piece_length - skewness))

            if node.x - skewness - 1 >= 0:
                potential_nodes.append(ivec2(node.x - skewness, node.y + self.road_piece_length - skewness))

        if node.y - self.road_piece_length - 1 >= 0 and self.building_map[node.x, node.y - 1] < 1:
            potential_nodes.append(ivec2(node.x, node.y - self.road_piece_length))

            if node.x + skewness + 1 < map_size[0]:
                potential_nodes.append(ivec2(node.x + skewness, node.y - self.road_piece_length + skewness))

            if node.x - skewness - 1 >= 0:
                potential_nodes.append(ivec2(node.x - skewness, node.y - self.road_piece_length + skewness))

        road_pieces = []
        for new_node in potential_nodes:
            possible = True
            new_pixels = line_to_pixels(Range(node, new_node), self.road_width)
            pixels_to_place = []

            for pixel in new_pixels:
                if self.building_map[pixel.x, pixel.y] != 0:
                    possible = False
                    break

                if self.road_map[pixel.x, pixel.y] == 0:
                    pixels_to_place.append(pixel)

            if possible:
                road_pieces.append(RoadPiece(nodes=(node, new_node), pixels=tuple(pixels_to_place)))

        return road_pieces

    @abstractmethod
    def distance_between(self, rp1: RoadPiece, rp2: RoadPiece):
        node1 = rp2.nodes[0]
        node2 = rp2.nodes[1]
        base_cost = 0
        slope_cost = 0
        road_cost = 0
        water_cost = 0

        for px in rp2.pixels:
            slope_cost += 40 * self.world_data.slope_map[px.x, px.y]
            road_cost += 2 if self.road_map[px.x, px.y] == 0 else 1
            water_cost += 20 * self.world_data.water_map[px.x, px.y]

        slope_cost /= max(len(rp2.pixels), 1)
        height_difference_cost = 4*abs(self.world_data.heightmap[node1.x, node1.y] - self.world_data.heightmap[node2.x, node2.y])**2
        # print(slope_cost)
        # print("slope cost: ", slope_cost)
        # print("road_cost: ", road_cost)
        # print("water_cost: ", water_cost)
        # print("height_difference_cost", height_difference_cost)

        return base_cost + slope_cost + road_cost + water_cost + height_difference_cost

    @abstractmethod
    def heuristic_cost_estimate(self, current, goal):
        node1 = current.nodes[1]
        return abs(node1.x - goal.x) + abs(node1.y - goal.y)

    def is_goal_reached(self, current: RoadPiece, goal: ivec2):
        if self.heuristic_cost_estimate(current, goal) < self.road_piece_length + 1:
            return True
        else:
            return False

    def get_path_length(self):
        path = list(astar.find_path(start=self.start, goal=self.goal, neighbors_fnct=self.neighbors,
                                    heuristic_cost_estimate_fnct=self.heuristic_cost_estimate,
                                    distance_between_fnct=self.distance_between,
                                    is_goal_reached_fnct=self.is_goal_reached))
        return len(path)

    def get_path(self):
        start_piece = RoadPiece(nodes=(self.start, self.start), pixels=(self.start,))

        return list(astar.find_path(start=start_piece, goal=self.goal, neighbors_fnct=self.neighbors,
                                    heuristic_cost_estimate_fnct=self.heuristic_cost_estimate,
                                    distance_between_fnct=self.distance_between,
                                    is_goal_reached_fnct=self.is_goal_reached))
