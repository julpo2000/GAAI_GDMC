from dataclasses import replace
from typing import List, Optional
import random
from glm import ivec2, ivec3
from structures.roof import build_basic_roof

from util.util import clamp, eprint

from mc.vectorUtil import Rect, Transform, addY, dropY
from mc.block import Block
from mc.interface import Interface
from mc.model import Model
from mc.geometry import placeRect

from structures.util import doorToBottomTransform

import models


# ==================================================================================================
# Constants
# ==================================================================================================


BLOCK_LENGTH = 5 # Length of a single house block
FLOOR_HEIGHT = 5 # Height of each house floor; distance between floors
BASE_HEIGHT  = 3 # Excluding blocks above door height
WALL_PROTRUSION = 2 # The number of blocks that the wall extends outwards; thickness-1


# ==================================================================================================
# Implementation
# ==================================================================================================


def build_in_plot(itf: Interface, plot_rect: Rect, floorY: int, doorPosition: ivec2):
    transform, size, doorX = doorToBottomTransform(plot_rect, doorPosition)
    transform.translation.y += floorY - BASE_HEIGHT # build the base "below the plot"

    # This is the upper bound. We could make a smaller house too, of course.
    size_in_blocks_2D = (size - 2*WALL_PROTRUSION - 1) / (BLOCK_LENGTH-1)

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
        transform @ Transform(ivec3(x_offset, 0, 0)),
        addY(size_in_blocks_2D, height_in_blocks),
        door_block_x
    )


def build_default(
    itf:       Interface,
    transform: Transform,
    size:      ivec3, # In house-blocks, not minecraft blocks!
    doorX:     int
):
    build(
        itf              = itf,
        transform        = transform,
        size             = size,
        door_block_x     = doorX,
        wall_models      = [models.wall3Sign, models.wall3Window],
        wall_models_base = [models.wall3Base],
        floor_block      = Block("spruce_planks"),

    )


def build(
    itf:              Interface,
    transform:        Transform,
    size:             ivec3, # In house-blocks, not minecraft blocks!
    door_block_x:     int,
    wall_models:      List[Model],
    wall_models_base: Optional[List[Model]],
    floor_block:      Block,
):
    size2D = dropY(size)

    # Move so that the wall protrusions do not stick out of our local build area
    full_transform = transform @ Transform(ivec3(WALL_PROTRUSION, 0, 0))

    itf.transform.push(full_transform)

    # If base models are provided, build the base and translate up
    if wall_models_base:
        _buildWalls(itf, size2D, wall_models_base)
        itf.transform.push(Transform(ivec3(0, BASE_HEIGHT, 0)))

    # Build the floors
    for y in range(size.y + 1):
        itf.transform.push(Transform(ivec3(0, y * FLOOR_HEIGHT, 0)))
        _buildFloor(itf, size2D, floor_block)
        if y != size.y: # Don't build walls for the roof floor
            _buildWalls(itf, size2D, wall_models)
            if y == 0:
                models.wall3Door.build(itf, Transform(ivec3(door_block_x*(BLOCK_LENGTH-1), 0, 0)))
        itf.transform.pop(Transform(ivec3(0, y * FLOOR_HEIGHT, 0)))

    # Build roof
    build_basic_roof(
        itf,
        Rect(ivec2(0, WALL_PROTRUSION), dropY(size)*(BLOCK_LENGTH-1)+1),
        size.y * FLOOR_HEIGHT,
        palette_roof_stairs = "stone_brick_stairs",
        palette_roof_full   = "stone_bricks",
        palette_roof_slab   = "stone_brick_slab",
        palette_side_wall   = "white_terracotta",
        vertical = True
    )

    # Undo base translation
    if wall_models_base:
        itf.transform.pop(Transform(ivec3(0, BASE_HEIGHT, 0)))

    itf.transform.pop(full_transform)


def _buildWalls(itf: Interface, size: ivec2, wall_models: List[Model]):
    # Build walls
    for _ in range(2):  # East/South, then West/North
        for _ in range(size.x):
            model = random.choice(wall_models)
            model.build(itf)
            itf.transform.push(Transform(ivec3(BLOCK_LENGTH-1,0,0)))
        _rotate(itf)

        for _ in range(size.y):
            model = random.choice(wall_models)
            model.build(itf)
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
