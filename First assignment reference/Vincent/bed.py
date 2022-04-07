# Vincent Prins, s1935763

import numpy as np
from place_blocks import *
from small_objects import *
import vectors as vec

class Bed:
    size = np.array([4,3,4])

    def construct(self, loc):
        self.start = loc
        self.construct_bookshelves()
        self.construct_bed_tables()
        self.construct_beds()
    
    def construct_bookshelves(self):
        bookshelf_start = self.start
        # Bottom row
        place_blocks(bookshelf_start, bookshelf_start + vec.LEFT * 3, "bookshelf")
        # Top row
        top_row = bookshelf_start + vec.UP
        for i in range(4):
            if (np.random.uniform() < 0.5):
                place_block(top_row + i * vec.LEFT, "bookshelf")

    def construct_bed_tables(self):
        table = self.start + vec.FORWARD
        self.construct_bed_table(table)
        self.construct_bed_table(table + 3 * vec.LEFT)

    def construct_bed_table(self, loc):
        place_block(loc, "scaffolding")
        if (np.random.uniform() < 0.5): 
            PlantPot.construct(loc + vec.UP)
        else:
            Bonsai.construct(loc + vec.UP)
            
    def construct_beds(self):
        colour = random_colour_palette(1)[0]
        loc = self.start + vec.LEFT + vec.FORWARD
        self.construct_bed(loc, colour)
        self.construct_bed(loc + vec.LEFT, colour)

    def construct_bed(self, loc, colour):
        place_block(loc, f"{colour}_bed[facing=north,part=head]")
        place_block(loc + vec.FORWARD, f"{colour}_bed[facing=north,part=foot]")
