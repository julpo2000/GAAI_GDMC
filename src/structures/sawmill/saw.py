import random
from glm import ivec3
from matplotlib.font_manager import FontEntry
import numpy as np


from mc.vectorUtil import FORWARD, LEFT, UP, XYZ, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeLine


class Saw:
    """ A saw that may be build on top of a support platform. """
    def __init__(self, wood):
        self.wood = wood

    def build(self, itf: Interface, rect: Rect):
        self.itf = itf
        self.rect = rect
        self.length = rect.size.x-1
        build_support = False
        if self.length >= 4 and random.random() < 0.7:
            build_support = True

        if build_support:
            self.itf.transform.push(Transform(UP + LEFT))
            self.build_saw(self.length - 2)
            self.itf.transform.pop(Transform(UP + LEFT))
            self.build_support()
        else:
            self.build_saw(self.length)

    def build_saw(self, length):
        placeLine(self.itf, ivec3(), LEFT * length, Block(f"{self.wood}_slab"))
        placeLine(self.itf, FORWARD, FORWARD + LEFT * length, Block(f"stonecutter", facing="south"))
        placeLine(self.itf, FORWARD + UP, FORWARD + LEFT * length + UP, Block(f"stripped_{self.wood}_log", axis="x"))
        placeLine(self.itf, FORWARD * 2, (FORWARD*2) + LEFT * length, Block(f"{self.wood}_slab"))

    def build_support(self):
        palette = self.random_palette()
        full_palette = Block(palette)
        slab_palette = Block([f"{x[:-1]}_slab"if x == 'stone_bricks' else f"{x}_slab" for x in palette])
        area = self.rect.toArea(0,1)
        placeArea(self.itf, area, full_palette)
        self.itf.placeBlock(area.begin, slab_palette)
        self.itf.placeBlock(area.end - XYZ - 2*FORWARD, slab_palette)
        self.itf.placeBlock(area.begin + 2*FORWARD, slab_palette)
        self.itf.placeBlock(area.end - XYZ, slab_palette)

        placeLine(self.itf, ivec3(0,1,1), ivec3(0,2,1), Block(f"{self.wood}_fence"))
        placeLine(self.itf, area.end - XYZ + ivec3(0,1,-1), area.end - XYZ + ivec3(0,2,-1), Block(f"{self.wood}_fence"))


    def random_palette(self):
        palette = ["smooth_stone", "andesite", "polished_andesite", "stone_bricks", "stone"]
        return list(np.random.choice(palette, np.random.randint(1,3), replace=False))
