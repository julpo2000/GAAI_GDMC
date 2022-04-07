# Vincent Prins, s1935763

import numpy as np
from place_blocks import *
from small_objects import *
import vectors as vec

class Workbench:
    size = np.array([3,2,3])

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.sign = f"{self.wood_type}_wall_sign"

    def construct(self, start):
        self.start = start + vec.FORWARD
        for i in range(3):
            loc = self.start + i * vec.LEFT
            self.construct_table_top(loc)
            self.construct_table_object(loc + vec.UP)

    def construct_table_top(self, loc):
        place_block(loc, self.planks)
        place_block(loc + vec.FORWARD, f"{self.sign}[facing=south]")
        place_block(loc + vec.BACK, f"{self.sign}[facing=north]")

    def construct_table_object(self, loc):
        place_block(loc,random_workbench_utensil())
