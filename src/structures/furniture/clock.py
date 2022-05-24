# Vincent Prins, s1935763

import numpy as np
from mc.vectorUtil import *
from structures.furniture.small_objects import *

class Clock:
    size = ivec3(3,4,3)

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.slab = f"{self.wood_type}_slab"
        self.trapdoor = f"{self.wood_type}_trapdoor"

    def build(self, itf: Interface):
        self.itf = itf
        self.start = FORWARD + LEFT
        self.construct_clockworks()
        self.construct_casing()

    def construct_clockworks(self):
        self.itf.placeBlock(self.start + UP, Block("bell[attachment=ceiling]"))
        self.itf.placeBlock(self.start + 2 * UP, Block("chain"))
        self.itf.placeBlock(self.start + 3 * UP, Block("lodestone"))

    def construct_casing(self):
        # Bottom
        self.itf.placeBlock(self.start, Block(self.slab))
        # both sides
        self.construct_side(self.start + FORWARD, "south")
        self.construct_side(self.start + BACK, "north")

    def construct_side(self, loc, dir):
        for i in range(self.size[1]):
            self.itf.placeBlock(loc + i * UP, Block(self.trapdoor, otherData="open=true",facing=dir))
