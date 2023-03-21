import numpy as np
from gdpc.geometry import placeBox
from gdpc.vector_tools import *
from structures.furniture.small_objects import *

class Table:
    size = ivec3(3,3,3)

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.stairs = f"{self.wood_type}_stairs"
        self.slab = f"{self.wood_type}_slab"
        self.trapdoor = f"{self.wood_type}_trapdoor"
        self.sign = f"{self.wood_type}_wall_sign"
        
    
    def build(self, editor: Editor):
        self.editor = editor
        self.start = ivec3()
        self.construct_chairs()
        self.construct_table_top()
        self.construct_table_objects()

    def construct_table_top(self):
        # Determine table top type.
        types = [self.construct_full_block_table_top, self.construct_stairs_table_top, self.construct_trapdoor_table_top]
        construct_table_top_type = np.random.choice(types)
        construct_table_top_type()

    def construct_full_block_table_top(self):
        table_begin = self.start + EAST
        table_end = table_begin + 2 * SOUTH
        area = Box(table_begin, table_end - table_begin + XYZ)
        placeBox(self.editor, area, Block(self.planks))

    def construct_stairs_table_top(self):
        table_begin = self.start + EAST
        table_middle = table_begin + SOUTH
        table_end = table_begin + 2 * SOUTH
        self.editor.placeBlock(table_begin, Block(self.stairs, states={"facing": "north", "half": "top"}))
        self.editor.placeBlock(table_middle, Block(self.slab, states={"type": "top"}))
        self.editor.placeBlock(table_end, Block(self.stairs, states={"facing": "south", "half": "top"}))

    def construct_trapdoor_table_top(self):
        table_begin = self.start + EAST
        table_end = table_begin + 2 * SOUTH
        area = Box(table_begin, table_end-table_begin+XYZ)
        placeBox(self.editor, area, Block(self.trapdoor, states={"half": "top"}))
        self.construct_trapdoor_table_legs(table_begin)
        self.construct_trapdoor_table_legs(table_end)

    def construct_trapdoor_table_legs(self, loc):
        self.editor.placeBlock(loc + EAST, Block(self.trapdoor, states={"facing": "east", "half": "top", "open": "true"}))
        self.editor.placeBlock(loc + WEST, Block(self.trapdoor, states={"facing": "west", "half": "top", "open": "true"}))

    def construct_chairs(self):
        chair_1 = self.start + SOUTH
        chair_2 = chair_1 + 2 * EAST
        has_arms = True if np.random.uniform() < 0.75 else False
        facing = "west"
        for chair in [chair_1, chair_2]:
            if (np.random.uniform() < 0.8):
                self.editor.placeBlock(chair, Block(self.stairs, states={"facing": facing}))
                if (has_arms):
                    self.construct_chair_arms(chair)
            facing = "east"

    def construct_chair_arms(self, loc):
        self.editor.placeBlock(loc + SOUTH, Block(self.sign,states={"facing": "south"}))
        self.editor.placeBlock(loc + NORTH,  Block(self.sign,states={"facing": "north"}))

    def construct_table_objects(self):
        all_objects = [Lighting, Candles, Plate, Bonsai, PlantPot]
        objects = np.random.choice(all_objects, 3, False)
        desktop_begin = self.start + EAST + UP
        for i in range(3):
            loc = desktop_begin + i * SOUTH
            if (np.random.uniform() < 0.666):
                objects[i].build(self.editor, loc)
        