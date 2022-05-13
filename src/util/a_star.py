from abc import abstractmethod
from astar import AStar
import astar
import numpy as np
from glm import ivec2
from mc.vectorUtil import length2
from mc.worldData import WorldData


class AStarNumpyArray(AStar):
    def __init__(self, map: np.array, start: ivec2, goal: ivec2):
        self.map = map
        self.start = start
        self.goal = goal

    @abstractmethod
    def neighbors(self, node):
        nodes = []
        map_size = self.map.shape

        if node.x + 1 < map_size[0] and self.map[node.x + 1, node.y] > 0:
            nodes.append(ivec2(node.x + 1, node.y))

        if node.x - 1 >= 0 and self.map[node.x - 1, node.y] > 0:
            nodes.append(ivec2(node.x - 1, node.y))

        if node.y + 1 < map_size[1] and self.map[node.x, node.y + 1] > 0:
            nodes.append(ivec2(node.x, node.y + 1))

        if node.y - 1 >= 0 and self.map[node.x, node.y - 1] > 0:
            nodes.append(ivec2(node.x, node.y - 1))

        return nodes

    @abstractmethod
    def distance_between(self, n1, n2):
        return 1

    @abstractmethod
    def heuristic_cost_estimate(self, current, goal):
        return abs(current.x - goal.x) + abs(current.y - goal.y)

    def is_goal_reached(self, current, goal):
        if current == self.goal:
            return True
        else:
            return False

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
    def __init__(self, road_map: np.array, building_map, world_data: WorldData, start: ivec2, goal: ivec2):
        self.road_map = road_map
        self.building_map = building_map
        self.world_data = world_data
        self.start = start
        self.goal = goal

    @abstractmethod
    def neighbors(self, node):
        nodes = []
        map_size = self.building_map.shape

        if node.x + 1 < map_size[0] and self.building_map[node.x + 1, node.y] < 1:
            nodes.append(ivec2(node.x + 1, node.y))

        if node.x - 1 >= 0 and self.building_map[node.x - 1, node.y] < 1:
            nodes.append(ivec2(node.x - 1, node.y))

        if node.y + 1 < map_size[1] and self.building_map[node.x, node.y + 1] < 1:
            nodes.append(ivec2(node.x, node.y + 1))

        if node.y - 1 >= 0 and self.building_map[node.x, node.y - 1] < 1:
            nodes.append(ivec2(node.x, node.y - 1))

        return nodes

    @abstractmethod
    def distance_between(self, n1, n2):
        base_cost = 1
        slope_cost = 10*self.world_data.slope_map[n2.x, n2.y]
        road_cost = 0 if self.road_map[n2.x, n2.y] == 0 else -1
        # print(slope_cost)
        return base_cost + slope_cost + road_cost

    @abstractmethod
    def heuristic_cost_estimate(self, current, goal):
        return abs(current.x - goal.x) + abs(current.y - goal.y)

    def is_goal_reached(self, current, goal):
        if current == self.goal:
            return True
        else:
            return False

    def get_path_length(self):
        path = list(astar.find_path(start=self.start, goal=self.goal, neighbors_fnct=self.neighbors,
                                    heuristic_cost_estimate_fnct=self.heuristic_cost_estimate,
                                    distance_between_fnct=self.distance_between))
        return len(path)

    def get_path(self):
        return list(astar.find_path(start=self.start, goal=self.goal, neighbors_fnct=self.neighbors,
                                    heuristic_cost_estimate_fnct=self.heuristic_cost_estimate,
                                    distance_between_fnct=self.distance_between))

