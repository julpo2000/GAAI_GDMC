from typing import List
import numpy as np
from scipy import ndimage
from glm import ivec2, ivec3

from mc.vectorUtil import addY, Area
from mc.interface import Interface
from mc.block import Block
from mc.geometry import placeArea, placeCuboid, placeList
from mc.worldData import WorldData

from agents.wall import Wall


# ==================================================================================================
# Constants
# ==================================================================================================


WALL_THICCNESS  = 2 # MUST BE THE SAME AS WALL_AGENT.PY'S. Cannot import due to circularity

WALL_HEIGHT = 3 # Distance between the wall base and the top of the wall
WALL_BASE_HEIGHT_PERCENTILE = 50 # Percentile of world heights for a wall segment that is used as the base height
WALL_GROUND_PENETRATION = 2 # Number of blocks the wall penetrates into the ground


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
    max_base_height = np.mean(heights) + max(1.5*np.std(heights), WALL_HEIGHT+2)

    real_wall_points = tuple(np.array(wall_points)[:,heights <= max_base_height])
    real_wall_map = np.zeros(wall_map.shape, dtype=int)
    real_wall_map[real_wall_points] = 1

    for wall in walls:
        real_middle_points = tuple(np.array(wall.middle_points)[:,real_wall_map[wall.middle_points] != 0])

        if not real_middle_points:
            continue

        # Re-dilate the middle points
        real_wall_segment_map = np.zeros(wall_map.shape, dtype=int)
        real_wall_segment_map[real_middle_points] = 1
        real_wall_segment_map = ndimage.binary_dilation(real_wall_segment_map, iterations=WALL_THICCNESS-1)
        real_wall_segment_points = np.nonzero(real_wall_segment_map)

        # Get heights
        heights = world_data.heightmap[real_wall_segment_points]
        middle_heights = world_data.heightmap[real_middle_points]

        # Compute wall top height
        base_height = np.percentile(middle_heights, WALL_BASE_HEIGHT_PERCENTILE)
        top_height = base_height + WALL_HEIGHT

        # Build wall
        for i, height in enumerate(heights):
            if height >= top_height:
                continue
            point = ivec2(real_wall_segment_points[0][i], real_wall_segment_points[1][i])
            placeCuboid(
                itf,
                addY(point, height - WALL_GROUND_PENETRATION),
                addY(point, top_height),
                Block("stone_bricks")
            )

        # Overwrite middles
        placeList(
            itf,
            [ivec3(real_middle_points[0][i], top_height-1, real_middle_points[1][i]) for i in range(len(middle_heights))],
            Block("spruce_planks")
        )
        placeList(
            itf,
            [ivec3(real_middle_points[0][i], top_height, real_middle_points[1][i]) for i in range(len(middle_heights))],
            Block("air")
        )

        # Place node indicator
        # placeArea(itf, Area(addY(wall.nodes[0], top_height + 5), ivec3(1,3,1)), Block("red_concrete"))
