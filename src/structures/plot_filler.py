from glm import ivec2
import numpy as np

from mc.vectorUtil import Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeList
from mc.worldData import WorldData

from agents.plot import Plot

from structures.foundation import IndentedFoundation


class PlotFiller:

    def build(self, itf: Interface, world_data: WorldData, plot: Plot):
        transform = Transform(addY(plot.rect.offset, plot.height))
        itf.transform.push(transform)

        self.structures = []
        self.rect = Rect(size=plot.rect.size)
        self.itf = itf
        self.world_data = world_data
        palette = self.random_palette()

        # change the blocks above to air if they are not already air
        area_air = self.rect.toArea(0, 60).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air, offset=itf.transform.translation)
        placeList(itf, blocks_to_replace, Block("air"))

        area = self.rect.toArea(-1, 1)
        placeArea(self.itf, area, palette)
        foundation = IndentedFoundation(Block("stone"), Block(""), "stone_brick_stairs")
        foundation.build(self.itf, world_data, self.rect, -2)

        self.generate_structures()

        for structure in self.structures:
            struct_rect, struct_type = structure
            self.itf.transform.push(Transform(addY(struct_rect.begin, 0)))
            struct_type.build(self.itf, Rect(ivec2(), struct_rect.size))
            self.itf.transform.pop(Transform(addY(struct_rect.begin, 0)))

        itf.transform.pop(transform)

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
