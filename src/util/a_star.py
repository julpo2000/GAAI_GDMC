from abc import abstractmethod
from astar import AStar
import astar
import numpy as np
from glm import ivec2
from mc.vectorUtil import length2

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

