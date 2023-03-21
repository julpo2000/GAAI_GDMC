import random
from glm import ivec2

from gdpc.vector_tools import Rect, addY
from gdpc.transform import Transform
from gdpc.editor import Editor
from mc.worldData import WorldData

from agents.plot import Plot

from structures.foundation import GroundExtendingFoundation

import models


FOUNTAIN_SIZE = ivec2(7,7)
FOUNTAIN_GROUND_PENETRATION = 1

# I might have made too many
FOUNTAIN_MODELS = [
    models.fountainA,
    models.fountainA_alt,
    models.fountainB,
    models.fountainB_alt,
    models.fountainB_compact,
    models.fountainB_compact_alt
]

# FOUNTAIN_SUBSTITUTIONS = {
#     "minecraft:stone_bricks": ["stone_bricks", "cracked_stone_bricks", "stone", "andesite"],
#     "minecraft:stone_brick_stairs": ["stone_brick_stairs", "stone_stairs", "andesite_stairs"],
#     "minecraft:stone_brick_wall": ["stone_brick_wall", "andesite_wall"]
# }
FOUNTAIN_SUBSTITUTIONS = {
    "minecraft:stone_bricks": "stone_bricks",
    "minecraft:stone_brick_stairs": "stone_brick_stairs",
    "minecraft:stone_brick_wall": "stone_brick_wall"
}

def build_fountain(editor: Editor, world_data: WorldData, plot: Plot):
    transform = Transform(addY(plot.rect.offset, plot.height - FOUNTAIN_GROUND_PENETRATION))
    editor.transform.push(transform)

    # Not sure about this foundation, but a solid one wouldn't look great for the compact fountains
    foundation = GroundExtendingFoundation(keep_grass=True)
    foundation.build(editor, world_data, Rect(size=FOUNTAIN_SIZE), -FOUNTAIN_GROUND_PENETRATION-1)

    fountain = random.choice(FOUNTAIN_MODELS)
    fountain.build(editor, substitutions=FOUNTAIN_SUBSTITUTIONS)

    editor.transform.pop(transform)
