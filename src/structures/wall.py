import random
from typing import List
import numpy as np
from scipy import ndimage, signal
from glm import ivec2, ivec3

from mc.util import facingVectorToString
from gdpc.vector_tools import UP, Rect, addY, dropY, perpendicular
from gdpc.transform import Transform, rotatedBoxTransform
from gdpc.editor import Editor
from gdpc.block import Block
from gdpc.geometry import placeCuboid
from mc.worldData import WorldData
from mc.legacy_functions import direction_to_rotation, to_axis_vector

from agents.world import World
from agents.wall import Wall

from structures.foundation import SolidFoundation
from structures.util import rotationTransform, get_random_wood_type

import models

# ==================================================================================================
# Constants
# ==================================================================================================


WALL_THICCNESS             = 3  # Half the thickness of the wall, including the center. Must be at least 2.
WALL_HEIGHT                = 5  # Distance between the wall base and the top of the wall, excluding the parapet
WALL_PARAPET_HEIGHT        = 1  # Height of the wall's parapet
WALL_GROUND_PENETRATION    = 2  # Number of blocks the wall penetrates into the ground
WALL_SMOOTHING_WINDOW_SIZE = 9  # Size of the sliding window used to smooth the wall height
WALL_ROAD_OVERLAP          = 1  # Maximum number of blocks that a wall endpoint is allowed to overlap with a road
WALL_LADDER_TOWER_SPACING  = 30 # Approximate number of blocks between wall ladders and towers

WALL_PALETTE_OUTER = [Block(block_name) for block_name in
    20 * ["cobblestone"] +
     8 * ["andesite", "stone"] +
     6 * ["cracked_stone_bricks"] +
     4 * ["stone_bricks"] +
     2 * ["mossy_cobblestone", "mossy_stone_bricks"] +
     1 * ["stone_brick_slab", "cobblestone_slab", "andesite_slab"] +
     1 * ["chiseled_stone_bricks"] +
     1 * [""]] # This GREATLY influences how strong the wall looks

WALL_PALETTE_INNER = [Block(block_name) for block_name in 20 * ["cobblestone"] +
    15 * ["andesite", "stone", "stone_bricks", "cracked_stone_bricks"] +
     2 * ["mossy_stone_bricks"] + 0 * ["stone_brick_slab"]]


WALL_PALETTE_WALKWAY = Block("spruce_planks")

WALL_PALETTE_LADDER_COLUMN = [block for block in WALL_PALETTE_OUTER if block.id != "" and not block.id.endswith("_slab")]

# ==================================================================================================
# Implementation
# ==================================================================================================


