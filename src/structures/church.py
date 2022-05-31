import copy
from enum import IntEnum
from typing import Dict
from glm import ivec2
import numpy as np
from agents.plot import Plot
from agents.world import World
from mc.interface import Interface
from mc.vectorUtil import UP, XYZ, Area, Rect, Transform, addY, rotatedAreaTransform
from mc.worldData import WorldData
from models import church_main, church_main_arch, church_roof_side_wall, church_roof_top_wall, church_roof_side, church_roof_top_cross, church_roof_top, church_roof_top_arch, church_roof_top_roofing, church_roof_side_arch


class Cardinal(IntEnum):
    NORTH = 0,
    EAST = 1,
    SOUTH = 2,
    WEST = 3,


class Church:
    def __init__(self, world_data: WorldData,):
        self.map = np.pad(np.array([
            [4,2,2,3,2],
            [3,3,3,3,3],
            [4,2,2,3,2],
        ]), pad_width=2)
        self.map_rect = Rect(size=ivec2(self.map.shape[0], self.map.shape[1]))
        self.model_size = 7


    def build(self, itf: Interface, plot: Plot):
        self.itf = itf
        t = copy.deepcopy(itf.transform)
        while np.sum(self.map) > 0:
            for point in self.map_rect.eroded().inner:
                neighbor_info = self.get_neighbors(point)
                height = self.get(point)
                if height > 1:
                    self.build_main(point, neighbor_info)
                elif height == 1:
                    self.build_roof(point, neighbor_info)
                elif height == 0:
                    self.build_main_arch(point, neighbor_info)
            itf.transform.push(Transform(UP * self.model_size))
            self.next_floor()

        itf.transform = t

    def build_roof(self, point: ivec2, neighbor_info: Dict[Cardinal,bool]):
        neighbor_heights = [neighbor_info[cardinal] for cardinal in Cardinal]
        if self.build_top_cross(neighbor_heights, neighbor_info, point):
            return

        if np.count_nonzero(neighbor_heights) == 1:
            self.build_side_roofs(point, neighbor_info)
            self.build_top_roofs(point, neighbor_info, neighbor_heights)

        elif np.count_nonzero(neighbor_heights) == 2:
            if not self.build_top_roofing(point, neighbor_info):
                self.build_side_roofs(point, neighbor_info)

        elif np.count_nonzero(neighbor_heights) == 3:
            if not self.build_side_roofs(point, neighbor_info):
                self.build_top_roofs(point, neighbor_info, neighbor_heights)

        else:
            self.build_top_roofing(point, neighbor_heights)


    def build_top_cross(self, neighbor_heights, neighbor_info, point):
        if neighbor_heights[0] == neighbor_heights[1] == neighbor_heights[2] == neighbor_heights[3]:
            church_roof_top_cross.build(self.itf, Transform(addY(point * self.model_size, 0)))
        if np.sum(neighbor_heights) == 0:
            for cardinal in Cardinal:
                height = neighbor_info[cardinal]
                if (height == 0):
                    t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), int(cardinal))
                    church_roof_top_wall.build(self.itf, t)
            return True
    

    def build_top_roofs(self, point, neighbor_info, neighbor_heights):
        if neighbor_info[Cardinal.EAST] == 1:
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 3)
            self.build_top_roofing(point, neighbor_heights)
            church_roof_top_wall.build(self.itf, t)
            return True
        elif neighbor_info[Cardinal.WEST] == 1:
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 1)
            self.build_top_roofing(point, neighbor_heights)
            church_roof_top_wall.build(self.itf, t)
            return True
        elif neighbor_info[Cardinal.NORTH] == 1:
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 2)
            self.build_top_roofing(point, neighbor_heights)
            church_roof_top_wall.build(self.itf, t)
            return True
        elif neighbor_info[Cardinal.SOUTH] == 1:
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 0)
            self.build_top_roofing(point, neighbor_heights)
            church_roof_top_wall.build(self.itf, t)
            return True
        return False


    def build_side_roofs(self, point, neighbor_info, inverse=False):
        if neighbor_info[Cardinal.SOUTH] > 1 and neighbor_info[Cardinal.NORTH] == 0:
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 0)
            church_roof_side.build(self.itf, t)
            return True
        elif neighbor_info[Cardinal.NORTH] > 1 and neighbor_info[Cardinal.SOUTH] == 0:
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 2)
            church_roof_side.build(self.itf, t)
            return True
        return False


    def build_top_roofing(self, point, neighbor_heights) -> bool:
        if neighbor_heights[0] == neighbor_heights[2] == 0:
            # TODO make one model
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 0)
            church_roof_top.build(self.itf, t)
            church_roof_top_roofing.build(self.itf, t)
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 2)
            church_roof_top.build(self.itf, t)
            return True
        elif neighbor_heights[1] == neighbor_heights[3] == 0:
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 1)
            church_roof_top_roofing.build(self.itf, t)
            church_roof_top.build(self.itf, t)
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 3)
            church_roof_top.build(self.itf, t)
            return True
        elif abs(neighbor_heights[1] - neighbor_heights[3]) == 1:
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 0)
            church_roof_top_roofing.build(self.itf, t)
            return True
        return False


    def build_main_arch(self, point: ivec2, neighbor_info: Dict[Cardinal,bool]):
        for cardinal in Cardinal:
            height = neighbor_info[cardinal]
            if (height > 1):
                t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), (2 + int(cardinal)) % 4)
                church_main_arch.build(self.itf, t)


    def next_floor(self):
        for point in self.map_rect.eroded().inner:
            if self.get(point) > 0:
                self.map[point.x,point.y] -= 1


    def build_main(self, point: ivec2, neighbor_info: Dict[Cardinal,bool]):
        for cardinal in Cardinal:
            height = neighbor_info[cardinal]
            if (height == 0):
                t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), int(cardinal))
                church_main.build(self.itf, t)


    def get_neighbors(self, point) -> Dict[Cardinal,bool]:
        info = {}
        info[Cardinal.SOUTH] = self.get(point + ivec2(1,0))
        info[Cardinal.WEST] = self.get(point + ivec2(0,1))
        info[Cardinal.NORTH] = self.get(point + ivec2(-1,0))
        info[Cardinal.EAST] = self.get(point + ivec2(0,-1))
        return info


    def get(self, point: ivec2) -> int:
        return self.map[point.x,point.y]


    def n_in_neighbor(neighbors, n):
        count = 0
        for neighbor in neighbors:
            if neighbor == n:
                count += 1
        return count
