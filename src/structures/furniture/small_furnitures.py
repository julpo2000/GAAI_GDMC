import numpy as np
from mc.geometry import placeCheckeredArea, placeRect
from mc.vectorUtil import *
from structures.furniture.small_objects import *
from gdpc.lookup import COLORS


class Lamp:
    size = ivec3(1,2,1)

    def __init__(self, wood_type, size=None):
        if size:
            self.size = size
        self.table = Block(f"stripped_{wood_type}_wood[axis=y]")

    def build(self, itf: Interface):
        self.itf = itf
        self.itf.placeBlock(ivec3(), self.table)
        self.itf.placeBlock(UP, Block("minecraft:lantern"))


class PlantPot:
    size = ivec3(1,2,1)

    def __init__(self, wood_type, size=None):
        if size:
            self.size = size
        self.table = Block(f"stripped_{wood_type}_wood[axis=y]")

    def build(self, itf: Interface):
        self.itf = itf
        self.itf.placeBlock(ivec3(), self.table)
        self.itf.placeBlock(UP, random_bonsai_stem())


class SmallCorridorTable:
    size = ivec3(2,2,1)

    def __init__(self, wood_type, size=None):
        if size:
            self.size = size
        self.table = Block(f"stripped_{wood_type}_wood[axis=y]")

    def build(self, itf: Interface):
        self.itf = itf
        self.itf.placeBlock(ivec3(), self.table)
        if random.getrandbits(1):
            self.itf.placeBlock(UP, random_flower(potted=True))

        self.itf.placeBlock(LEFT, self.table)
        if 1:
            Candles.build(self.itf, loc=UP+LEFT)

class SmallTable:
    size = ivec3(2,2,2)

    def __init__(self, wood_type):
        self.table = Block(f"stripped_{wood_type}_wood[axis=y]")

    def build(self, itf: Interface):
        self.itf = itf
        self.itf.placeBlock(ivec3(), self.table)
        placeRect(itf, Rect(size=ivec2(2, 2)), block=self.table, y=0)
        if random.getrandbits(1):
            self.itf.placeBlock(UP + LEFT, random_bonsai_stem())

        if random.getrandbits(1):
            self.itf.placeBlock(ivec3(), random_workbench_utensil())


class HangingLantern:
    size = ivec3(1,3,1)

    def build(self, itf: Interface):
        self.itf = itf
        self.start = ivec3()
        self.itf.placeBlock(2*UP, Block("minecraft:lantern[hanging=true]"))


class SmallBed:
    size = ivec3(2, 2, 1)

    def __init__(self, wood_type):
        self.wood_type = wood_type

    def build(self, itf: Interface):
        colour = np.random.choice(COLORS)
        self.construct_bed(itf, colour)

    def construct_bed(self, itf, colour):
        itf.placeBlock(ivec3(), Block(f"{colour}_bed", facing="west", otherData="part=head"))
        itf.placeBlock(LEFT, Block(f"{colour}_bed", facing="west", otherData="part=foot"))




class WorkbenchSmall:
    size = ivec3(2,2,1)

    def __init__(self, wood_type, generator = GenericItemFactory()):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.generator = generator

    def build(self, itf: Interface):
        self.start = ivec3()
        self.itf = itf
        for i in range(2):
            loc = self.start + i * LEFT
            self.construct_table_top(loc)
            self.construct_table_object(loc + UP)

    def construct_table_top(self, loc):
        self.itf.placeBlock(loc, Block(self.planks))

    def construct_table_object(self, loc):
        self.itf.placeBlock(loc, random_workbench_utensil(self.generator))