import copy
import random
from threading import main_thread
from glm import ivec2, ivec3
import numpy as np
from mc.vectorUtil import BACK, DOWN, FORWARD, LEFT, RIGHT, UP, XYZ, XZ, Area, Rect, Transform, addY
from mc.block import Block, mix_blocks_into_palette
from mc.interface import Interface
from mc.geometry import placeArea, placeCornerPillars, placeLine
from structures.trees.bee_nest import get_bee_nest
from util.range import Range


class Cypres:
    SIZE = ivec2(5, 5)

    def __init__(self, wood):
        self.wood = wood
        self.log = Block(f"{wood}_log")
        self.stripped = Block(f"stripped_{wood}_log")
        self.fence = Block(f"{wood}_fence")
        self.leaf = Block(f"{wood}_leaves", otherData="persistent=true")


    def build(self, itf: Interface):
        itf.transform.push(Transform(XZ))
        if bool(random.getrandbits(1)):
            WideCypres(self.wood).build(itf)
        else:
            NarrowCypres(self.wood).build(itf)
        itf.transform.pop(Transform(XZ))


class NarrowCypres(Cypres):
    def build(self, itf: Interface):
        main_height = random.randint(6,12)
        top_height = random.randint(1,3)
        # main leaves
        area = Area(size=ivec3(3,main_height,3))
        main_block =  mix_blocks_into_palette(str(self.leaf), random.randint(3,6), str(self.fence), 1)
        placeArea(itf, area, main_block)
        # bee nest
        if random.uniform(0.0, 1.0) < 0.35:
            self.build_bee_nest(itf, main_height)
        # Corners
        leaf_air = mix_blocks_into_palette(str(self.leaf), 2, "air", 1)
        placeCornerPillars(itf, area, leaf_air)
        # trunk
        area = Area(XZ, ivec3(1,main_height,1))
        log = self.log if bool(random.getrandbits(1)) else self.stripped
        placeArea(itf, area, log)
        # top leaves
        area = Area(XZ + UP * main_height, XYZ + UP * top_height)
        placeArea(itf, area, self.leaf)

    def build_bee_nest(self, itf, main_height):
        dir = random.randint(0,3)
        bee_height = random.randint(1,main_height-1)

        itf.transform.push(Transform(XZ, dir)) # into the trunk
        itf.placeBlock(BACK + UP * bee_height, get_bee_nest())
        itf.transform.pop(Transform(XZ, dir))



class WideCypres(Cypres):
    def build(self, itf: Interface):
        self.itf = itf
        # Add some bottom trunk spacing
        t = copy.deepcopy(itf.transform)
        bottom_trunk_height = random.randint(1,3)
        itf.transform.push(Transform(UP * bottom_trunk_height))
        # Build all leaf sections
        bottom_leaves_height = self.build_plus_shaped_leaves(Range(0,2))
        mid_leaves_height = self.build_mid_leaves()
        top_leaves_height = self.build_plus_shaped_leaves(Range(2,4))
        self.build_peak_leaves()
        # Finally, build the trunk
        itf.transform = t
        log = self.log if bool(random.getrandbits(1)) else self.stripped
        trunk_height = bottom_trunk_height + bottom_leaves_height + mid_leaves_height + top_leaves_height
        trunk_ground_penetration = 2
        area = Area(ivec3(1,-trunk_ground_penetration,1), ivec3(1,trunk_height+trunk_ground_penetration,1))
        placeArea(itf, area, log)


    def build_peak_leaves(self):
        peak_leaves_height = random.randint(3,5)
        area = Area(XZ, ivec3(1,peak_leaves_height,1))
        placeArea(self.itf, area, self.leaf)


    def build_mid_leaves(self):
        mid_leaves_height = random.randint(6,12)
        area = Area(size=ivec3(3,mid_leaves_height,3))
        placeArea(self.itf, area, self.leaf)
        # mid leaves corners
        leaf_air = mix_blocks_into_palette(str(self.leaf), 4, "air", 1)
        placeCornerPillars(self.itf, area, leaf_air)
        # mid side leaves
        leaf_air = mix_blocks_into_palette(str(self.leaf), 4, "air", 1)
        area = Area(UP + RIGHT + FORWARD, ivec3(1,mid_leaves_height-2,1))
        for i in range(4):
            placeArea(self.itf, area, leaf_air)
            self.itf.transform.push(Transform(LEFT*2, 1))
        self.itf.transform.push(Transform(UP * mid_leaves_height))
        return mid_leaves_height


    def build_plus_shaped_leaves(self, height: Range):
        height = random.randint(height.min,height.max)
        if height != 0:
            area = Area(size=ivec3(3,height,3))
            placeArea(self.itf, area, self.leaf)
            placeCornerPillars(self.itf, area, Block("air"))
        self.itf.transform.push(Transform(UP * height))
        return height
