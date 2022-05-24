from glm import ivec2
import numpy as np
from mc.vectorUtil import UP, Rect, Transform, addY, Area
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeList
from mc.worldData import WorldData
from structures.foundation import IndentedFoundation


class PlotFiller:

    def build(self, itf: Interface, rect: Rect, world_data: WorldData):
        self.structures = []
        # self.floorY = floorY
        self.rect = rect
        self.itf = itf
        # self.itf.transform.push(Transform(UP * self.floorY))
        palette = self.random_palette()

        # change the blocks above to air if they are not already air
        area_air = rect.toArea(1, 60).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air, offset=itf.transform.translation)
        placeList(itf, blocks_to_replace, Block("air"))

        area = rect.toArea(0, 1)
        placeArea(self.itf, area, palette)
        foundation = IndentedFoundation(Block("stone"), Block("stone_bricks"), "stone_brick_stairs")
        foundation.build(self.itf, world_data, rect, - 1)
        self.itf.transform.push(Transform(UP))
        self.generate_structures()

        for structure in self.structures:
            struct_rect, struct_type = structure
            self.itf.transform.push(Transform(addY(struct_rect.begin, 0)))
            struct_type.build(self.itf, Rect(ivec2(), struct_rect.size))
            self.itf.transform.pop(Transform(addY(struct_rect.begin, 0)))

        self.itf.transform.pop(Transform(UP))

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
