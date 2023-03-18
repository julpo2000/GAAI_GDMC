import numpy as np
from gdpc.vector_tools import *
from structures.furniture.small_objects import *
from structures.container_item.container_item_factory import GenericItemFactory


class Workbench:
    size = ivec3(3,2,3)

    def __init__(self, wood_type, generator = GenericItemFactory()):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.sign = f"{self.wood_type}_wall_sign"
        self.generator = generator


    def build(self, editor: Editor):
        self.start = ivec3() + SOUTH
        self.editor = editor
        for i in range(3):
            loc = self.start + i * EAST
            self.construct_table_top(loc)
            self.construct_table_object(loc + UP)

    def construct_table_top(self, loc):
        self.editor.placeBlock(loc, Block(self.planks))
        self.editor.placeBlock(loc + SOUTH, Block(self.sign, states={"facing": "south"}))
        self.editor.placeBlock(loc + NORTH, Block(self.sign, states={"facing": "north"}))

    def construct_table_object(self, loc):
        self.editor.placeBlock(loc, random_workbench_utensil(self.generator))
