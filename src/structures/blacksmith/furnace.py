import random
from glm import ivec3
from matplotlib.font_manager import FontEntry
import numpy as np


from gdpc.vector_tools import SOUTH, EAST, UP, XYZ, XZ, Rect, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox, placeLine


class Furnace:
    """ A brick furnace with campfires. """

    def build(self, editor: Editor, rect: Rect):
        self.editor = editor
        self.rect = rect
        self.height = random.randint(5,9)

        self.build_base()
        self.editor.transform.push(Transform(UP * 3))
        self.build_chimney()
        self.editor.transform.pop(Transform(UP * 3))


    def build_base(self):
        for i in range(1,5):
            self.build_base_section()
            self.editor.transform.push(Transform(EAST * 2, 1))
        self.editor.placeBlock(XZ, Block("campfire"))

    def build_base_section(self):
        placeLine(self.editor, ivec3(), UP * 2, Block("bricks"))
        self.editor.placeBlock(SOUTH, Block("brick_slab"))
        self.editor.placeBlock(SOUTH + UP * 2, Block("brick_stairs", states={"facing": "east", "half": "top"}))

    def build_chimney(self):
        self.editor.transform.push(Transform(EAST))

        for i in range(1,5):
            self.build_chimney_section()
            self.editor.transform.push(Transform(XZ, 1))

        self.editor.transform.pop(Transform(EAST))
        
        self.editor.placeBlock(XZ + UP * self.height, Block("campfire", states={"signal_fire": "true"}))
        self.editor.placeBlock(XZ + UP * (self.height-1), Block("hay_block"))



    def build_chimney_section(self):
        placeLine(self.editor, ivec3(), UP * self.height, Block("bricks"))

