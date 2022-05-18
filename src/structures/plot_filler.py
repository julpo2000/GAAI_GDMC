from glm import ivec2
import numpy as np
from mc.vectorUtil import UP, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea

class PlotFiller:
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
            struct_type.build(self.itf, Rect(ivec2(), struct_rect.size))
            self.itf.transform.pop(Transform(addY(struct_rect.begin, 0)))

        self.itf.transform.pop(Transform(UP * (self.floorY + 1)))

    def random_palette(self):
        palette = ["smooth_stone", "andesite", "polished_andesite", "stone_bricks", "stone", "cobblestone"]
        return Block(list(np.random.choice(palette, np.random.randint(2,4), replace=False)))

    def generate_structures(self, n=200):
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
        raise NotImplementedError()

    def rect_in_area(self, size):
        begin_x = np.random.randint(self.rect.size.x - size.x)
        begin_y = np.random.randint(self.rect.size.y - size.y)
        rect = Rect(ivec2(begin_x, begin_y), size)
        return rect