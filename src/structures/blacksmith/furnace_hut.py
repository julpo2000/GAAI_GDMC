import random
from glm import ivec2, ivec3
from matplotlib.font_manager import FontEntry
import numpy as np


from gdpc.vector_tools import SOUTH, EAST, UP, XYZ, XZ, Rect, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox, placeLine
from structures.blacksmith.furnace import Furnace


class FurnaceHut:
    """ A small open hut with a furnace and utilities. """

    def build(self, editor: Editor, rect: Rect):
        self.editor = editor
        self.rect = rect
        self.foundation = rect.eroded(1)
        self.build_foundation()
        self.build_pillars()
        self.build_roof()
        self.build_furnace()


    def build_foundation(self):
        area = self.foundation.toBox(0,1)
        placeBox(self.editor, area, self.random_palette())

    def build_furnace(self):
        begin = self.foundation.middle - ivec2(1,1)
        self.editor.transform.push(Transform(addY(begin,1)))
        furnace = Furnace()
        furnace.build(self.editor, Rect())
        self.editor.transform.pop(Transform(addY(begin,1)))

    def build_pillars(self):
        area = self.foundation.toBox(0,1)
        self.editor.transform.push(Transform(UP))
        log = Block("oak_log")
        height = 2+int(area.size.z/2)
        end_pillar = area.end - XYZ
        forward_pillar = area.begin + SOUTH * (area.size.z-1)
        begin_pillar = area.begin
        left_pillar = area.begin + EAST * (area.size.x-1)
        # Walls
        wall = Block("stone_brick_wall")
        for _ in range(2): # Place twice to get the wall shapes correct
            placeLine(self.editor, begin_pillar, left_pillar, wall)
            placeLine(self.editor, end_pillar, left_pillar, wall)
            placeLine(self.editor, end_pillar, forward_pillar, wall)
        # Pillars
        placeLine(self.editor, begin_pillar, begin_pillar + UP * 2, log)
        placeLine(self.editor, left_pillar, left_pillar + UP * 2, log)
        placeLine(self.editor, forward_pillar, forward_pillar + UP * height, log)
        placeLine(self.editor, end_pillar, end_pillar + UP * height, log)
        self.editor.transform.pop(Transform(UP))

    def build_roof(self):
        type = "top"
        for i in range(self.rect.size.y):
            heigth = int((i+1)/2)
            begin = ivec3(0,3+heigth,i)
            end = ivec3(self.rect.size.x,3+heigth,i)
            placeLine(self.editor, begin, end, Block("brick_slab", states={"type": type}))
            if type == "top":
                type = "bottom"
            else:
                type = "top"


    def random_palette(self):
        palette = ["smooth_stone", "andesite", "polished_andesite", "stone_bricks", "stone", "cobblestone"]
        return [Block(block_name) for block_name in list(np.random.choice(palette, np.random.randint(2,4), replace=False))]
