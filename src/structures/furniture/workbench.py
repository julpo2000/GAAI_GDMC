import numpy as np
from mc.vectorUtil import *
from structures.furniture.small_objects import *
from structures.container_item.container_item_factory import GenericItemFactory


class Workbench:
    size = ivec3(3,2,3)

    def __init__(self, wood_type, generator = GenericItemFactory()):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.sign = f"{self.wood_type}_wall_sign"
        self.generator = generator


    def build(self, itf: Interface):
        self.start = ivec3() + FORWARD
        self.itf = itf
        for i in range(3):
            loc = self.start + i * LEFT
            self.construct_table_top(loc)
            self.construct_table_object(loc + UP)

    def construct_table_top(self, loc):
        self.itf.placeBlock(loc, Block(self.planks))
        self.itf.placeBlock(loc + FORWARD, Block(self.sign, facing="south"))
        self.itf.placeBlock(loc + BACK, Block(self.sign, facing="north"))

    def construct_table_object(self, loc):
        self.itf.placeBlock(loc, random_workbench_utensil(self.generator))
