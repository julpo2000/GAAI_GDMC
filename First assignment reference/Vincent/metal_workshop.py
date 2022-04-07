# Vincent Prins, s1935763

import numpy as np
from place_blocks import *
from small_objects import *
import vectors as vec

class MetalWorkshop:
    size = np.array([4,2,4])

    def construct(self, loc):
        self.start = loc + vec.FORWARD + vec.LEFT
        for x in range(2):
            for z in range(2):
                current = self.start + x * vec.FORWARD + z * vec.LEFT
                if (np.random.uniform() < 0.7):
                    place_block(current, "smithing_table")
                    if (np.random.uniform() < 0.666):
                        if (np.random.uniform() < 0.5):
                            place_block(current + vec.UP, "grindstone[face=floor]")
                        else:
                            place_block(current + vec.UP, "stonecutter")

                else:
                    if (np.random.uniform() < 0.5):
                        place_block(current, "anvil")
                    else:
                        ArmourStand.construct(current)
