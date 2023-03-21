import numpy as np
from gdpc.vector_tools import *
from structures.furniture.small_objects import *

class Clock:
    size = ivec3(1,4,3)

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.slab = f"{self.wood_type}_slab"
        self.trapdoor = f"{self.wood_type}_trapdoor"

    def build(self, editor: Editor):
        self.editor = editor
        self.start = SOUTH
        self.construct_clockworks()
        self.construct_casing()

    def construct_clockworks(self):
        self.editor.placeBlock(self.start + 3 * UP, Block("lodestone"))
        self.editor.placeBlock(self.start + 2 * UP, Block("chain"))
        self.editor.placeBlock(self.start + UP, Block("bell", states={"attachment": "ceiling"}))


    def construct_casing(self):
        # Bottom
        self.editor.placeBlock(self.start, Block(self.slab))
        # both sides
        self.construct_side(self.start + SOUTH, "south")
        self.construct_side(self.start + NORTH, "north")

    def construct_side(self, loc, dir):
        for i in range(self.size[1]):
            self.editor.placeBlock(loc + i * UP, Block(self.trapdoor, states={"facing": dir, "open": "true"}))
