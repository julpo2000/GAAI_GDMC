from typing import List
import numpy as np
from scipy import ndimage
from glm import ivec3

from mc.vectorUtil import addY, Area
from mc.interface import Interface
from mc.block import Block
from mc.geometry import placeArea, placeList
from mc.worldData import WorldData

from agents.wall import Wall


# ==================================================================================================
# Constants
# ==================================================================================================


WALL_THICCNESS  = 2 # MUST BE THE SAME AS WALL_AGENT.PY'S. Cannot import due to circularity
WALL_HEIGHT_MIN = 3 # Minimum distance between the ground and the top of the wall


# ==================================================================================================
# Implementation
# ==================================================================================================


def build_wall(
    itf: Interface,
    walls: List[Wall],
    wall_map: np.ndarray,
    world_data: WorldData,
    road_map: np.ndarray
):
    wall_points = np.nonzero(wall_map)
    heights = world_data.heightmap[wall_points]

    # Set a maximum for the height of the ground on which we are allowed to build a wall.
    # The goal here is that natural hills are incorporated into the wall: we don't need to build on
    # top of them!
    max_base_height = np.mean(heights) + max(1.2*np.std(heights), WALL_HEIGHT_MIN+1)

    real_wall_points = tuple(np.array(wall_points)[:,heights <= max_base_height])
    real_wall_map = np.zeros(wall_map.shape, dtype=int)
    real_wall_map[real_wall_points] = 1

    for wall in walls:
        real_middle_points = tuple(np.array(wall.middle_points)[:,real_wall_map[wall.middle_points] != 0])

        # Re-dilate the middle points
        real_wall_segment_map = np.zeros(wall_map.shape, dtype=int)
        real_wall_segment_map[real_middle_points] = 1
        real_wall_segment_map = ndimage.binary_dilation(real_wall_segment_map, iterations=WALL_THICCNESS-1)
        real_wall_segment_points = np.nonzero(real_wall_segment_map)

        # Build wall blueprint
        heights = world_data.heightmap[real_wall_segment_points]
        placeList(
            itf,
            [ivec3(real_wall_segment_points[0][i], heights[i], real_wall_segment_points[1][i]) for i in range(len(heights))],
            Block("stone_bricks")
        )

        # Overwrite middles
        heights = world_data.heightmap[real_middle_points]
        placeList(
            itf,
            [ivec3(real_middle_points[0][i], heights[i], real_middle_points[1][i]) for i in range(len(heights))],
            Block("spruce_planks")
        )

        # Place node indicator
        startHeight = world_data.heightmap[tuple(wall.nodes[0])]
        placeArea(itf, Area(addY(wall.nodes[0], startHeight + 1), ivec3(1,3,1)), Block("red_concrete"))
