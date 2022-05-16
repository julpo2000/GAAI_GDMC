from typing import List
import numpy as np
from glm import ivec3

from mc.vectorUtil import addY, Area
from mc.interface import Interface
from mc.block import Block
from mc.geometry import placeArea, placeList
from mc.worldData import WorldData

from agents.wall import Wall


def build_wall(
    itf: Interface,
    walls: List[Wall],
    wall_map: np.ndarray,
    world_data: WorldData,
    road_map: np.ndarray
):
    pixels = np.nonzero(wall_map)
    heights = world_data.heightmap[pixels]
    placeList(
        itf,
        [ivec3(pixels[0][i], heights[i], pixels[1][i]) for i in range(len(heights))],
        Block("stone_bricks")
    )

    for wall in walls:
        # Overwrite middles
        heights = world_data.heightmap[wall.middle_points]
        placeList(
            itf,
            [ivec3(wall.middle_points[0][i], heights[i], wall.middle_points[1][i]) for i in range(len(heights))],
            Block("spruce_planks")
        )

        # Place node indicator
        startHeight = world_data.heightmap[tuple(wall.nodes[0])]
        placeArea(itf, Area(addY(wall.nodes[0], startHeight + 1), ivec3(1,3,1)), Block("red_concrete"))
