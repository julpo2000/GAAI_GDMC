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
WALL_HEIGHT                = 4  # Distance between the wall base and the top of the wall, excluding the parapet
WALL_PARAPET_HEIGHT        = 1  # Height of the wall's parapet
WALL_GATE_HEIGHT           = 5  # Height of the wall gates
WALL_BRIDGE_HEIGHT         = 7  # Height of the bridges over wall gates. Must be greater than WALL_GATE_HEIGHT.
WALL_GROUND_PENETRATION    = 2  # Number of blocks the wall penetrates into the ground
WALL_SMOOTHING_WINDOW_SIZE = 9  # Size of the sliding window used to smooth the wall heights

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
    20 * ["cobblestone"] +
    15 * ["andesite", "stone", "stone_bricks", "cracked_stone_bricks"] +
     2 * ["mossy_stone_bricks"] +
     1 * ["stone_brick_slab"]
)

WALL_PALETTE_WALKWAY = "stone_bricks"


# ==================================================================================================
# Implementation
# ==================================================================================================


def build_wall(
    itf: Interface,
    walls: List[Wall],
    world_data: WorldData,
    road_map: np.ndarray
):
    if not walls:
        return

    core_points  = tuple(np.concatenate([np.array(wall.core_points) for wall in walls], axis=1))

    # Remove points too close to a road. We do this before smoothing top heights to ensure that both
    # ends of the wall gap will get a similar height. We could also do it after dilating the core
    # points to hug the roads more closely, at the cost of not getting outer walls inside the gap.
    # TODO: add gates
    # core_points = tuple(np.array(core_points)[:,dilated_road_map[core_points] == 0])

    core_heights = world_data.heightmap[core_points]

    # Set a maximum for the height of the ground on which we are allowed to build a full wall.
    # The goal here is that natural hills are incorporated into the wall: we don't need to build on
    # top of them!
    max_base_height = np.mean(core_heights) + .5*np.std(core_heights)

    # Set a minimum for the height of the ground on which we are allowed to build any wall at all.
    # This is to prevent us from building walls in ravines. It's much more generous than the max
    # height.
    min_base_height = np.mean(core_heights) - max(2*np.std(core_heights), 1.5*WALL_HEIGHT)

    dilated_road_map = ndimage.binary_dilation(road_map, iterations=2)
    core_top_heights = (
        np.clip(core_heights, min_base_height, max_base_height) +
        np.where(dilated_road_map[core_points], WALL_BRIDGE_HEIGHT, WALL_HEIGHT)
    )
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

    # Artificially increase the heights above roads, to create gates/bridges
    eroded_road_map = ndimage.binary_erosion(road_map, iterations=1)
    heights[road_map[points] != 0] += WALL_GATE_HEIGHT - 1
    heights[eroded_road_map[points] != 0] += 1 # Make a simple hardcoded arch

    # Get inner and outer points
    inner_point_map = np.zeros(shape=world_data.build_rect.size, dtype=int)
    inner_point_map[core_points] = 1
    if WALL_THICCNESS > 2:
        inner_point_map = ndimage.binary_dilation(inner_point_map, iterations=WALL_THICCNESS-2)

    # Build the wall
    for i, (height, top_height) in enumerate(zip(heights, top_heights)):
        if height > top_height or height < min_base_height:
            continue

        point = ivec2(points[0][i], points[1][i])
        is_inner = (inner_point_map[point.x, point.y] != 0)
        bottom_height = height if road_map[point.x, point.y] != 0 else height - WALL_GROUND_PENETRATION

        if is_inner:
            if bottom_height <= top_height - 1:
                placeCuboid(
                    itf,
                    addY(point, bottom_height),
                    addY(point, top_height - 1),
                    Block(WALL_PALETTE_INNER)
                )
            itf.placeBlock(addY(point, top_height), Block(WALL_PALETTE_WALKWAY))

        else: # outer
            full_height = top_height + WALL_PARAPET_HEIGHT
            height_diff = full_height - height + 1
            # Height thresholds for the outer thick-thin-thick pattern
            height_threshold_1 = int(np.ceil (np.random.uniform(0.0, 0.25) * height_diff))
            height_threshold_2 = int(np.floor(np.random.uniform(0.5, 0.75) * height_diff))
            placeCuboid(
                itf,
                addY(point, bottom_height),
                addY(point, height + height_threshold_1 - 1),
                Block(WALL_PALETTE_OUTER)
            )
            placeCuboid(
                itf,
                addY(point, height + height_threshold_2),
                addY(point, full_height),
                Block(WALL_PALETTE_OUTER)
            )
