from typing import Dict, List, Optional
import random
from glm import ivec2, ivec3

from util.util import clamp, eprint

from mc.vectorUtil import Area, Rect, Transform, addY, dropY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeRect, placeRectOutline
from mc.model import Model
from mc.worldData import WorldData

from structures.util import doorToBottomTransform
from structures.foundation import SolidFoundation
from structures.roof import build_basic_roof

import models


# ==================================================================================================
# Constants
# ==================================================================================================


BLOCK_LENGTH = 5 # Length of a single house block
FLOOR_HEIGHT = 5 # Height of each house floor; distance between floors
BASE_HEIGHT  = 3 # Excluding blocks above door height
WALL_PROTRUSION = 2 # The number of blocks that the wall extends outwards; thickness-1

OAK = {"minecraft:spruce_log": "minecraft:oak_log", "minecraft:spruce_stairs": "minecraft:oak_stairs", "minecraft:spruce_fence": "minecraft:oak_fence", "minecraft:spruce_button": "minecraft:oak_button", "minecraft:spruce_wall_sign": "minecraft:oak_wall_sign", "minecraft:spruce_door": "minecraft:oak_door"}
BIRCH = {"minecraft:spruce_log": "minecraft:birch_log", "minecraft:spruce_stairs": "minecraft:birch_stairs", "minecraft:spruce_fence": "minecraft:birch_fence", "minecraft:spruce_button": "minecraft:birch_button", "minecraft:spruce_wall_sign": "minecraft:birch_wall_sign", "minecraft:spruce_door": "minecraft:birch_door"}
JUNGLE = {"minecraft:spruce_log": "minecraft:jungle_log", "minecraft:spruce_stairs": "minecraft:jungle_stairs", "minecraft:spruce_fence": "minecraft:jungle_fence", "minecraft:spruce_button": "minecraft:jungle_button", "minecraft:spruce_wall_sign": "minecraft:jungle_wall_sign", "minecraft:spruce_door": "minecraft:jungle_door"}
ACACIA = {"minecraft:spruce_log": "minecraft:acacia_log", "minecraft:spruce_stairs": "minecraft:acacia_stairs", "minecraft:spruce_fence": "minecraft:acacia_fence", "minecraft:spruce_button": "minecraft:acacia_button", "minecraft:spruce_wall_sign": "minecraft:acacia_wall_sign", "minecraft:spruce_door": "minecraft:acacia_door"}
DARK_OAK = {"minecraft:spruce_log": "minecraft:dark_oak_log", "minecraft:spruce_stairs": "minecraft:dark_oak_stairs", "minecraft:spruce_fence": "minecraft:dark_oak_fence", "minecraft:spruce_button": "minecraft:dark_oak_button", "minecraft:spruce_wall_sign": "minecraft:dark_oak_wall_sign", "minecraft:spruce_door": "minecraft:dark_oak_door"}


# ==================================================================================================
# Implementation
# ==================================================================================================


def build_in_plot(itf: Interface, world_data: WorldData, plot_rect: Rect, floorY: int, doorPosition: ivec2, wood: str):
    transform, size, doorX = doorToBottomTransform(plot_rect, doorPosition)
    transform.translation.y += floorY - BASE_HEIGHT # build the base "below the plot"

    # This is the upper bound. We could make a smaller house too, of course.
    size_in_blocks_2D = (size - 2*WALL_PROTRUSION - 1) / (BLOCK_LENGTH-1)

    # Limit the ratio between length and width
    for axis in [0,1]:
        size_in_blocks_2D[axis] = min(size_in_blocks_2D[axis], 2 * size_in_blocks_2D[1-axis])

    if size_in_blocks_2D.x <= 0 or size_in_blocks_2D.y <= 0:
        eprint("house: plot too small!")
        return

    # Try to center the house in the plot on the x-axis, rather than placing at the far left
    x_offset = ((size.x - 2*WALL_PROTRUSION - 1) % (BLOCK_LENGTH-1)) // 2

    door_block_x = clamp(
        (doorX - WALL_PROTRUSION - 1 - x_offset) // (BLOCK_LENGTH-1),
        0, size_in_blocks_2D.x-1
    )

    height_in_blocks = random.randrange(1, 4)

    build_default(
        itf,
        world_data,
        transform @ Transform(ivec3(x_offset, 0, 0)),
        addY(size_in_blocks_2D, height_in_blocks),
        door_block_x,
        wood
    )


