import numpy as np
from mc.geometry import placeArea
from mc.vectorUtil import *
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

    def build(self, itf: Interface):
        self.itf = itf
        self.start = ivec3()
        self.construct_casing()
        # Bottom shelf
        bottom_shelf_start = self.start + LEFT
        self.populate_shelf(bottom_shelf_start)
        # Top shelf
        top_shelf_start = bottom_shelf_start + 2 * UP
        self.populate_shelf(top_shelf_start)

    def construct_casing(self):
        # Both sides
        self.construct_side(self.start, "west")
        self.construct_side(self.start + 3 * LEFT, "east")
        # Mid
        mid_start = self.start + LEFT + UP
        area = Area(mid_start, LEFT + XYZ)
        placeArea(self.itf, area, Block(self.trapdoor, otherData="half=top"))
        # Top.
        if not self.no_top:
            top_start = mid_start + 2 * UP
            area = Area(top_start, LEFT + XYZ)
            placeArea(self.itf, area, Block(self.trapdoor))

    def construct_side(self, loc, dir):
        for i in range(self.size[1]-1):
            self.itf.placeBlock(loc + i * UP, Block(self.trapdoor, otherData="open=true", facing=dir))

    def populate_shelf(self, loc):
        for i in range(2):
            self.itf.placeBlock(loc + i * LEFT, random_workbench_utensil(self.generator))
