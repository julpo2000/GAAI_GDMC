import numpy as np
from gdpc.geometry import placeCheckeredBox
from gdpc.vector_tools import *
from structures.furniture.small_objects import *

class Kitchen:
    size = ivec3(3,2,6)

    def build(self, editor: Editor):
        self.editor = editor
        self.start = ivec3()
        area = Box(size=Kitchen.size * XZ + UP)
        placeCheckeredBox(self.editor, area, Block("black_carpet"), Block("white_carpet"))
        self.construct_utensils()

    def construct_utensils(self):
        utensils_begin = self.start + EAST + SOUTH
        for i in range(4):
            if (np.random.uniform() < 0.8):
                loc = utensils_begin + i * SOUTH
                utensil = random_kitchen_utensil()
                self.editor.placeBlock(loc, utensil)
                if (np.random.uniform() < 0.666):
                    plate = random_plate()
                    self.editor.placeBlock(loc + UP, plate)
