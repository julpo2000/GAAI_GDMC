import random
from glm import ivec2, ivec3
from matplotlib.font_manager import FontEntry
import numpy as np


from mc.vectorUtil import FORWARD, LEFT, UP, XYZ, XZ, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeLine
from structures.blacksmith.furnace import Furnace


class FurnaceHut:
    """ A small open hut with a furnace and utilities. """

    def build(self, itf: Interface, rect: Rect):
        self.itf = itf
        self.rect = rect
        self.foundation = rect.eroded(1)
        self.build_foundation()
        self.build_pillars()
        self.build_roof()
        self.build_furnace()


    def build_foundation(self):
        area = self.foundation.toArea(0,1)
        placeArea(self.itf, area, self.random_palette())

    def build_furnace(self):
        begin = self.foundation.middle - ivec2(1,1)
        self.itf.transform.push(Transform(addY(begin,1)))
        furnace = Furnace()
        furnace.build(self.itf, Rect())
        self.itf.transform.pop(Transform(addY(begin,1)))

    def build_pillars(self):
        area = self.foundation.toArea(0,1)
        self.itf.transform.push(Transform(UP))
        log = Block("oak_log")
        height = 2+int(area.size.z/2)
        end_pillar = area.end - XYZ
        forward_pillar = area.begin + FORWARD * (area.size.z-1)
        begin_pillar = area.begin
        left_pillar = area.begin + LEFT * (area.size.x-1)
        # Walls
        wall = Block("stone_brick_wall")
        for _ in range(2): # Place twice to get the wall shapes correct
            placeLine(self.itf, begin_pillar, left_pillar, wall)
            placeLine(self.itf, end_pillar, left_pillar, wall)
            placeLine(self.itf, end_pillar, forward_pillar, wall)
        # Pillars
        placeLine(self.itf, begin_pillar, begin_pillar + UP * 2, log)
        placeLine(self.itf, left_pillar, left_pillar + UP * 2, log)
        placeLine(self.itf, forward_pillar, forward_pillar + UP * height, log)
        placeLine(self.itf, end_pillar, end_pillar + UP * height, log)
        self.itf.transform.pop(Transform(UP))

    def build_roof(self):
        type = "top"
        for i in range(self.rect.size.y):
            heigth = int((i+1)/2)
            begin = ivec3(0,3+heigth,i)
            end = ivec3(self.rect.size.x,3+heigth,i)
            placeLine(self.itf, begin, end, Block("brick_slab", otherData=f"type={type}"))
            if type == "top":
                type = "bottom"
            else:
                type = "top"


    def random_palette(self):
        palette = ["smooth_stone", "andesite", "polished_andesite", "stone_bricks", "stone", "cobblestone"]
        return Block(list(np.random.choice(palette, np.random.randint(2,4), replace=False)))