def build_default(
    itf:        Interface,
    world_data: WorldData,
    transform:  Transform,
    size:       ivec3, # In house-blocks, not minecraft blocks!
    doorX:      int,
    wood:       str
):
    if wood == 'minecraft:oak_log':
        substitutions = OAK
        floor_block = Block("oak_planks")
    elif wood == 'minecraft:birch_log':
        substitutions = BIRCH
        floor_block = Block("birch_planks")
    elif wood == 'minecraft:jungle_log':
        substitutions = JUNGLE
        floor_block = Block("jungle_planks")
    elif wood == 'minecraft:acacia_log':
        substitutions = ACACIA
        floor_block = Block("acacia_planks")
    elif wood == 'minecraft:dark_oak_log':
        substitutions = DARK_OAK
        floor_block = Block("dark_oak_planks")
    else:
        substitutions = {}
        floor_block = Block("spruce_planks")

    build(
        itf              = itf,
        world_data       = world_data,
        transform        = transform,
        size             = size,
        door_block_x     = doorX,
        wall_models      = [models.wall3Sign, models.wall3Window],
        wall_models_base = [models.wall3Base],
        floor_block      = floor_block,
        porch_block      = Block("polished_andesite"),
        substitutions    = substitutions
    )


def build(
    itf:              Interface,
    world_data:       WorldData,
    transform:        Transform,
    size:             ivec3, # In house-blocks, not minecraft blocks!
    door_block_x:     int,
    wall_models:      List[Model],
    wall_models_base: Optional[List[Model]],
    floor_block:      Block,
    porch_block:      Block,
    substitutions:    Dict[str, str]
):
    size2D = dropY(size)
    main_rect = Rect(ivec2(0, WALL_PROTRUSION), dropY(size)*(BLOCK_LENGTH-1)+1)

    # Move so that the wall protrusions do not stick out of our local build area
    full_transform = transform @ Transform(ivec3(WALL_PROTRUSION, 0, 0))

    itf.transform.push(full_transform)

    # Clear the area
    placeArea(
        itf,
        main_rect.dilated(1).toArea(BASE_HEIGHT if wall_models_base else 0, size.y * FLOOR_HEIGHT),
        Block("air")
    )

    # If base models are provided, build the base and translate up
    if wall_models_base:
        _buildWalls(itf, size2D, wall_models_base)
        itf.transform.push(Transform(ivec3(0, BASE_HEIGHT, 0)))

    # Build the floors
    for y in range(size.y + 1):
        itf.transform.push(Transform(ivec3(0, y * FLOOR_HEIGHT, 0)))
        _buildFloor(itf, size2D, floor_block)
        if y != size.y: # Don't build walls for the roof floor
            _buildWalls(itf, size2D, wall_models, substitutions)
            if y == 0:
                models.wall3Door.build(itf, Transform(ivec3(door_block_x*(BLOCK_LENGTH-1), 0, 0)), substitutions=substitutions)
        itf.transform.pop(Transform(ivec3(0, y * FLOOR_HEIGHT, 0)))

    # Build the porch
    placeArea(itf, Area(ivec3(door_block_x*(BLOCK_LENGTH-1) + 1, -1, 0), ivec3(3, 1, 3)), porch_block)

    # Build roof
    build_basic_roof(
        itf,
        main_rect,
        size.y * FLOOR_HEIGHT,
        palette_roof_stairs = "stone_brick_stairs",
        palette_roof_full   = "stone_bricks",
        palette_roof_slab   = "stone_brick_slab",
        palette_side_wall   = "white_terracotta",
        vertical = True
    )

    # Remove the buttons around the roof
    placeRectOutline(itf, main_rect.dilated(2), size.y * FLOOR_HEIGHT - 1, Block("air"))

    # Build foundation
    foundation = SolidFoundation(Block(7 * ["stone_bricks"] + ["cracked_stone_bricks"]))
    foundation.build(itf, world_data, main_rect.dilated(WALL_PROTRUSION), -BASE_HEIGHT-1)

    # Undo base translation
    if wall_models_base:
        itf.transform.pop(Transform(ivec3(0, BASE_HEIGHT, 0)))

    itf.transform.pop(full_transform)


def _buildWalls(itf: Interface, size: ivec2, wall_models: List[Model], substitutions: Optional[Dict[str, str]] = None):
    # Build walls
    for _ in range(2):  # East/South, then West/North
        for _ in range(size.x):
            model = random.choice(wall_models)
            model.build(itf, substitutions=substitutions)
            itf.transform.push(Transform(ivec3(BLOCK_LENGTH-1,0,0)))
        _rotate(itf)

        for _ in range(size.y):
            model = random.choice(wall_models)
            model.build(itf, substitutions=substitutions)
            itf.transform.push(Transform(ivec3(BLOCK_LENGTH-1,0,0)))
        _rotate(itf)


def _rotate(itf: Interface):
    itf.transform.push(Transform(
        ivec3(WALL_PROTRUSION, 0, WALL_PROTRUSION),
        1
    ))


def _buildFloor(itf: Interface, size: ivec2, floor_block: Block):
    transform = Transform(ivec3(1, -1, WALL_PROTRUSION+1))
    itf.transform.push(transform)

    placeRect(itf, Rect(size = size*(BLOCK_LENGTH-1) - 1), 0, floor_block)

    itf.transform.pop(transform)
