import math
import random
from glm import ivec3, vec2, vec3
import glm
from matplotlib.font_manager import FontEntry
import numpy as np


from gdpc.vector_tools import SOUTH, EAST, UP, XYZ, XZ, Rect, addY, distance
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox, placeLine


class OrePile:
    """ Ore pile of ore blocks or metal blocks of that ore type. """

    def __init__(self, is_ore: bool, ore_type: str):
        block_type = "ore" if is_ore else "block"
        self.block = Block(f"{ore_type}_{block_type}")

    def build(self, editor: Editor, rect: Rect):
        self.editor = editor
        self.rect = rect
        self.width = max(rect.size.x,rect.size.y)

        middle = vec2(rect.size)/2 - vec2(0.5,0.5)
        middle = vec3(middle.x, 0, middle.y) # addY loses floats, so use ctor

        for coord in rect.inner:
            coord = addY(coord,0)

            dist = glm.distance(middle, vec3(coord))
            height = round(float(self.width) / 2.0 - dist)
            placeLine(self.editor, coord, coord + (UP * height), self.block)