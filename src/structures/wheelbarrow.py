import random
from glm import ivec2, ivec3

from gdpc.vector_tools import Rect, Box, addY
from gdpc.transform import Transform
from mc.legacy_functions import flipXBoxTransform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox
from mc.worldData import WorldData

from agents.plot import Plot

from structures.util import bottomToDoorTransform
from structures.foundation import GroundExtendingFoundation

import models


WHEELBARROW_SIZE   = ivec2(6,4)
WHEELBARROW_DOOR_X = 3

CARGO_PALETTES = (
    3 * [["hay_block"]] +
    3 * [["melon", "pumpkin"]] +
    2 * [6 * ["iron_ore"] + 5 * ["coal_ore"] + 2 * ["gold_ore"] + 1 * ["diamond_ore"]] +
    2 * [2 * ["cobblestone", "granite", "diorite", "andesite"] + 1 * ["polished_granite", "polished_diorite", "polished_andesite"]] +
    2 * [2 * ["bricks"] + 1 * ["clay"]] +
    2 * [3 * ["hopper", "anvil", "redstone_lamp"] + 2 * ["chest"]]
)


def build_wheelbarrow(editor: Editor, world_data: WorldData, plot: Plot):
    transform, size, _ = bottomToDoorTransform(plot.rect, plot.door - plot.rect.offset, plot.height)
    if random.uniform(0,1) < 0.5: transform @= flipXBoxTransform(Box(size=addY(size)))
    editor.transform.push(transform)

    placeBox(editor, Box(size=addY(WHEELBARROW_SIZE, 3)), Block("air"))
    foundation = GroundExtendingFoundation(keep_grass=True)
    foundation.build(editor, world_data, Rect(size=WHEELBARROW_SIZE), -1)

    models.wheelbarrow.build(editor)

    # Good luck visualizing this :P
    points = [ivec3(2,1,2), ivec3(1,1,2), ivec3(1,1,1)]
    if random.uniform(0,1) < 0.80: points.append(ivec3(2,1,1))
    if random.uniform(0,1) < 0.80: points.append(ivec3(3,1,2))
    if random.uniform(0,1) < 0.80: points.append(ivec3(1,2,2))
    if ivec3(1,2,2) in points and (ivec3(2,1,1) in points or ivec3(3,1,2) in points) and random.uniform(0,1) < 0.5: points.append(ivec3(2,2,2))
    if random.uniform(0,1) < 0.15: points.append(ivec3(5,0,0))
    if random.uniform(0,1) < 0.15: points.append(ivec3(4,0,0))
    if ivec3(5,0,0) in points and ivec3(4,0,0) in points and random.uniform(0,1) < 0.5: points.append(ivec3(5,1,0))
    if random.uniform(0,1) < 0.15: points.append(ivec3(0,0,0))
    if random.uniform(0,1) < 0.10: points.append(ivec3(5,0,3))
    if random.uniform(0,1) < 0.10: points.append(ivec3(4,0,3))
    if random.uniform(0,1) < 0.10: points.append(ivec3(0,0,3))

    cargo_block = [Block(block_name) for block_name in random.choice(CARGO_PALETTES)]

    for point in points:
        editor.placeBlock(point, cargo_block)

    editor.transform.pop(transform)
