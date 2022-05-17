from typing import List, Optional
import random
import numpy as np
from glm import ivec2, ivec3

from mc.block import Block
from mc.model import Model
from mc.geometry import placeArea, placeCuboid, placeLine, placeRect
from mc.interface import getBuildArea, Interface, getWorldSlice
from mc.vectorUtil import Area, Rect, Transform, addY, dropY, rotatedAreaTransform, setY

from agents.world import World
from mc.worldData import WorldData

import models
from structures.util import doorToBottomTransform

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


def build_default(
    itf:       Interface,
    transform: Transform,
    size:      ivec3, # In house-blocks, not minecraft blocks!
):
    build(
        itf              = itf,
        transform        = transform,
        size             = size,
        wall_models      = [models.wall3Sign, models.wall3Window],
        wall_models_base = [models.wall3Base],
        floor_block      = Block("spruce_planks")
    )


def build(
    itf:              Interface,
    transform:        Transform,
    size:             ivec3, # In house-blocks, not minecraft blocks!
    wall_models:      List[Model],
    wall_models_base: Optional[List[Model]],
    floor_block:      Block
):
    size2D = dropY(size)

    # Move so that the wall protrusions do not stick out of our local build area
    transform = transform @ Transform(ivec3(WALL_PROTRUSION, 0, 0))

    itf.transform.push(transform)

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
        itf.transform.pop(Transform(ivec3(0, y * FLOOR_HEIGHT, 0)))

    # Undo base translation
    if wall_models_base:
        itf.transform.pop(Transform(ivec3(0, BASE_HEIGHT, 0)))

    itf.transform.pop(transform)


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

    placeRect(itf, Rect(size = size*BLOCK_LENGTH - 3), 0, floor_block)

    itf.transform.pop(transform)
