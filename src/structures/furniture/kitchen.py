# Vincent Prins, s1935763

import numpy as np
from mc.geometry import placeCheckeredArea
from mc.vectorUtil import *
from structures.furniture.small_objects import *

class Kitchen:
    size = ivec3(3,2,6)

    def build(self, itf: Interface):
        self.itf = itf
        self.start = ivec3()
        end = (XZ * Kitchen.size) - XZ
        area = Area(size=Kitchen.size * XZ + UP)
        placeCheckeredArea(self.itf, area, Block("black_carpet"), Block("white_carpet"))
        self.construct_utensils()

    def construct_utensils(self):
        utensils_begin = self.start + LEFT + FORWARD
        for i in range(4):
            if (np.random.uniform() < 0.8):
                loc = utensils_begin + i * FORWARD
                utensil = random_kitchen_utensil()
                self.itf.placeBlock(loc, utensil)
                if (np.random.uniform() < 0.666):
                    plate = random_plate()
                    self.itf.placeBlock(loc + UP, plate)
