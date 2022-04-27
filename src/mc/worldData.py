from dataclasses import dataclass, field
from .vectorUtil import Area
from typing import Union, Optional, List
from gdpc.worldLoader import WorldSlice
from .interface import getWorldSlice
import numpy as np
from .static_block_lists import TREE_LOGS, WATER_BLOCKS, MANMADE_BLOCKS
import matplotlib.pyplot as plt


@dataclass
class WorldData:
    area: Area
    debug_plot: bool
    world_slice: WorldSlice = field(init=False)
    heightmap: np.array = field(init=False)

    biomes: List[str] = field(init=False)
    trees: List[str] = field(init=False)

    surface_blocks: List[List[str]] = field(init=False)
    tree_map: np.array = field(init=False)
    river_map: np.array = field(init=False)
    water_map: np.array = field(init=False)
    slope_map: np.array = field(init=False)
    structure_map: np.array = field(init=False)

    def __post_init__(self):
        self.world_slice = getWorldSlice(self.area.toRect())
        self.heightmap = self.world_slice.heightmaps["MOTION_BLOCKING_NO_LEAVES"]
        self.biomes = self.grid_search_biomes()
        self.surface_blocks = self.get_surface_blocks()

        self.generate_feature_maps()
        self.generate_slope_map()

        if self.debug_plot:
            imgs = [self.tree_map, self.water_map, self.river_map, self.slope_map, self.structure_map]
            labels = ['tree map', 'water map', 'river map', 'slope map', 'structure map']
            fig = plt.figure()
            for i in range(len(imgs)):
                fig.add_subplot(2, 3, i + 1)
                plt.imshow(imgs[i], origin='lower')
                plt.title(labels[i])
            plt.show()

    def grid_search_biomes(self):
        biomes = []
        x1, z1, dx, dz = self.world_slice.rect

        # stepping through the worldslice in steps of 16 blocks
        for x in range(0, dx, 16):
            for z in range(0, dz, 16):
                biomes.append(self.world_slice.getBiomeAt(x, 100, z))
        return list(set(biomes))    # remove duplicate biomes

    def get_surface_blocks(self):
        # get names of every block on the surface
        x1, z1, dx, dz = self.world_slice.rect
        surface_blocks = [[0]*dz for i in range(dx)]
        for x in range(dx):
            for z in range(dz):
                surface_blocks[x][z] = self.world_slice.getBlockAt(x1 + x, self.heightmap[x][z] - 1, z1 + z)

        return surface_blocks

    def generate_feature_maps(self):
        x1, z1, dx, dz = self.world_slice.rect
        self.tree_map = np.zeros((dx, dz))
        self.water_map = np.zeros((dx, dz))
        self.river_map = np.zeros((dx, dz))
        self.structure_map = np.zeros((dx, dz))

        self.trees = []

        for x in range(dx):
            for z in range(dz):
                if self.surface_blocks[x][z] in TREE_LOGS:
                    self.tree_map[x, z] = 1
                    self.trees.append(self.surface_blocks[x][z])

                self.water_map[x, z] = self.surface_blocks[x][z] in WATER_BLOCKS
                self.river_map[x, z] = self.world_slice.getBiomeAt(x, 100, z) == 'river'
                self.structure_map[x, z] = self.surface_blocks[x][z] in MANMADE_BLOCKS

        self.trees = list(set(self.trees))

    def generate_slope_map(self):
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

        self.slope_map = np.clip(self.slope_map, 0, 1)

