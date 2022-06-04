import numpy as np
from mc.vectorUtil import *
from structures.furniture.small_objects import *

class MetalWorkshop:
    size = ivec3(2,2,2)

    def build(self, itf: Interface):
        self.itf = itf
        self.start = ivec3()
        for x in range(2):
            for z in range(2):
                current = self.start + x * FORWARD + z * LEFT
                if (np.random.uniform() < 0.6):
                    self.itf.placeBlock(current, Block("smithing_table"))
                    if (np.random.uniform() < 0.666):
                        if (np.random.uniform() < 0.5):
                            self.itf.placeBlock(current + UP, Block("grindstone[face=floor]"))
                        else:
                            self.itf.placeBlock(current + UP, Block("stonecutter"))

                else:
                    if (np.random.uniform() < 0.4):
                        self.itf.placeBlock(current, Block("anvil"))
                    else:
                        ArmourStand.build(self.itf, current)
