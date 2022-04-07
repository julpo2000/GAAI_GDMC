# Vincent Prins, s1935763

import numpy as np
from place_blocks import *
from small_objects import *
import vectors as vec

class Clock:
    size = np.array([3,4,3])

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.slab = f"{self.wood_type}_slab"
        self.trapdoor = f"{self.wood_type}_trapdoor"

    def construct(self, loc):
        self.start = loc + vec.FORWARD + vec.LEFT
        self.construct_clockworks()
        self.construct_casing()

    def construct_clockworks(self):
        place_block(self.start + vec.UP, "bell[attachment=ceiling]")
        place_block(self.start + 2 * vec.UP, "chain")
        place_block(self.start + 3 * vec.UP, "lodestone")

    def construct_casing(self):
        # Bottom
        place_block(self.start, self.slab)
        # both sides
        self.construct_side(self.start + vec.FORWARD, "south")
        self.construct_side(self.start + vec.BACK, "north")

    def construct_side(self, loc, dir):
        for i in range(self.size[1]):
            place_block(loc + i * vec.UP, f"{self.trapdoor}[open=true,facing={dir}]")
