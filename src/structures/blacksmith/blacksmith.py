import random
from re import X
from glm import ivec2, ivec3
from matplotlib.font_manager import FontEntry
import numpy as np


from mc.vectorUtil import FORWARD, LEFT, UP, XYZ, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeLine
from structures.blacksmith.furnace import Furnace
from structures.blacksmith.furnace_hut import FurnaceHut
from structures.blacksmith.ore_pile import OrePile
from structures.sawmill.binded_logs import BindedLogs
from structures.sawmill.saw import Saw


class Blacksmith:
    """ A blacksmith consisting of a furnace and ore and metal blocks. """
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

    def generate_structures(self, n=20):
        # Always add a furnace
        rect, struct_type = self.generate_furnace()
        self.structures.append( (rect, struct_type) )   

        for i in range(n):
            rect, struct_type = self.generate_ore_pile()
            if self.collides(rect):
                continue
            self.structures.append( (rect, struct_type) )

    
    def collides(self, rect):
        for other in self.structures:
            other = other[0]
            if rect.collides(other):
                return True
        return False

    def generate_furnace(self):
        x = random.randint(9,13)
        y = random.randint(9,13)
        size = ivec2(x,y)
        rect = self.rect_in_area(size)
        return (rect, FurnaceHut())

    def generate_ore_pile(self):
        is_ore = bool(random.getrandbits(1))
        pile = OrePile(is_ore, self.random_ore())
        x = random.randint(2,6)
        y = random.randint(2,6)
        size = ivec2(x,y)
        rect = self.rect_in_area(size)
        return rect, pile

    def random_ore(self):
        ores = ["iron", "gold", "coal"]
        return random.choice(ores)

    def rect_in_area(self, size):
        begin_x = np.random.randint(self.rect.size.x - size.x)
        begin_y = np.random.randint(self.rect.size.y - size.y)
        rect = Rect(ivec2(begin_x, begin_y), size)
        return rect
