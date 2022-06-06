import random
from glm import ivec2, ivec3
from matplotlib.font_manager import FontEntry
import numpy as np
from gdpc.lookup import COLORS


from mc.vectorUtil import FORWARD, LEFT, UP, XYZ, Area, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeCheckeredArea, placeCornerPillars, placeLine, placeRectOutline, placeXStripedArea, placeZStripedArea
from structures.furniture.random_generators import random_chest, random_commerce_item_generator


class MarketStall:
    """ A saw that may be build on top of a support platform. """
    def __init__(self, wood):
        self.wood = wood

    def build(self, itf: Interface, rect: Rect):
        self.generator = random_commerce_item_generator()
        self.itf = itf
        self.rect = rect.eroded(1)
        self.build_base()
        itf.transform.push(Transform(UP))
        height = self.build_pillars()
        itf.transform.push(Transform(UP * height))
        self.build_roof()
        itf.transform.pop(Transform(UP * height))
        itf.transform.pop(Transform(UP))


    def build_base(self):
        if bool(random.getrandbits(1)):
            block = Block(f"{self.wood}_log")
        else:
            block = Block(f"{self.wood}_planks")
        area = self.rect.toArea(0,1)
        placeArea(self.itf, area, block)
        inner_stall = self.rect.eroded(1).toArea(0,1)
        placeArea(self.itf, inner_stall, Block("air"))
        for coord in inner_stall.inner:
            if np.random.uniform() < 0.7:
                dir = random.choice(["north","east","south","west"])
                chest = random_chest(self.generator)
                chest.facing = dir
                self.itf.placeBlock(coord, chest)



    def build_pillars(self):
        height = random.randint(1,2)
        block = Block(f"{self.wood}_fence")
        area = self.rect.toArea(0,height)
        placeCornerPillars(self.itf, area, block)
        return height

    def build_roof(self):
        area = self.rect.toArea(0,1)
        block = self.random_wool()
        if np.random.uniform() < 0.25:
            placeCheckeredArea(self.itf, area, block, Block("white_wool"))
        elif np.random.uniform() < 0.25:
            placeArea(self.itf, area, block)
        elif np.random.uniform() < 0.25:
            placeZStripedArea(self.itf, area, block, Block("white_wool"))
        else:
            placeXStripedArea(self.itf, area, block, Block("white_wool"))


    def random_wool(self):
        i = random.randint(1,len(COLORS)-1)
        return Block(f"{COLORS[i]}_wool")
