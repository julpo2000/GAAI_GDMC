# Vincent Prins, s1935763

import numpy as np
from place_blocks import *
from small_objects import *
import vectors as vec

class Table:
    size = np.array([5,3,5])

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.stairs = f"{self.wood_type}_stairs"
        self.slab = f"{self.wood_type}_slab"
        self.trapdoor = f"{self.wood_type}_trapdoor"
        self.sign = f"{self.wood_type}_wall_sign"
        
    
    def construct(self, loc):
        self.start = loc + vec.LEFT + vec.FORWARD
        self.construct_chairs()
        self.construct_table_top()
        self.construct_table_objects()

    def construct_table_top(self):
        # Determine table top type.
        types = [self.construct_full_block_table_top, self.construct_stairs_table_top, self.construct_trapdoor_table_top]
        construct_table_top_type = np.random.choice(types)
        construct_table_top_type()

    def construct_full_block_table_top(self):
        table_begin = self.start + vec.LEFT
        table_end = table_begin + 2 * vec.FORWARD
        place_blocks(table_begin, table_end, self.planks)

    def construct_stairs_table_top(self):
        table_begin = self.start + vec.LEFT
        table_middle = table_begin + vec.FORWARD
        table_end = table_begin + 2 * vec.FORWARD
        place_block(table_begin, f"{self.stairs}[facing=north,half=top]")
        place_block(table_middle, f"{self.slab}[type=top]")
        place_block(table_end, f"{self.stairs}[facing=south,half=top]")

    def construct_trapdoor_table_top(self):
        table_begin = self.start + vec.LEFT
        table_end = table_begin + 2 * vec.FORWARD
        place_blocks(table_begin, table_end, f"{self.trapdoor}[half=top]")
        self.construct_trapdoor_table_legs(table_begin)
        self.construct_trapdoor_table_legs(table_end)

    def construct_trapdoor_table_legs(self, loc):
        place_block(loc + vec.LEFT, f"{self.trapdoor}[half=top,open=true,facing=east]")
        place_block(loc + vec.RIGHT, f"{self.trapdoor}[half=top,open=true,facing=west]")

    def construct_chairs(self):
        chair_1 = self.start + vec.FORWARD
        chair_2 = chair_1 + 2 * vec.LEFT
        has_arms = True if np.random.uniform() < 0.75 else False
        facing = "west"
        for chair in [chair_1, chair_2]:
            if (np.random.uniform() < 0.8):
                place_block(chair, f"{self.stairs}[facing={facing}]")
                if (has_arms):
                    self.construct_chair_arms(chair)
            facing = "east"

    def construct_chair_arms(self, loc):
        place_block(loc + vec.FORWARD, f"{self.sign}[facing=south]")
        place_block(loc + vec.BACK, f"{self.sign}[facing=north]")

    def construct_table_objects(self):
        all_objects = [Lighting, Candles, Plate, Bonsai, PlantPot]
        objects = np.random.choice(all_objects, 3, False)
        desktop_begin = self.start + vec.LEFT + vec.UP
        for i in range(3):
            loc = desktop_begin + i * vec.FORWARD
            if (np.random.uniform() < 0.666):
                objects[i].construct(loc)
        