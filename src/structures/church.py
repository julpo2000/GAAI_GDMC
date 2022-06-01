import copy
import random
from enum import IntEnum
from re import T
from typing import Dict
from glm import ivec2, ivec3
import numpy as np
from agents.plot import Plot
from agents.world import World
from mc.interface import Interface
from mc.vectorUtil import UP, XYZ, LEFT, XZ, Area, Rect, Transform, addY, flipXAreaTransform, rotatedAreaTransform
from mc.worldData import WorldData
from models import church_main, church_door, church_roof_side_inner_arch, church_roof_top_inner, church_main_arch, church_roof_side_wall, church_main_wall_side, church_main_wall_top, church_roof_top_wall, church_roof_side, church_roof_top_cross, church_roof_top, church_roof_top_arch, church_roof_top_roofing, church_roof_side_arch
from structures.util import toFittingRotationCenterTransform


class Cardinal(IntEnum):
    NORTH = 0,
    EAST = 1,
    SOUTH = 2,
    WEST = 3,

cardinal_vec = {
    Cardinal.SOUTH : ivec2(1,0),
    Cardinal.WEST : ivec2(0,1),
    Cardinal.NORTH : ivec2(-1,0),
    Cardinal.EAST : ivec2(0,-1),
}


class Church:
    has_door = False

    def __init__(self):

        # map_array = np.array([
        #     [0,0,0,0,0,0,0,7,5,7,0,0,0,0,0],
        #     [8,3,3,3,3,3,3,5,5,5,3,3,3,0,0],
        #     [5,5,5,5,5,5,5,5,5,5,5,8,5,4,0],
        #     [6,6,6,10,10,6,6,6,6,6,6,6,6,5,4],
        #     [6,6,6,10,10,6,6,6,6,6,6,6,6,5,4],
        #     [5,5,5,5,5,5,5,5,5,5,5,8,5,4,0],
        #     [8,3,3,3,3,3,3,3,3,3,3,3,3,0,0],
        #     [0,0,0,0,0,0,0,7,5,7,0,0,0,0,0],
        # ])

        map_array = np.array([
            [5,2,2,3,2,2],
            [3,3,3,3,3,3],
            [5,2,2,3,2,2]])

        # make 2 biggest tower 1 bigger
        if random.getrandbits(1):
            map_array[0, 0] += 1
            map_array[2, 0] += 1

        # add some more meat around the middle
        middle_bigger = random.getrandbits(1)
        if middle_bigger:
            map_array[1, 2] += 1
            map_array[1, 3] += 1
            map_array[0, 2] += 1
            map_array[2, 2] += 1

        # make a tower at other end
        if random.getrandbits(1):
            map_array[1, 5] += 2
            if not middle_bigger:
                map_array[0, 5] += 1
                map_array[2, 5] += 1
            else:
                map_array[2, 4] += 1
                map_array[0, 4] += 1
                map_array[0, 3] -= 1
                map_array[2, 3] -= 1

        self.map = np.pad(map_array, pad_width=2)

        self.map_rect = Rect(size=ivec2(self.map.shape[0], self.map.shape[1]))
        self.model_size = 7
        self.center = int(self.map.shape[0]/2)


    def size(self):
        # Arthur NOTE: idk why it's 3 blocks shorter in the Y-axis
        return (ivec2(self.map.shape[0], self.map.shape[1]) - 4) * (self.model_size + 1) - 1 - ivec2(0,3)


    def build(self, itf: Interface, plot: Plot):
        self.itf = itf
        # TODO: This transform not perfect, ideally we'd rotate towards a road as well. But it does
        # fit neatly into its plot now :)
        transform = toFittingRotationCenterTransform(plot.rect, self.size(), plot.height)
        transform @= Transform((self.model_size * -2 + 1) * XZ)
        self.itf.transform.push(transform)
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
                    self.build_arches(point, neighbor_info)
            itf.transform.push(Transform(UP * self.model_size))
            self.next_floor()

        itf.transform = t
        itf.transform.pop(transform)

    def build_side_roof_walls(self, point, neighbor_info, neighbor_heights):
        model_area = Area(addY(point * self.model_size, 0), XYZ * self.model_size)
        if neighbor_info[Cardinal.WEST] == 0:
            t = rotatedAreaTransform(model_area, 2)
            if point.x < self.center:
                scaled = flipXAreaTransform(model_area)
                t = t @ scaled
            church_roof_side_wall.build(self.itf, t)
        if neighbor_info[Cardinal.EAST] == 0:
            t = rotatedAreaTransform(model_area, 0)
            if point.x >= self.center:
                scaled = flipXAreaTransform(model_area)
                t = t @ scaled
            church_roof_side_wall.build(self.itf, t)

    def build_roof(self, point: ivec2, neighbor_info: Dict[Cardinal,bool]):
        neighbor_heights = self.get_neighbor_heights(neighbor_info)
        if self.is_side_roof(point):
            self.build_side_roofs(point, neighbor_info)
            self.build_side_roof_walls(point, neighbor_info, neighbor_heights)
        else:
            church_roof_top_cross.build(self.itf, Transform(addY(point * self.model_size, 0)))
            self.build_top_roofs(point, neighbor_info, neighbor_heights)
        return

        neighbor_heights = self.get_neighbor_heights(neighbor_info)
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

    def get_neighbor_heights(self, neighbor_info):
        neighbor_heights = [neighbor_info[cardinal] for cardinal in Cardinal]
        return neighbor_heights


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
        for cardinal in Cardinal:
            if neighbor_info[cardinal] == 0:
                t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), int(cardinal))
                church_roof_top_wall.build(self.itf, t)
            if neighbor_info[cardinal] > 1:
                t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), int(cardinal))
                church_roof_top_inner.build(self.itf, t)



    def build_side_roofs(self, point, neighbor_info, inverse=False):
        model_area = Area(addY(point * self.model_size, 0), XYZ * self.model_size)
        if neighbor_info[Cardinal.SOUTH] >= 1 and neighbor_info[Cardinal.NORTH] == 0:
            t = rotatedAreaTransform(model_area, 0)
            church_roof_side.build(self.itf, t)
        elif neighbor_info[Cardinal.NORTH] >= 1 and neighbor_info[Cardinal.SOUTH] == 0:
            t = rotatedAreaTransform(model_area, 2)
            church_roof_side.build(self.itf, t)
        # inner arches
        if neighbor_info[Cardinal.EAST] > 1:
            t = rotatedAreaTransform(model_area, 0)
            if point.x >= self.center:
                scaled = flipXAreaTransform(model_area)
                t = t @ scaled
            church_roof_side_inner_arch.build(self.itf, t)
        if neighbor_info[Cardinal.WEST] > 1:
            t = rotatedAreaTransform(model_area, 2)
            if point.x < self.center:
                scaled = flipXAreaTransform(model_area)
                t = t @ scaled
            church_roof_side_inner_arch.build(self.itf, t)


    def build_top_roofing(self, point, neighbor_heights) -> bool:
        if neighbor_heights[0] == neighbor_heights[2] == 0:
            # TODO make one model
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 0)
            church_roof_top_wall.build(self.itf, t)
            church_roof_top_cross.build(self.itf, t)
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 2)
            church_roof_top_wall.build(self.itf, t)
            return True
        elif neighbor_heights[1] == neighbor_heights[3] == 0:
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 1)
            church_roof_top_cross.build(self.itf, t)
            church_roof_top_wall.build(self.itf, t)
            t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 3)
            church_roof_top_wall.build(self.itf, t)
            return True
        # elif abs(neighbor_heights[1] - neighbor_heights[3]) == 1:
        #     t = rotatedAreaTransform(Area(addY(point * self.model_size, 0), XYZ * self.model_size), 0)
        #     church_roof_top_cross.build(self.itf, t)
        #     return True
        return False


    def is_side_roof(self, point):
        n = self.get_neighbors(point)
        for cardinal in [Cardinal.NORTH, Cardinal.SOUTH]:
            n_of_n = self.get_neighbors(point + cardinal_vec[cardinal])[cardinal]
            if n[cardinal] == 1 and n_of_n == 0 and n[(cardinal + 2) % 4] == 0:
                return True

        return abs(n[Cardinal.NORTH] - n[Cardinal.SOUTH]) == 2
        # north_south = abs(n[Cardinal.NORTH] - n[Cardinal.SOUTH]) == 2
        # west_east = abs(n[Cardinal.WEST] - n[Cardinal.EAST]) == 2
        # return north_south or west_east


    def build_arches(self, point: ivec2, neighbor_info):
        model_area = Area(addY(point * self.model_size, 0), XYZ * self.model_size)
        for cardinal in Cardinal:
            height = neighbor_info[cardinal]
            # Main arch
            if (height > 1):
                t = rotatedAreaTransform(model_area, (2 + int(cardinal)) % 4)
                church_main_arch.build(self.itf, t)
            elif (height == 1):
                # n_n = self.get_neighbor_neighbors(point, cardinal)
                if not self.is_side_roof(point + cardinal_vec[cardinal]):
                    t = rotatedAreaTransform(model_area, (2 + int(cardinal)) % 4)
                    church_roof_top_arch.build(self.itf, t)
                elif cardinal == Cardinal.EAST or cardinal == Cardinal.WEST:
                    t = rotatedAreaTransform(model_area, (3 + int(cardinal)) % 4)
                    if cardinal == Cardinal.WEST:
                        scaled = flipXAreaTransform(model_area)
                        t = t @ scaled
                    if point.x >= self.center:
                        scaled = flipXAreaTransform(model_area)
                        t = t @ scaled
                    church_roof_side_arch.build(self.itf, t)



    def next_floor(self):
        for point in self.map_rect.eroded().inner:
            if self.get(point) > 0:
                self.map[point.x,point.y] -= 1


    def build_main(self, point: ivec2, neighbor_info: Dict[Cardinal,bool]):
        model_area = Area(addY(point * self.model_size, 0), XYZ * self.model_size)
        for cardinal in Cardinal:
            height = neighbor_info[cardinal]
            if (height == 0):
                t = rotatedAreaTransform(model_area, int(cardinal))
                if point.y == 2 and point.x == self.center and cardinal == Cardinal.EAST and not self.has_door:
                    church_door.build(self.itf, t)
                    self.has_door = True
                else:
                    church_main.build(self.itf, t)
            elif (height == 1):
                if cardinal == Cardinal.WEST or cardinal == Cardinal.EAST:
                    t = rotatedAreaTransform(model_area, (3 + int(cardinal)) % 4)
                    if point.x < self.center:
                        scaled = flipXAreaTransform(model_area)
                        t = t @ scaled
                    if cardinal == Cardinal.EAST:
                        scaled = flipXAreaTransform(model_area)
                        t = t @ scaled
                    church_main_wall_side.build(self.itf, t)
                else:
                    if not self.is_side_roof(point + cardinal_vec[cardinal]):
                        t = rotatedAreaTransform(model_area, (3 + int(cardinal)) % 4)
                        church_main_wall_top.build(self.itf, t)


    def get_neighbors(self, point) -> Dict[Cardinal,int]:
        info = {}
        info[Cardinal.SOUTH] = self.get(point + ivec2(1,0) )
        info[Cardinal.WEST] = self.get(point +  ivec2(0,1) )
        info[Cardinal.NORTH] = self.get(point + ivec2(-1,0))
        info[Cardinal.EAST] = self.get(point +  ivec2(0,-1))
        return info

    def get_neighbor_neighbors(self, point, cardinal):
        return self.get_neighbors(point + cardinal_vec[cardinal])


    def get(self, point: ivec2) -> int:
        return self.map[point.x,point.y]


    def n_in_neighbor(neighbors, n):
        count = 0
        for neighbor in neighbors:
            if neighbor == n:
                count += 1
        return count
