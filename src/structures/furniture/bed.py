import numpy as np
from gdpc.geometry import placeBox
from gdpc.vector_tools import *
from gdpc.lookup import DYE_COLORS
from structures.furniture.small_objects import *

class Bed:
    size = ivec3(4,3,3)

    def build(self, editor: Editor):
        self.editor = editor
        self.start = ivec3()
        self.construct_bookshelves()
        self.construct_bed_tables()
        self.construct_beds()
    
    def construct_bookshelves(self):
        bookshelf_start = self.start
        # Bottom row
        area = Box(bookshelf_start, XYZ + EAST * 3)
        placeBox(self.editor, area, Block("bookshelf"))
        # Top row
        top_row = bookshelf_start + UP
        for i in range(4):
            if (np.random.uniform() < 0.5):
                self.editor.placeBlock(top_row + i * EAST, Block("bookshelf"))

    def construct_bed_tables(self):
        table = self.start + SOUTH
        self.construct_bed_table(table)
        self.construct_bed_table(table + 3 * EAST)

    def construct_bed_table(self, loc):
        self.editor.placeBlock(loc, Block("scaffolding"))
        if (np.random.uniform() < 0.5): 
            PlantPot.build(self.editor, loc + UP)
        else:
            Bonsai.build(self.editor, loc + UP)
            
    def construct_beds(self):
        colour = np.random.choice(list(DYE_COLORS))
        loc = self.start + EAST + SOUTH
        self.construct_bed(loc, colour)
        self.construct_bed(loc + EAST, colour)

    def construct_bed(self, loc, colour):
        self.editor.placeBlock(loc, Block(f"{colour}_bed", states={"facing": "north", "part": "head"}))
        self.editor.placeBlock(loc + SOUTH, Block(f"{colour}_bed", states={"facing": "north", "part": "foot"}))
