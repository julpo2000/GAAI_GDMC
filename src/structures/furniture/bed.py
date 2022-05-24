# Vincent Prins, s1935763

import numpy as np
from mc.geometry import placeArea
from mc.vectorUtil import *
from gdpc.lookup import COLORS
from structures.furniture.small_objects import *

class Bed:
    size = ivec3(4,3,4)

    def build(self, itf: Interface):
        self.itf = itf
        self.start = ivec3()
        self.construct_bookshelves()
        self.construct_bed_tables()
        self.construct_beds()
    
    def construct_bookshelves(self):
        bookshelf_start = self.start
        # Bottom row
        area = Area(bookshelf_start, XYZ + LEFT * 3)
        placeArea(self.itf, area, Block("bookshelf"))
        # Top row
        top_row = bookshelf_start + UP
        for i in range(4):
            if (np.random.uniform() < 0.5):
                self.itf.placeBlock(top_row + i * LEFT, Block("bookshelf"))

    def construct_bed_tables(self):
        table = self.start + FORWARD
        self.construct_bed_table(table)
        self.construct_bed_table(table + 3 * LEFT)

    def construct_bed_table(self, loc):
        self.itf.placeBlock(loc, Block("scaffolding"))
        if (np.random.uniform() < 0.5): 
            PlantPot.build(self.itf, loc + UP)
        else:
            Bonsai.build(self.itf, loc + UP)
            
    def construct_beds(self):
        colour = np.random.choice(COLORS)
        loc = self.start + LEFT + FORWARD
        self.construct_bed(loc, colour)
        self.construct_bed(loc + LEFT, colour)

    def construct_bed(self, loc, colour):
        self.itf.placeBlock(loc, Block(f"{colour}_bed", facing="north", otherData="part=head"))
        self.itf.placeBlock(loc + FORWARD, Block(f"{colour}_bed", facing="north", otherData="part=foot"))
