import numpy as np
from gdpc.geometry import placeBox
from gdpc.vector_tools import *
from structures.furniture.small_objects import *
from structures.container_item.container_item_factory import GenericItemFactory

class Shelf:
    size = ivec3(4,4,1)

    def __init__(self, wood_type, generator = GenericItemFactory(), no_top=False):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.trapdoor = f"{self.wood_type}_trapdoor"
        self.generator = generator
        self.no_top = no_top

    def build(self, editor: Editor):
        self.editor = editor
        self.start = ivec3()
        self.construct_casing()
        # Bottom shelf
        bottom_shelf_start = self.start + EAST
        self.populate_shelf(bottom_shelf_start)
        # Top shelf
        top_shelf_start = bottom_shelf_start + 2 * UP
        self.populate_shelf(top_shelf_start)

    def construct_casing(self):
        # Both sides
        self.construct_side(self.start, "west")
        self.construct_side(self.start + 3 * EAST, "east")
        # Mid
        mid_start = self.start + EAST + UP
        area = Box(mid_start, EAST + XYZ)
        placeBox(self.editor, area, Block(self.trapdoor, states={"half": "top"}))
        # Top.
        if not self.no_top:
            top_start = mid_start + 2 * UP
            area = Box(top_start, EAST + XYZ)
            placeBox(self.editor, area, Block(self.trapdoor))

    def construct_side(self, loc, dir):
        for i in range(self.size[1]-1):
            self.editor.placeBlock(loc + i * UP, Block(self.trapdoor, states={"facing": dir, "open": "true"}))

    def populate_shelf(self, loc):
        for i in range(2):
            self.editor.placeBlock(loc + i * EAST, random_workbench_utensil(self.generator))