def build_wall(
    editor: Editor,
    walls: List[Wall],
    world_data: WorldData,
    road_map: np.ndarray,
    world: World
):
    if not walls:
        return

    MIN_Y_LEVEL = world_data.world_slice.yBegin

    heightmap = world_data.heightmap - MIN_Y_LEVEL

    core_points = tuple(np.concatenate([np.array(wall.core_points) for wall in walls], axis=1))

    # Mark certain points as forbidden
    ravine_map = heightmap < np.mean(heightmap) - max(2*np.std(heightmap), 1.5*WALL_HEIGHT)
    forbidden_map = world_data.structure_map | ravine_map
    if WALL_THICCNESS > 1:
        forbidden_map = ndimage.binary_dilation(forbidden_map, iterations=WALL_THICCNESS-1)
    road_dilation = WALL_THICCNESS - 1 - WALL_ROAD_OVERLAP
    dilated_road_map = ndimage.binary_dilation(road_map, iterations=road_dilation) if road_dilation > 0 else road_map
    forbidden_map |= dilated_road_map

    # Remove forbidden points. We do this before smoothing top heights to ensure that both ends of
    # the resulting wall gaps will get a similar height.
    core_points = tuple(np.array(core_points)[:, forbidden_map[core_points] == 0])

    core_heights = heightmap[core_points]

    # Set a maximum for the height of the ground on which we are allowed to build a full wall.
    # The goal here is that natural hills are incorporated into the wall: we don't need to build on
    # top of them!
    max_base_height = np.mean(core_heights) + .48*np.std(core_heights)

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
    heights     = heightmap[points]
    top_heights = top_height_map[points]

    # Get inner and outer points
    inner_point_map = np.zeros(shape=world_data.build_rect.size, dtype=int)
    inner_point_map[core_points] = 1
    if WALL_THICCNESS > 2:
        inner_point_map = ndimage.binary_dilation(inner_point_map, iterations=WALL_THICCNESS-2)

    # Build the wall
    for i, (height, top_height) in enumerate(zip(heights, top_heights)):
        if height > top_height:
            continue

        point = ivec2(points[0][i], points[1][i])
        is_inner = (inner_point_map[point.x, point.y] != 0)
        bottom_height = height - WALL_GROUND_PENETRATION

        if is_inner:
            if bottom_height <= top_height - 1:
                placeCuboid(
                    editor,
                    addY(point, bottom_height + MIN_Y_LEVEL),
                    addY(point, top_height - 1 + MIN_Y_LEVEL),
                    WALL_PALETTE_INNER
                )
            editor.placeBlock(addY(point, top_height + MIN_Y_LEVEL), WALL_PALETTE_WALKWAY)

        else: # outer
            full_height = top_height + WALL_PARAPET_HEIGHT
            height_diff = full_height - height + 1
            # Height thresholds for the outer thick-thin-thick pattern
            height_threshold_1 = int(np.ceil (np.random.uniform(0.0,  0.22) * height_diff))
            height_threshold_2 = int(np.floor(np.random.uniform(0.55, 0.78) * height_diff))
            placeCuboid(
                editor,
                addY(point, bottom_height + MIN_Y_LEVEL),
                addY(point, height + height_threshold_1 - 1 + MIN_Y_LEVEL),
                WALL_PALETTE_OUTER
            )
            placeCuboid(
                editor,
                addY(point, height + height_threshold_2 + MIN_Y_LEVEL),
                addY(point, full_height + MIN_Y_LEVEL),
                WALL_PALETTE_OUTER
            )

    # Place ladders
    for i in range(0, len(core_points[0])-2*WALL_LADDER_TOWER_SPACING, 2*WALL_LADDER_TOWER_SPACING):
        point_a = ivec2(core_points[0][i]  , core_points[1][i]  )
        point_b = ivec2(core_points[0][i+1], core_points[1][i+1])

        if top_height_map[point_a.x, point_a.y] < core_heights[i]: continue # There's no wall here.

        inner_direction = perpendicular(to_axis_vector(point_a - point_b))
        column_point = point_a + inner_direction * (WALL_THICCNESS-1)
        ladder_point = column_point + inner_direction

        if top_height_map      [ladder_point.x, ladder_point.y]: continue # No ladders inside the wall!
        if world_data.water_map[ladder_point.x, ladder_point.y]: continue # No ladders above water!

        top_height = top_height_map[column_point.x, column_point.y] + WALL_PARAPET_HEIGHT
        placeCuboid(
            editor,
            addY(column_point, heightmap[column_point.x, column_point.y] + MIN_Y_LEVEL),
            addY(column_point, top_height + MIN_Y_LEVEL),
            WALL_PALETTE_OUTER
        )
        placeCuboid(
            editor,
            addY(ladder_point, heightmap[ladder_point.x, ladder_point.y] + MIN_Y_LEVEL),
            addY(ladder_point, top_height + MIN_Y_LEVEL),
            Block("ladder", states={"facing": facingVectorToString(addY(inner_direction))})
        )

    # Place towers
    tower_size = models.simple_wall_tower_bottom.size
    tower_thickness = (max(tower_size.x, tower_size.z) + 1) // 2
    tower_forbidden_map = world.road_map.map | ravine_map
    if tower_thickness > 1:
        tower_forbidden_map = ndimage.binary_dilation(tower_forbidden_map, iterations=tower_thickness-1)
    tower_substitutions = tower_substitution(world)
    for i in range(WALL_LADDER_TOWER_SPACING, len(core_points[0])-WALL_LADDER_TOWER_SPACING, 2*WALL_LADDER_TOWER_SPACING):
        point_a = ivec2(core_points[0][i]  , core_points[1][i]  )
        point_b = ivec2(core_points[0][i+1], core_points[1][i+1])

        if tower_forbidden_map[point_a.x, point_a.y]: continue # Don't build a tower too close to a road or ravine

        top_height = int(top_height_map[point_a.x, point_a.y])
        if top_height < core_heights[i]: continue # There's no wall here.

        inner_direction = perpendicular(to_axis_vector(point_a - point_b))
        outside_door_point = point_a + inner_direction * WALL_THICCNESS

        if top_height_map[outside_door_point.x, outside_door_point.y]: continue # The door should actually be outside the wall

        rotation = direction_to_rotation(inner_direction)

        tower_rect = Rect(point_a - (dropY(tower_size)-1)/2, dropY(tower_size))

        transform, size = rotationTransform(tower_rect, rotation)
        editor.transform.push(transform)

        base_height = int(heightmap[outside_door_point.x, outside_door_point.y]) - 1 + MIN_Y_LEVEL
        top_height  = top_height + WALL_PARAPET_HEIGHT + MIN_Y_LEVEL
        models.simple_wall_tower_bottom.build(editor, Transform(base_height * UP), substitutions=tower_substitutions)
        models.simple_wall_tower_top.build(editor, Transform(top_height * UP), substitutions=tower_substitutions)
        # Build rings last, and twice, to get wall block shapes right
        for _ in range(2):
            for y in range(base_height + models.simple_wall_tower_bottom.size.y, top_height):
                models.simple_wall_tower_ring.build(editor, Transform(y * UP), substitutions=tower_substitutions)
        # Build bottom part a second time, also to get wall shapes right
        models.simple_wall_tower_bottom.build(editor, Transform(base_height * UP), substitutions=tower_substitutions)

        foundation = SolidFoundation(Block("stone_bricks"))
        foundation.build(editor, world_data, Rect(size=size), base_height-1)

        editor.transform.pop(transform)

        # Always build the flag in the same orientation
        models.small_flag.build(
            editor,
            Transform(addY(tower_rect.offset, top_height + models.simple_wall_tower_top.size.y) + ivec3(2,-1,0,)),
            {"minecraft:blue_wool": world.city_color + "_wool"}
        )


def tower_substitution(world: World):
    planks = get_random_wood_type(world.world_data) + "_planks"
    log = get_random_wood_type(world.world_data) + "_log"
    # TODO weighted substitutions post-gdpc update?
    # stone = 4 * ["stone_bricks"] + 2 * ["mossy_stone_bricks"] + ["cracked_stone_bricks"]
    # stone2 = "chiseled_stone_brick" if random.getrandbits(1) else "chiseled_polished_blackstone"
    stone = "stone_bricks"
    stone2 = "chiseled_stone_brick"
    substitutions = {"minecraft:oak_planks": planks,
                     "minecraft:oak_log": log,
                     "minecraft:stone_bricks": stone,
                     "minecraft:mossy_stone_bricks": stone,
                     "minecraft:chiseled_stone_brick": stone2,
                     "minecraft:blue_wall_banner": world.city_color + "_wall_banner"}

    return substitutions
