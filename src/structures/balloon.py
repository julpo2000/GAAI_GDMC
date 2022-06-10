from glm import ivec2, ivec3
import random
from mc.vectorUtil import Transform, UP
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeLine
from mc.worldData import WorldData
from gdpc.lookup import COLORS
from agents.plot import Plot
import numpy as np
from structures.util import get_random_wood_type
from models import balloon

BALLOON_SIZE = ivec2(3,3)

def build_balloon(itf: Interface, world_data: WorldData, plot: Plot):
    # substitutions
    color = np.random.choice(COLORS[1:])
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
    itf.transform.push(t)
    # build vine ladder
    height = random.randint(50,90)
    placeLine(itf, ivec3(), UP * height, Block("vine"))
    # build model
    model_t = Transform(ivec3(-8,0,-5))
    itf.transform.push(model_t)
    balloon.build(itf, Transform(UP * height), substitute)
    itf.transform.pop(model_t)
    itf.transform.pop(t)
