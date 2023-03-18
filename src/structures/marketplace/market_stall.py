import random
from glm import ivec2, ivec3
from matplotlib.font_manager import FontEntry
import numpy as np
from gdpc.lookup import DYE_COLORS


from gdpc.vector_tools import SOUTH, EAST, UP, XYZ, Box, Rect, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox, placeCheckeredBox, placeLine, placeRectOutline, placeStripedBox
from mc.legacy_functions import placeCornerPillars
from structures.furniture.random_generators import random_chest, random_commerce_item_generator


class MarketStall:
    """ A saw that may be build on top of a support platform. """
    def __init__(self, wood):
        self.wood = wood

    def build(self, editor: Editor, rect: Rect):
        self.generator = random_commerce_item_generator()
        self.editor = editor
        self.rect = rect.eroded(1)
        self.build_base()
        editor.transform.push(Transform(UP))
        height = self.build_pillars()
        editor.transform.push(Transform(UP * height))
        self.build_roof()
        editor.transform.pop(Transform(UP * height))
        editor.transform.pop(Transform(UP))


    def build_base(self):
        if bool(random.getrandbits(1)):
            block = Block(f"{self.wood}_log")
        else:
            block = Block(f"{self.wood}_planks")
        area = self.rect.toBox(0,1)
        placeBox(self.editor, area, block)
        inner_stall = self.rect.eroded(1).toBox(0, 1)
        placeBox(self.editor, inner_stall, Block("air"))
        for coord in inner_stall.inner:
            if np.random.uniform() < 0.7:
                dir = random.choice(["north", "east", "south", "west"])
                chest = random_chest(self.generator)
                chest.facing = dir
                self.editor.placeBlock(coord, chest)



    def build_pillars(self):
        height = random.randint(1, 2)
        block = Block(f"{self.wood}_fence")
        area = self.rect.toBox(0, height)
        placeCornerPillars(self.editor, area, block)
        return height

    def build_roof(self):
        area = self.rect.toBox(0, 1)
        block = self.random_wool()
        if np.random.uniform() < 0.25:
            placeCheckeredBox(self.editor, area, block, Block("white_wool"))
        elif np.random.uniform() < 0.25:
            placeBox(self.editor, area, block)
        elif np.random.uniform() < 0.25:
            placeStripedBox(self.editor, area, block, Block("white_wool"), axis=0)
        else:
            placeStripedBox(self.editor, area, block, Block("white_wool"), axis=1)


    def random_wool(self):
        i = random.randint(1, len(DYE_COLORS)-1)
        return Block(f"{list(DYE_COLORS)[i]}_wool")
