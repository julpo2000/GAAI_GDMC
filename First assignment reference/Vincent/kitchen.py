# Vincent Prins, s1935763

import numpy as np
from place_blocks import *
from small_objects import *
import vectors as vec

class Kitchen:
    size = np.array([3,2,6])

    def construct(self, loc):
        self.start = loc
        end = loc + (vec.XZ * Kitchen.size) - vec.XZ
        placeCheckeredBlocks(self.start, end, ["black_carpet", "white_carpet"])
        self.construct_utensils()

    def construct_utensils(self):
        utensils_begin = self.start + vec.LEFT + vec.FORWARD
        for i in range(4):
            if (np.random.uniform() < 0.8):
                loc = utensils_begin + i * vec.FORWARD
                utensil = random_kitchen_utensil()
                place_block(loc, utensil)
                if (np.random.uniform() < 0.666):
                    plate = random_plate()
                    place_block(loc + vec.UP, plate)
