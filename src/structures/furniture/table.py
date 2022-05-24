# Vincent Prins, s1935763

import numpy as np
from mc.geometry import placeArea
from mc.vectorUtil import *
from structures.furniture.small_objects import *

class Table:
    size = ivec3(5,3,5)

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.stairs = f"{self.wood_type}_stairs"
        self.slab = f"{self.wood_type}_slab"
        self.trapdoor = f"{self.wood_type}_trapdoor"
        self.sign = f"{self.wood_type}_wall_sign"
        
    
    def build(self, itf: Interface):
        self.itf = itf
        self.start = LEFT + FORWARD
        self.construct_chairs()
        self.construct_table_top()
        self.construct_table_objects()

    def construct_table_top(self):
        # Determine table top type.
        types = [self.construct_full_block_table_top, self.construct_stairs_table_top, self.construct_trapdoor_table_top]
        construct_table_top_type = np.random.choice(types)
        construct_table_top_type()

    def construct_full_block_table_top(self):
        table_begin = self.start + LEFT
        table_end = table_begin + 2 * FORWARD
        area = Area(table_begin, table_end - table_begin + XYZ)
        placeArea(self.itf, area, Block(self.planks))

    def construct_stairs_table_top(self):
        table_begin = self.start + LEFT
        table_middle = table_begin + FORWARD
        table_end = table_begin + 2 * FORWARD
        self.itf.placeBlock(table_begin, Block(self.stairs, facing="north",otherData="half=top"))
        self.itf.placeBlock(table_middle, Block(f"{self.slab}[type=top]"))
        self.itf.placeBlock(table_end, Block(self.stairs, facing="south",otherData="half=top"))

    def construct_trapdoor_table_top(self):
        table_begin = self.start + LEFT
        table_end = table_begin + 2 * FORWARD
        area = Area(table_begin, table_end-table_begin+XYZ)
        placeArea(self.itf, area, Block(f"{self.trapdoor}[half=top]"))
        self.construct_trapdoor_table_legs(table_begin)
        self.construct_trapdoor_table_legs(table_end)

    def construct_trapdoor_table_legs(self, loc):
        self.itf.placeBlock(loc + LEFT, Block(self.trapdoor, otherData="half=top,open=true",facing="east"))
        self.itf.placeBlock(loc + RIGHT, Block(self.trapdoor, otherData="half=top,open=true",facing="west"))

    def construct_chairs(self):
        chair_1 = self.start + FORWARD
        chair_2 = chair_1 + 2 * LEFT
        has_arms = True if np.random.uniform() < 0.75 else False
        facing = "west"
        for chair in [chair_1, chair_2]:
            if (np.random.uniform() < 0.8):
                self.itf.placeBlock(chair, Block(self.stairs, facing=facing))
                if (has_arms):
                    self.construct_chair_arms(chair)
            facing = "east"

    def construct_chair_arms(self, loc):
        self.itf.placeBlock(loc + FORWARD, Block(self.sign,facing="south"))
        self.itf.placeBlock(loc + BACK,  Block(self.sign,facing="north"))

    def construct_table_objects(self):
        all_objects = [Lighting, Candles, Plate, Bonsai, PlantPot]
        objects = np.random.choice(all_objects, 3, False)
        desktop_begin = self.start + LEFT + UP
        for i in range(3):
            loc = desktop_begin + i * FORWARD
            if (np.random.uniform() < 0.666):
                objects[i].build(self.itf, loc)
        