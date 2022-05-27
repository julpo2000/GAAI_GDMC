from typing import Dict, List, Optional
import random
from glm import ivec2, ivec3

from agents.plot import Plot
from util.util import clamp, eprint

from mc.vectorUtil import Area, Rect, Transform, addY, dropY, UP
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeRect, placeRectOutline
from mc.model import Model
from mc.worldData import WorldData

from models import watchtower_base, watchtower_middle, watchtower_top


SUBSTITUTIONS = {
    "minecraft:stone_bricks": ["stone_bricks", "mossy_stone_bricks", "cracked_stone_bricks"],
    "minecraft:flower_pot":   ["flower_pot", "potted_oxeye_daisy"]
}


def build_watchtower(itf: Interface, plot: Plot):
    rect_translation = Transform(addY(plot.rect.offset, plot.height))
    itf.transform.push(rect_translation)

    watchtower_base.build(itf, substitutions=SUBSTITUTIONS)

    floors = random.randrange(2, 5)

    for i in range(floors):
        itf.transform.push(Transform(UP*7))
        watchtower_middle.build(itf, substitutions=SUBSTITUTIONS)

    itf.transform.push(Transform(UP * 7))
    watchtower_top.build(itf, substitutions=SUBSTITUTIONS)

    itf.transform.pop(Transform(UP * 7 * (floors + 1)))

    itf.transform.pop(rect_translation)
