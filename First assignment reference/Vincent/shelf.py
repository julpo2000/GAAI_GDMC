# Vincent Prins, s1935763

import numpy as np
from place_blocks import *
from small_objects import *
import vectors as vec

class Shelf:
    size = np.array([4,4,1])

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.trapdoor = f"{self.wood_type}_trapdoor"

    def construct(self, start):
        self.start = start
        self.construct_casing()
        # Bottom shelf
        bottom_shelf_start = self.start + vec.LEFT
        self.populate_shelf(bottom_shelf_start)
        # Top shelf
        top_shelf_start = bottom_shelf_start + 2 * vec.UP
        self.populate_shelf(top_shelf_start)

    def construct_casing(self):
        # Both sides
        self.construct_side(self.start, "west")
        self.construct_side(self.start + 3 * vec.LEFT, "east")
        # Mid
        mid_start = self.start + vec.LEFT + vec.UP
        place_blocks(mid_start, mid_start + vec.LEFT, f"{self.trapdoor}[half=top]")
        # Top.
        top_start = mid_start + 2 * vec.UP
        place_blocks(top_start, top_start + vec.LEFT, self.trapdoor)

    def construct_side(self, loc, dir):
        for i in range(self.size[1]-1):
            place_block(loc + i * vec.UP, f"{self.trapdoor}[open=true,facing={dir}]")

    def populate_shelf(self, loc):
        for i in range(2):
            place_block(loc + i * vec.LEFT, random_workbench_utensil())
