from unittest.mock import DEFAULT
from glm import ivec3

from mc.vectorUtil import UP, Area, Transform
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea

import models


DEFAULT_PIPE_BLOCK = Block([
    "stone_bricks", "cracked_stone_bricks", "stone", "andesite", "cobblestone"
])


def build_chimney(itf: Interface, position: ivec3, height: int, pipe_block: Block = DEFAULT_PIPE_BLOCK):
    placeArea(itf, Area(position, ivec3(1, height-1, 1)), pipe_block)
    models.chimney_top.build(itf, Transform(position + ivec3(-1, height-1, -1)))
