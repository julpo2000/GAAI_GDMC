from copy import deepcopy
from typing import List, Tuple, Union
from dataclasses import dataclass, field
from operator import itemgetter

import numpy as np
import matplotlib.pyplot as plt
from glm import ivec2, ivec3
from gdpc.world_slice import WorldSlice
from gdpc.lookup import VINES

from names.generate_names import generate_cityname

from gdpc.vector_tools import Rect, addY, dropY
from mc.legacy_functions import sum_of_rect
from gdpc.transform import Transform
from gdpc.editor import Editor
from .static_block_lists import TREE_BLOCKS, WATER_BLOCKS, MANMADE_BLOCKS, AIR_BLOCKS, RANDOM_SHIT_IN_TREES


@dataclass
class WorldData:
    build_rect: Rect
    debug_plot: bool
    world_slice: WorldSlice = field(init=False)
    heightmap: np.ndarray = field(init=False)

    biomes: List[str] = field(init=False)
    wood_types: List[str] = field(init=False)
    city_name: str = field(default_factory=generate_cityname)

    surface_blocks: List[List[str]] = field(init=False)
    tree_map: np.ndarray = field(init=False)
    river_map: np.ndarray = field(init=False)
    water_map: np.ndarray = field(init=False)
    slope_map: np.ndarray = field(init=False)
    structure_map: np.ndarray = field(init=False)

    def __post_init__(self):
        self.world_slice = Editor().loadWorldSlice(self.build_rect)
        self.heightmap = self.world_slice.heightmaps["MOTION_BLOCKING_NO_LEAVES"][:,:]
        self.biomes = self.__grid_search_biomes()

        self.surface_blocks = self.__get_surface_blocks()
        self.__generate_feature_maps()
        self.__generate_slope_map()

        if self.debug_plot:
            imgs = [self.heightmap, self.tree_map, self.water_map, self.river_map, self.slope_map, self.structure_map]
            labels = ['height map', 'tree map', 'water map', 'river map', 'slope map', 'structure map']
            fig = plt.figure()
            for i, (img, label) in enumerate(zip(imgs, labels)):
                fig.add_subplot(2, 3, i + 1)
                plt.imshow(img, origin='lower')
                plt.title(label)
            plt.show()

    def __grid_search_biomes(self):
        biomes = []
        dx, dz = self.world_slice.rect.size

        # stepping through the worldslice in steps of 16 blocks
        for x in range(0, dx, 16):
            for z in range(0, dz, 16):
                biomes.append(self.world_slice.getBiome(ivec3(x, 100, z)))
        return list(set(biomes))    # remove duplicate biomes

    def __get_surface_blocks(self):
        # get names of every block on the surface
        # also removes tree stems from heightmap
        dx, dz = self.world_slice.rect.size
        surface_blocks = [[0]*dz for i in range(dx)]
        self.tree_map = np.zeros((dx, dz))
        self.wood_types = []

        for x in range(dx):
            for z in range(dz):
                surface_blocks[x][z] = self.world_slice.getBlock(ivec3(x, self.heightmap[x][z] - 1, z))

                if surface_blocks[x][z].id in list(TREE_BLOCKS):
                    self.tree_map[x, z] = 1
                    self.wood_types.append(surface_blocks[x][z].id.partition(":")[2].rpartition("_")[0])

                    while surface_blocks[x][z].id in list(TREE_BLOCKS | RANDOM_SHIT_IN_TREES | VINES | {'minecraft:air'}):
                        self.heightmap[x][z] -= 1
                        surface_blocks[x][z] = self.world_slice.getBlock(ivec3(x, self.heightmap[x][z] - 1, z))

        self.wood_types = list(set(self.wood_types))
        self.wood_types = [wood for wood in self.wood_types if not ("mushroom" in wood or wood == "")]
        return surface_blocks

    def __generate_feature_maps(self):
        # x1, z1, dx, dz = self.world_slice.rect
        dx, dz = self.world_slice.rect.size

        self.water_map = np.zeros((dx, dz), dtype=int)
        self.river_map = np.zeros((dx, dz), dtype=int)
        self.structure_map = np.zeros((dx, dz), dtype=int)

        for x in range(dx):
            for z in range(dz):
                self.water_map[x, z] = self.surface_blocks[x][z].id in list(WATER_BLOCKS)
                self.river_map[x, z] = self.world_slice.getBiome(ivec3(x, 100, z)) == 'river'

                # TODO fix when we have new list of all MANMADE_BLOCKS
                self.structure_map[x, z] = self.surface_blocks[x][z].id in list(MANMADE_BLOCKS)
                # self.structure_map[x, z] = 0

    def __generate_slope_map(self):
        # x1, z1, dx, dz = self.world_slice.rect
        dx, dz = self.world_slice.rect.size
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

        self.slope_map = np.clip(self.slope_map, 0, 4)

    def get_average_height_in_rect(self, rect: Rect, global_coord=False):
        temp_rect = deepcopy(rect)
        if global_coord:
            temp_rect.offset -= self.world_slice.rect.offset
        sum = sum_of_rect(temp_rect, np.array(self.heightmap))
        average = sum / (temp_rect.size.x * temp_rect.size.y)
        return round(average)

    def get_best_build_location(self, size=30, step_resolution=15, margin=0):
        return self.get_good_build_locations(size, step_resolution, margin, top_n=1)[0][0]

    def get_good_build_locations(self, size=30, step_resolution=15, margin=0, top_n=10):
        options: List[Tuple[ivec2, float]] = []

        if margin == 0:
            margin = round(self.slope_map.shape[0] * 0.2)

        for x in range(margin, self.slope_map.shape[0] - margin - size, step_resolution):
            for z in range(margin, self.slope_map.shape[1] - margin - size, step_resolution):
                rect = Rect(offset=ivec2(x, z), size=ivec2(size, size))
                score = 0
                score -= sum_of_rect(rect, self.slope_map)
                score -= sum_of_rect(rect, self.water_map)
                score -= 2*sum_of_rect(rect, self.structure_map)
                options.append((ivec2(rect.middle.x, rect.middle.y), score))

        sorted_options = sorted(options, key=itemgetter(1), reverse=True)
        if len(sorted_options) < top_n:
            return sorted_options
        else:
            return sorted_options[:top_n]

    def check_blocks_for_type(self, blocks_to_check: List[ivec3], types: Union[List[str], set], inverse=False, offset: ivec3 = None):
        types = list(types)
        dx, dz = self.world_slice.rect.size
        x1 = 0
        y1 = 0
        z1 = 0
        if offset is not None:
            x1 = offset.x
            y1 = offset.y
            z1 = offset.z

        tested_positive = []
        for block in blocks_to_check:
            if inverse:
                if self.world_slice.getBlock(ivec3(x1 + block.x, y1 + block.y, z1 + block.z)) not in types:
                    tested_positive.append(block)
            else:
                if self.world_slice.getBlock(ivec3(x1 + block.x, y1 + block.y, z1 + block.z)) in types:
                    tested_positive.append(block)
        return tested_positive

    def get_non_air_blocks(self, blocks_to_check: List[ivec3], offset: ivec3 = None):
        dx, dz = self.world_slice.rect.size
        y1 = 0
        if offset is not None:
            x1 = offset.x
            y1 = offset.y
            z1 = offset.z

        tested_positive = []
        for block in blocks_to_check:
            if self.world_slice.getBlock(ivec3(block.x, y1 + block.y, block.z)) not in list(AIR_BLOCKS):
                tested_positive.append(block)
        return tested_positive

    # simple wrapper so we can use local coordinates and ivec3's to get block data
    def get_block_at(self, position: ivec3):
        # dx, dz = self.world_slice.rect.size
        return self.world_slice.getBlock(ivec3(position.x, position.y, position.z))

    def get_compound_at(self, position: ivec3):
        # x1, z1, dx, dz = self.world_slice.rect
        return self.world_slice.getBlockStateTag(ivec3(position.x, position.y, position.z))

    def map_space_transform(self, local_transform: Transform):
        """ Returns a Transform that transforms vectors that are local with respect to
            [local_transform] to vectors that are local with respect to this class """
        return Transform(addY(self.build_rect.offset)).invCompose(local_transform)

    def to_map_space_2D(self, local_transform: Transform, local_vec: ivec2):
        """ Converts [local_vec], given in local coordinates with respect to [local_transform], to a
            vector that is local with respect to this class """
        return dropY(local_transform.apply(addY(local_vec))) - self.build_rect.offset

    def to_map_space_3D(self, local_transform: Transform, local_vec: ivec3):
        """ Converts [local_vec], given in local coordinates with respect to [local_transform], to a
            vector that is local with respect to this class """
        return local_transform.apply(local_vec) - addY(self.build_rect.offset)
