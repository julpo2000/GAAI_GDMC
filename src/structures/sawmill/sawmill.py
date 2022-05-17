import random
from glm import ivec2, ivec3
from matplotlib.font_manager import FontEntry
import numpy as np


from mc.vectorUtil import FORWARD, LEFT, UP, XYZ, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeLine
from structures.sawmill.binded_logs import BindedLogs
from structures.sawmill.saw import Saw


class Sawmill:
    """ A sawmill consisting of saws and storage. """
    structures = []

    def build(self, itf: Interface, rect: Rect, floorY: int):
        self.floorY = floorY
        self.rect = rect
        self.itf = itf
        self.itf.transform.push(Transform(UP * self.floorY))
        palette = self.random_palette()
        area = rect.toArea(0,1)
        placeArea(self.itf, area, palette)
        self.itf.transform.push(Transform(UP))
        self.generate_structures()
        for structure in self.structures:
            struct_rect, struct_type = structure
            self.itf.transform.push(Transform(addY(struct_rect.begin, 0)))
            struct_type.build(self.itf, Rect(ivec2(), struct_rect.size), self.random_wood())
            self.itf.transform.pop(Transform(addY(struct_rect.begin, 0)))


        self.itf.transform.pop(Transform(UP * (self.floorY + 1)))

    def random_palette(self):
        palette = ["smooth_stone", "andesite", "polished_andesite", "stone_bricks", "stone", "cobblestone"]
        return Block(list(np.random.choice(palette, np.random.randint(2,4), replace=False)))

    def generate_structures(self, n=20):
        for i in range(n):
            rect, struct_type = self.generate_structure()
            if self.collides(rect):
                continue
            self.structures.append( (rect, struct_type) )

    
    def collides(self, rect):
        for other in self.structures:
            other = other[0]
            if rect.collides(other):
                return True
        return False

    def generate_structure(self):
        if random.random() < 0.5:
            length = random.randint(4,7)
            size = ivec2(length,3)
            structure = (size, Saw())
        else:
            length = random.randint(4,10)
            width = random.randint(3,6)
            size = ivec2(length,width)
            structure = (size, BindedLogs())

        begin_x = np.random.randint(self.rect.size.x - size.x)
        begin_y = np.random.randint(self.rect.size.y - size.y)
        rect = Rect(ivec2(begin_x, begin_y), size)
        return rect, structure[1]


    def random_wood(self):
        woods = ["oak", "dark_oak", "spruce", "birch"]
        return random.choice(woods)