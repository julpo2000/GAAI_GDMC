import random
from glm import ivec3
from matplotlib.font_manager import FontEntry
import numpy as np


from mc.vectorUtil import FORWARD, LEFT, UP, XYZ, XZ, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeLine


class Furnace:
    """ A brick furnace with campfires. """

    def build(self, itf: Interface, rect: Rect):
        self.itf = itf
        self.rect = rect
        self.height = random.randint(5,9)

        self.build_base()
        self.itf.transform.push(Transform(UP * 3))
        self.build_chimney()
        self.itf.transform.pop(Transform(UP * 3))


    def build_base(self):
        for i in range(1,5):
            self.build_base_section()
            self.itf.transform.push(Transform(LEFT * 2, 1))
        self.itf.placeBlock(XZ, Block("campfire"))

    def build_base_section(self):
        placeLine(self.itf, ivec3(), UP * 2, Block("bricks"))
        self.itf.placeBlock(FORWARD, Block("brick_slab"))
        self.itf.placeBlock(FORWARD + UP * 2, Block("brick_stairs", facing="east", otherData="half=top"))

    def build_chimney(self):
        self.itf.transform.push(Transform(LEFT))

        for i in range(1,5):
            self.build_chimney_section()
            self.itf.transform.push(Transform(XZ, 1))

        self.itf.transform.pop(Transform(LEFT))
        
        self.itf.placeBlock(XZ + UP * self.height, Block("campfire", otherData="signal_fire=true"))
        self.itf.placeBlock(XZ + UP * (self.height-1), Block("hay_block"))



    def build_chimney_section(self):
        placeLine(self.itf, ivec3(), UP * self.height, Block("bricks"))

