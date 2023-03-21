import random
from glm import ivec2, ivec3

from gdpc.vector_tools import DOWN, Rect
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeCuboid
from mc.worldData import WorldData

from agents.plot import Plot
from agents.world import World

from structures.util import bottomToRoadCenterTransform
from structures.foundation import SolidFoundation

import models


WELL_SIZE               = ivec2(3,3)
WELL_GROUND_PENETRATION = 3


def build_well(editor: Editor, world_data: WorldData, world: World, plot: Plot):
    transform = bottomToRoadCenterTransform(plot.rect, world, WELL_SIZE, plot.height)
    editor.transform.push(transform)

    foundation = SolidFoundation(Block("bricks"))
    foundation.build(editor, world_data, Rect(size=WELL_SIZE), -1)

    models.well.build(editor, Transform(WELL_GROUND_PENETRATION * DOWN))

    cauldron_height = random.randint(-1, 1)
    placeCuboid(editor, ivec3(1, cauldron_height + 1, 1), ivec3(1, 2, 1), Block("chain", states={"axis": "y"}))
    editor.placeBlock(ivec3(1, cauldron_height, 1), Block("water_cauldron", data={"level": "3"}))

    editor.transform.pop(transform)
