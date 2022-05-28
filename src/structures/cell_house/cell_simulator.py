import copy
from enum import Enum, IntEnum
import random
from tkinter.tix import CELL
from typing import List
from glm import ivec2
import numpy as np
from mc.vectorUtil import Rect
from structures.cell_house.cell_kernels import Cell, CellKernel


class CellSimulator:
    _map: np.ndarray
    map_rec: Rect
    n: ivec2
    agents: List[CellKernel]

    @property
    def map(self):
        return self._map

    @map.setter
    def map(self, value: np.ndarray):
        self._map = value
        self.n = ivec2(value.shape[0], value.shape[1])
        self.map_rect = Rect(size=self.n)

    def __init__(self, agents: List[CellKernel], map: np.ndarray = None, n: ivec2 = None, new_floor: bool = False, has_center=True):
        self.n = ivec2(map.shape[0], map.shape[1]) if n is None else n
        self.map_rect = Rect(size=self.n)

        if map is None:
            self._map = np.zeros((self.n.x, self.n.y), np.int)
            self.place_center()
        else:
            map = copy.deepcopy(map)
            if new_floor:
                self._map = self.new_floor(map, has_center)
            else:
                self._map = map
            
        
        self.agents = agents

    def place_center(self):
        center = self.n / 2
        self._map[center.x,center.y] = 1

    def new_floor(self, map: np.ndarray, has_center: bool):
        floor = np.ones_like(map) * 3
        for point in self.map_rect.inner:
            if map[point.x,point.y] == Cell.AIR:
                floor[point.x,point.y] = Cell.NO_LOWER_FLOOR
            if map[point.x,point.y] == Cell.HAS_LOWER_FLOOR:
                floor[point.x,point.y] = 0
            if map[point.x,point.y] == Cell.WOOL:
                floor[point.x,point.y] = 15
        if has_center:
            center = self.n / 2
            floor[center.x,center.y] = 1
        return floor

    def set(self, point: ivec2, placement: int):
        self._map[point.x,point.y] = placement

    def run(self, steps=2):
        for i in range(steps):
            for agent in self.loop_random(self.agents):
                self.run_agent(agent)
        self.clear_to_air()
    
    def clear_to_air(self):
        for point in self.map_rect.inner:
            if self._map[point.x,point.y] == 8 or self._map[point.x,point.y] == 2:
                self.set(point, 0)

    def replace_all(self, c: Cell, replace: int):
        for point in self.map_rect.inner:
            if self._map[point.x,point.y] == c:
                self.set(point, replace)

    def loop_random(self, l: list):
        return random.sample(l, len(l))

    def run_agent(self, agent: CellKernel):
        for point in self.loop_random(list(self.map_rect.eroded().inner)):
            neighbors = self.get_neighbour_rect(point)
            if neighbors is not None:
                placement = agent.step(neighbors)
                if placement is not None:
                    self.set(point, placement)
                    if agent.places_once:
                        return

    def get_neighbour_rect(self, point: ivec2) -> Rect:
        start = point - ivec2(1,1)
        if start.x < 0 or start.y < 0:
            return None
        size = ivec2(2,2)
        end = start + size
        if end.x >= self.n.x or end.y >= self.n.y:
            return None
        rect = Rect(start, size)
        return self._map[rect.begin.x:rect.end.x+1,rect.begin.y:rect.end.y+1]

    def __str__(self):
        return str(self._map)
