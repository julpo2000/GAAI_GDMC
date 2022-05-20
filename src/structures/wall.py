from typing import List
import numpy as np
from scipy import ndimage, signal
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


WALL_THICCNESS             = 3  # Half the thickness of the wall, including the center. Must be at least 2.
WALL_HEIGHT                = 3  # Distance between the wall base and the top of the wall
WALL_GROUND_PENETRATION    = 2  # Number of blocks the wall penetrates into the ground
WALL_SMOOTHING_WINDOW_SIZE = 10 # Size of the sliding window used to smooth the wall height

WALL_PALETTE_OUTER = (
    20 * ["cobblestone"] +
     8 * ["andesite", "stone"] +
     6 * ["cracked_stone_bricks"] +
     4 * ["stone_bricks"] +
     # 4 * ["dead_horn_coral_block", "dead_fire_coral_block", "dead_bubble_coral_block"] +
     2 * ["stone_brick_slab", "cobblestone_slab", "andesite_slab", "mossy_cobblestone", "mossy_stone_bricks"] +
     1 * ["chiseled_stone_bricks"] +
     2 * ["air"] # This GREATLY influences how strong the wall looks
)

WALL_PALETTE_INNER = (
    3 * ["cobblestone"] +
    2 * ["andesite", "stone", "stone_bricks", "cracked_stone_bricks"]
)



WALL_BASE_HEIGHT_PERCENTILE = 50 # Percentile of world heights for a wall segment that is used as the base height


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
    core_points  = tuple(np.concatenate([np.array(wall.core_points) for wall in walls], axis=1))
    core_heights = world_data.heightmap[core_points]

    # Set a maximum for the height of the ground on which we are allowed to build a full wall.
    # The goal here is that natural hills are incorporated into the wall: we don't need to build on
    # top of them!
    max_base_height = np.mean(core_heights) + .5*np.std(core_heights)

    core_top_heights = np.minimum(core_heights, max_base_height) + WALL_HEIGHT
    core_top_heights = signal.savgol_filter( # We can use a wrap filter, since the points are circular
        core_top_heights, window_length=WALL_SMOOTHING_WINDOW_SIZE, polyorder=1, mode="wrap"
    )

    # Re-dilate the core points using a greyscale dilation, to compute heights.
    top_height_map = np.zeros(shape=world_data.build_rect.size, dtype=int)
    top_height_map[core_points] = core_top_heights
    for _ in range(WALL_THICCNESS-1):
        top_height_map = ndimage.grey_dilation(top_height_map, footprint=[[0,1,0],[1,1,1],[0,1,0]])

    # Get points and heights
    points      = np.nonzero(top_height_map)
    heights     = world_data.heightmap[points]
    top_heights = top_height_map[points]

    # Get inner and outer points
    inner_point_map = np.zeros(shape=world_data.build_rect.size, dtype=int)
    inner_point_map[core_points] = 1
    if WALL_THICCNESS > 2:
        inner_point_map = ndimage.binary_dilation(inner_point_map, iterations=WALL_THICCNESS-2)
    # point_map       = ndimage.binary_dilation(inner_point_map)
    # outer_point_map = point_map - inner_point_map
    # inner_points = np.nonzero(inner_point_map)
    # outer_points = np.nonzero(outer_point_map)

    # Build the wall
    for i, (height, top_height) in enumerate(zip(heights, top_heights)):
        if height > top_height:
            continue

        point = ivec2(points[0][i], points[1][i])
        is_inner = (inner_point_map[point.x, point.y] != 0)

        if is_inner:
            if height <= top_height - 1:
                placeCuboid(
                    itf,
                    addY(point, height - WALL_GROUND_PENETRATION),
                    addY(point, top_height - 1),
                    Block(WALL_PALETTE_INNER)
                )
            if height <= top_height:
                itf.placeBlock(addY(point, top_height), Block("stone_bricks"))

        else: # outer
            placeCuboid(
                itf,
                addY(point, height - WALL_GROUND_PENETRATION),
                addY(point, top_height + 1),
                Block(WALL_PALETTE_OUTER)
            )


def build_wall_old(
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
        real_core_points = tuple(np.array(wall.core_points)[:,real_wall_map[wall.core_points] != 0])

        if not real_core_points:
            continue

        # Re-dilate the middle points
        real_wall_segment_map = np.zeros(wall_map.shape, dtype=int)
        real_wall_segment_map[real_core_points] = 1
        real_wall_segment_map = ndimage.binary_dilation(real_wall_segment_map, iterations=WALL_THICCNESS-1)
        real_wall_segment_points = np.nonzero(real_wall_segment_map)

        # Get heights
        heights = world_data.heightmap[real_wall_segment_points]
        core_heights = world_data.heightmap[real_core_points]

        # Compute wall top height
        base_height = np.percentile(core_heights, WALL_BASE_HEIGHT_PERCENTILE)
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
            [ivec3(real_core_points[0][i], top_height-1, real_core_points[1][i]) for i in range(len(core_heights))],
            Block("spruce_planks")
        )
        placeList(
            itf,
            [ivec3(real_core_points[0][i], top_height, real_core_points[1][i]) for i in range(len(core_heights))],
            Block("air")
        )

        # Place node indicator
        # placeArea(itf, Area(addY(wall.nodes[0], top_height + 5), ivec3(1,3,1)), Block("red_concrete"))
