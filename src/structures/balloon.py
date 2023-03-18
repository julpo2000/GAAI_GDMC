import random

import numpy as np
from glm import ivec2, ivec3
from gdpc.lookup import DYE_COLORS

from gdpc.vector_tools import Box, UP
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox
from mc.worldData import WorldData
from mc.legacy_functions import set_rect_slice

from agents.plot import Plot
from agents.world import World

from structures.util import get_random_wood_type

from models import balloon


BALLOON_SIZE = ivec2(3,3)


def build_balloon(editor: Editor, world_data: WorldData, world: World, plot: Plot):
    # Mark covered points so the intercity road can avoid them
    set_rect_slice(world.expanded_plot_map.map, plot.rect.dilated(9), 1) # This margin is slightly larger than needed.
    # substitutions
    color = np.random.choice(list(DYE_COLORS)[1:])
    wood = get_random_wood_type(world_data)
    substitute = {
        "minecraft:blue_wool": [f"{color}_wool"],
        "minecraft:spruce_planks": [f"{wood}_planks"],
        "minecraft:spruce_stairs": [f"{wood}_stairs"],
        "minecraft:spruce_slab": [f"{wood}_slab"],
        "minecraft:spruce_fence": [f"{wood}_fence"],
        "minecraft:spruce_fence_gate": [f"{wood}_fence_gate"],
        "minecraft:spruce_trapdoor": [f"{wood}_trapdoor"],
        "minecraft:stripped_spruce_log": [f"stripped_{wood}_log"],
    }
    # transform to center of plot at ground level
    ground_level = world_data.heightmap[plot.rect.offset.x + 1, plot.rect.offset.y + 1]
    t = Transform(ivec3(plot.rect.offset.x+1,ground_level,plot.rect.offset.y+1))
    editor.transform.push(t)
    # build model
    height = random.randint(50,90)
    model_t = Transform(ivec3(-8,0,-5))
    editor.transform.push(model_t)
    balloon.build(editor, Transform(height * UP), substitute)
    editor.transform.pop(model_t)
    # build ladder
    placeBox(editor, Box(ivec3(0,0,1), ivec3(1, height+1, 1)), Block(f"{wood}_trapdoor", states={"facing": "south", "half": "top", "open": "true"}))
    placeBox(editor, Box(ivec3(0,0,0), ivec3(1, height+4, 1)), Block("ladder"))
    placeBox(editor, Box(ivec3(0, height+1, 1), ivec3(1, 3, 1)), Block(f"{wood}_planks"))
    # place lantern
    lantern_x = random.choice([-1,1])
    editor.placeBlock(ivec3(lantern_x, 0, 0), Block("lantern"))
    editor.transform.pop(t)
