import numpy as np
from gdpc.geometry import placeCheckeredBox, placeRect
from gdpc.vector_tools import *
from structures.furniture.small_objects import *
from gdpc.lookup import DYE_COLORS


class Lamp:
    size = ivec3(1,2,1)

    def __init__(self, wood_type, size=None):
        if size:
            self.size = size
        self.table = Block(f"stripped_{wood_type}_wood", states={"axis": "y"})

    def build(self, editor: Editor):
        self.editor = editor
        self.editor.placeBlock(ivec3(), self.table)
        self.editor.placeBlock(UP, Block("minecraft:lantern"))


class PlantPot:
    size = ivec3(1,2,1)

    def __init__(self, wood_type, size=None):
        if size:
            self.size = size
        self.table = Block(f"stripped_{wood_type}_wood", states={"axis": "y"})

    def build(self, editor: Editor):
        self.editor = editor
        self.editor.placeBlock(ivec3(), self.table)
        self.editor.placeBlock(UP, random_bonsai_stem())


class SmallCorridorTable:
    size = ivec3(2,2,1)

    def __init__(self, wood_type, size=None):
        if size:
            self.size = size
        self.table = Block(f"stripped_{wood_type}_wood", states={"axis": "y"})

    def build(self, editor: Editor):
        self.editor = editor
        self.editor.placeBlock(ivec3(), self.table)
        if random.getrandbits(1):
            self.editor.placeBlock(UP, random_flower(potted=True))

        self.editor.placeBlock(EAST, self.table)
        if 1:
            Candles.build(self.editor, loc=UP+EAST)

class SmallTable:
    size = ivec3(2,2,2)

    def __init__(self, wood_type):
        self.table = Block(f"stripped_{wood_type}_wood", states={"axis": "y"})

    def build(self, editor: Editor):
        self.editor = editor
        self.editor.placeBlock(ivec3(), self.table)
        placeRect(editor, Rect(size=ivec2(2, 2)), block=self.table, y=0)
        if random.getrandbits(1):
            self.editor.placeBlock(UP + EAST, random_bonsai_stem())

        if random.getrandbits(1):
            self.editor.placeBlock(ivec3(), random_workbench_utensil())


class HangingLantern:
    size = ivec3(1,3,1)

    def build(self, editor: Editor):
        self.editor = editor
        self.start = ivec3()
        self.editor.placeBlock(2*UP, Block("minecraft:lantern", states={"hanging": "true"}))


class SmallBed:
    size = ivec3(2, 2, 1)

    def __init__(self, wood_type):
        self.wood_type = wood_type

    def build(self, editor: Editor):
        colour = np.random.choice(list(DYE_COLORS))
        self.construct_bed(editor, colour)

    def construct_bed(self, editor, colour):
        # editor.placeBlock(ivec3(), Block(f"{colour}_bed", states={"facing": "west", "part": "head"}))
        editor.placeBlock(EAST, Block(f"{colour}_bed", states={"facing": "west", "part": "foot"}))




class WorkbenchSmall:
    size = ivec3(2,2,1)

    def __init__(self, wood_type, generator = GenericItemFactory()):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.generator = generator

    def build(self, editor: Editor):
        self.start = ivec3()
        self.editor = editor
        for i in range(2):
            loc = self.start + i * EAST
            self.construct_table_top(loc)
            self.construct_table_object(loc + UP)

    def construct_table_top(self, loc):
        self.editor.placeBlock(loc, Block(self.planks))

    def construct_table_object(self, loc):
        self.editor.placeBlock(loc, random_workbench_utensil(self.generator))