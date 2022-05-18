import math
import random
from glm import ivec3, vec2, vec3
import glm
from matplotlib.font_manager import FontEntry
import numpy as np


from mc.vectorUtil import FORWARD, LEFT, UP, XYZ, XZ, Rect, Transform, addY, distance
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeLine


class OrePile:
    """ Ore pile of ore blocks or metal blocks of that ore type. """

    def __init__(self, is_ore: bool, ore_type: str):
        block_type = "ore" if is_ore else "block"
        self.block = Block(f"{ore_type}_{block_type}")

    def build(self, itf: Interface, rect: Rect):
        self.itf = itf
        self.rect = rect
        self.width = max(rect.size.x,rect.size.y)

        middle = vec2(rect.size)/2 - vec2(0.5,0.5)
        middle = vec3(middle.x, 0, middle.y) # addY loses floats, so use ctor

        for coord in rect.inner:
            coord = addY(coord,0)

            dist = glm.distance(middle, vec3(coord))
            height = round(float(self.width) / 2.0 - dist)
            placeLine(self.itf, coord, coord + (UP * height), self.block)