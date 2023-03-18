import random
from glm import ivec3
from matplotlib.font_manager import FontEntry
import numpy as np


from gdpc.vector_tools import SOUTH, EAST, UP, XYZ, Rect, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox, placeLine


class Saw:
    """ A saw that may be build on top of a support platform. """
    def __init__(self, wood):
        self.wood = wood

    def build(self, editor: Editor, rect: Rect):
        self.editor = editor
        self.rect = rect
        self.length = rect.size.x-1
        build_support = False
        if self.length >= 4 and random.random() < 0.7:
            build_support = True

        if build_support:
            self.editor.transform.push(Transform(UP + EAST))
            self.build_saw(self.length - 2)
            self.editor.transform.pop(Transform(UP + EAST))
            self.build_support()
        else:
            self.build_saw(self.length)

    def build_saw(self, length):
        placeLine(self.editor, ivec3(), EAST * length, Block(f"{self.wood}_slab"))
        placeLine(self.editor, SOUTH, SOUTH + EAST * length, Block(f"stonecutter", states={"facing": "south"}))
        placeLine(self.editor, SOUTH + UP, SOUTH + EAST * length + UP, Block(f"stripped_{self.wood}_log", states={"axis": "x"}))
        placeLine(self.editor, SOUTH * 2, (SOUTH*2) + EAST * length, Block(f"{self.wood}_slab"))

    def build_support(self):
        palette = self.random_palette()
        full_palette = [Block(name) for name in palette]
        slab_palette = [Block(name) for name in [f"{x[:-1]}_slab"if x == 'stone_bricks' else f"{x}_slab" for x in palette]]
        area = self.rect.toBox(0,1)
        placeBox(self.editor, area, full_palette)
        self.editor.placeBlock(area.begin, slab_palette)
        self.editor.placeBlock(area.end - XYZ - 2*SOUTH, slab_palette)
        self.editor.placeBlock(area.begin + 2*SOUTH, slab_palette)
        self.editor.placeBlock(area.end - XYZ, slab_palette)

        placeLine(self.editor, ivec3(0,1,1), ivec3(0,2,1), Block(f"{self.wood}_fence"))
        placeLine(self.editor, area.end - XYZ + ivec3(0,1,-1), area.end - XYZ + ivec3(0,2,-1), Block(f"{self.wood}_fence"))


    def random_palette(self):
        palette = ["smooth_stone", "andesite", "polished_andesite", "stone_bricks", "stone"]
        return list(np.random.choice(palette, np.random.randint(1,3), replace=False))
