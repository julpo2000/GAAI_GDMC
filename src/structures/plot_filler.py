from glm import ivec2
import numpy as np

from gdpc.vector_tools import Rect, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox
from mc.legacy_functions import placeList
from mc.worldData import WorldData

from agents.plot import Plot

from structures.foundation import IndentedFoundation


class PlotFiller:

    def build(self, editor: Editor, world_data: WorldData, plot: Plot):
        transform = Transform(addY(plot.rect.offset, plot.height))
        editor.transform.push(transform)

        self.structures = []
        self.rect = Rect(size=plot.rect.size)
        self.editor = editor
        self.world_data = world_data
        palette = self.random_palette()

        # change the blocks above to air if they are not already air
        area_air = self.rect.toBox(0, 60).inner
        blocks_to_replace = world_data.get_non_air_blocks(area_air, offset=editor.transform.translation)
        placeList(editor, blocks_to_replace, Block("air"))

        area = self.rect.toBox(-1, 1)
        placeBox(self.editor, area, palette)
        foundation = IndentedFoundation(Block("stone"), Block(""), "stone_brick_stairs")
        foundation.build(self.editor, world_data, self.rect, -2)

        self.generate_structures()

        for structure in self.structures:
            struct_rect, struct_type = structure
            self.editor.transform.push(Transform(addY(struct_rect.begin, 0)))
            struct_type.build(self.editor, Rect(ivec2(), struct_rect.size))
            self.editor.transform.pop(Transform(addY(struct_rect.begin, 0)))

        editor.transform.pop(transform)

    def random_palette(self):
        palette = ["smooth_stone", "andesite", "polished_andesite", "stone_bricks", "stone", "cobblestone"]
        return [Block(block_name) for block_name in list(np.random.choice(palette, np.random.randint(2,4), replace=False))]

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
