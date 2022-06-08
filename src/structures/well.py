import random
from glm import ivec2, ivec3

from mc.vectorUtil import DOWN, Rect, Transform
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeCuboid
from mc.worldData import WorldData

from agents.plot import Plot
from agents.world import World

from structures.util import bottomToRoadCenterTransform
from structures.foundation import SolidFoundation

import models


WELL_SIZE               = ivec2(3,3)
WELL_GROUND_PENETRATION = 3


def build_well(itf: Interface, world_data: WorldData, world: World, plot: Plot):
    transform = bottomToRoadCenterTransform(plot.rect, world, WELL_SIZE, plot.height)
    itf.transform.push(transform)

    foundation = SolidFoundation(Block("bricks"))
    foundation.build(itf, world_data, Rect(size=WELL_SIZE), -1)

    models.well.build(itf, Transform(WELL_GROUND_PENETRATION * DOWN))

    cauldron_height = random.randint(-1, 1)
    placeCuboid(itf, ivec3(1, cauldron_height + 1, 1), ivec3(1, 2, 1), Block("chain", axis="y"))
    itf.placeBlock(ivec3(1, cauldron_height, 1), Block("cauldron", otherData="level=3"))

    itf.transform.pop(transform)
