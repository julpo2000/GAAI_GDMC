import math
from dataclasses import dataclass, field

from glm import ivec2, ivec3

from .vectorUtil import Area, Rect
from typing import Union, Optional, List
from gdpc.worldLoader import WorldSlice
from .interface import getWorldSlice
import numpy as np
from .static_block_lists import TREE_LOGS, TREE_BLOCKS, WATER_BLOCKS, MANMADE_BLOCKS, AIR_BLOCKS
import matplotlib.pyplot as plt


@dataclass
class WorldData:
    build_rect: Rect
    debug_plot: bool
    world_slice: WorldSlice = field(init=False)
    heightmap: np.ndarray = field(init=False)

    biomes: List[str] = field(init=False)
    trees: List[str] = field(init=False)

    surface_blocks: List[List[str]] = field(init=False)
    tree_map: np.ndarray = field(init=False)
    river_map: np.ndarray = field(init=False)
    water_map: np.ndarray = field(init=False)
    slope_map: np.ndarray = field(init=False)
    structure_map: np.ndarray = field(init=False)

    def __post_init__(self):
        self.world_slice = getWorldSlice(self.build_rect)
        self.heightmap = self.world_slice.heightmaps["MOTION_BLOCKING_NO_LEAVES"]
        self.biomes = self.__grid_search_biomes()

        self.surface_blocks = self.__get_surface_blocks()
        self.__generate_feature_maps()
        self.__generate_slope_map()

        if self.debug_plot:
            imgs = [self.tree_map, self.water_map, self.river_map, self.slope_map, self.structure_map]
            labels = ['tree map', 'water map', 'river map', 'slope map', 'structure map']
            fig = plt.figure()
            for i in range(len(imgs)):
                fig.add_subplot(2, 3, i + 1)
                plt.imshow(imgs[i], origin='lower')
                plt.title(labels[i])
            plt.show()

    def __grid_search_biomes(self):
        biomes = []
        x1, z1, dx, dz = self.world_slice.rect

        # stepping through the worldslice in steps of 16 blocks
        for x in range(0, dx, 16):
            for z in range(0, dz, 16):
                biomes.append(self.world_slice.getBiomeAt(x, 100, z))
        return list(set(biomes))    # remove duplicate biomes

    def __get_surface_blocks(self):
        # get names of every block on the surface
        # also removes tree stems from heightmap
        x1, z1, dx, dz = self.world_slice.rect
        surface_blocks = [[0]*dz for i in range(dx)]
        self.tree_map = np.zeros((dx, dz))
        self.trees = []

        for x in range(dx):
            for z in range(dz):
                surface_blocks[x][z] = self.world_slice.getBlockAt(x1 + x, self.heightmap[x][z] - 1, z1 + z)

                if surface_blocks[x][z] in TREE_BLOCKS:
                    self.tree_map[x, z] = 1
                    self.trees.append(surface_blocks[x][z])

                    while surface_blocks[x][z] in (TREE_BLOCKS + ('minecraft:air',)):
                        self.heightmap[x][z] -= 1
                        surface_blocks[x][z] = self.world_slice.getBlockAt(x1 + x, self.heightmap[x][z] - 1, z1 + z)

        self.trees = list(set(self.trees))
        return surface_blocks

    def __generate_feature_maps(self):
        x1, z1, dx, dz = self.world_slice.rect
        self.water_map = np.zeros((dx, dz), dtype=int)
        self.river_map = np.zeros((dx, dz), dtype=int)
        self.structure_map = np.zeros((dx, dz), dtype=int)

        for x in range(dx):
            for z in range(dz):
                self.water_map[x, z] = self.surface_blocks[x][z] in WATER_BLOCKS
                self.river_map[x, z] = self.world_slice.getBiomeAt(x, 100, z) == 'river'
                self.structure_map[x, z] = self.surface_blocks[x][z] in MANMADE_BLOCKS

    def __generate_slope_map(self, ignore_trees=True):
        x1, z1, dx, dz = self.world_slice.rect
        self.slope_map = np.zeros((dx, dz))

        for x in range(dx):
            for z in range(dz):

                if x - 1 > 0:
                    self.slope_map[x, z] += 0.1 * abs(self.heightmap[x, z] - self.heightmap[x - 1, z])
                if x + 1 < dx:
                    self.slope_map[x, z] += 0.1 * abs(self.heightmap[x, z] - self.heightmap[x + 1, z])

                if z - 1 > 0:
                    self.slope_map[x, z] += 0.1 * abs(self.heightmap[x, z] - self.heightmap[x, z - 1])
                if z + 1 < dz:
                    self.slope_map[x, z] += 0.1 * abs(self.heightmap[x, z] - self.heightmap[x, z + 1])

        self.slope_map = np.clip(self.slope_map, 0, 2)

    def get_average_height_in_rect(self, rect: Rect):
        sum = np.sum(self.heightmap[rect.offset.x:rect.offset.x + rect.size.x, rect.offset.y:rect.offset.y + rect.size.y], axis=(0, 1))
        average = sum / (rect.size.x * rect.size.y)
        return round(average)

    def get_slope_in_rect(self, rect: Rect):
        sum = np.sum(self.slope_map[rect.offset.x:rect.offset.x + rect.size.x, rect.offset.y:rect.offset.y + rect.size.y], axis=(0, 1))
        # average = sum / (rect.size.x * rect.size.y)
        return sum

    def get_water_blocks_in_rect(self, rect: Rect):
        sum = np.sum(self.water_map[rect.offset.x:rect.offset.x + rect.size.x, rect.offset.y:rect.offset.y + rect.size.y], axis=(0, 1))
        return sum

    def get_best_build_location(self, size=50, margin=0):
        best_score = -math.inf
        best_loc = ivec2(0, 0)

        if margin == 0:
            margin = round(self.slope_map.shape[0] * 0.2)

        for x in range(margin, self.slope_map.shape[0] - size - margin, 10):
            for z in range(margin, self.slope_map.shape[1] - size - margin, 10):
                rect = Rect(offset=ivec2(x, z), size=ivec2(size, size))
                score = -self.get_slope_in_rect(rect)
                score -= self.get_water_blocks_in_rect(rect)
                if score > best_score:
                    best_score = score
                    best_loc = rect.middle

        print("best loc: ", best_loc)
        print(best_score)
        return best_loc

    def check_blocks_for_type(self, blocks_to_check: List[ivec3], types: List[str]):
        x1, z1, dx, dz = self.world_slice.rect
        tested_positive = []
        for block in blocks_to_check:
            if self.world_slice.getBlockAt(x1 + block.x, block.y, z1 + block.z) in types:
                tested_positive.append(block)
        return tested_positive

    def get_non_air_blocks(self, blocks_to_check: List[ivec3]):
        x1, z1, dx, dz = self.world_slice.rect
        tested_positive = []
        for block in blocks_to_check:
            if self.world_slice.getBlockAt(x1 + block.x, block.y, z1 + block.z) not in AIR_BLOCKS:
                tested_positive.append(block)
        return tested_positive

    # simple wrapper so we can use local coordinates and ivec3's to get block data
    def get_block_at(self, position: ivec3):
        x1, z1, dx, dz = self.world_slice.rect
        return self.world_slice.getBlockAt(x1 + position.x, position.y, z1 + position.z)

    def get_compound_at(self, position: ivec3):
        x1, z1, dx, dz = self.world_slice.rect
        return self.world_slice.getBlockCompoundAt(x1 + position.x, position.y, z1 + position.z)
