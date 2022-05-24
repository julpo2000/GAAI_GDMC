# Vincent Prins, s1935763

import numpy as np
from mc.vectorUtil import *
from structures.furniture.small_objects import *

class MetalWorkshop:
    size = ivec3(4,2,4)

    def build(self, itf: Interface):
        self.itf = itf
        self.start = ivec3() + FORWARD + LEFT
        for x in range(2):
            for z in range(2):
                current = self.start + x * FORWARD + z * LEFT
                if (np.random.uniform() < 0.7):
                    self.itf.placeBlock(current, Block("smithing_table"))
                    if (np.random.uniform() < 0.666):
                        if (np.random.uniform() < 0.5):
                            self.itf.placeBlock(current + UP, Block("grindstone[face=floor]"))
                        else:
                            self.itf.placeBlock(current + UP, Block("stonecutter"))

                else:
                    if (np.random.uniform() < 0.5):
                        self.itf.placeBlock(current, Block("anvil"))
                    else:
                        ArmourStand.build(self.itf, current)
