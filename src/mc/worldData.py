from dataclasses import dataclass, field
from .vectorUtil import Area
from typing import Union, Optional, List
from gdpc.worldLoader import WorldSlice
from .interface import getWorldSlice


@dataclass
class WorldData:
    area:      Area
    world_slice: WorldSlice = field(init=False)
    heightmap: WorldSlice = field(init=False)
    biomes: List[str] = field(init=False)

    def __post_init__(self):
        self.world_slice = getWorldSlice(self.area.toRect())
        self.heightmap = self.world_slice.heightmaps["MOTION_BLOCKING_NO_LEAVES"]
        self.biomes = self.grid_search_biomes()

    def grid_search_biomes(self):
        biomes = []
        x1, z1, dx, dz = self.world_slice.rect

        # stepping through the worldslice in steps of 16 blocks
        for x in range(0, dx, 16):
            for z in range(0, dz, 16):
                biomes.append(self.world_slice.getBiomeAt(x, 100, z))
        return list(set(biomes))    # remove duplicate biomes



