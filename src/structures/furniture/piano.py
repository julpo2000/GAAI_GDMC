# Vincent Prins, s1935763

import numpy as np
from mc.geometry import placeArea
from mc.vectorUtil import *
from structures.furniture.small_objects import *

class Piano:
    size = ivec3(6,3,5)

    def __init__(self, wood_type):
        self.wood_type = wood_type
        self.planks = f"{self.wood_type}_planks"
        self.stairs = f"{self.wood_type}_stairs"
        self.slab = f"{self.wood_type}_slab"
        self.trapdoor = f"{self.wood_type}_trapdoor"
        self.button = f"{self.wood_type}_button"
        self.sign = f"{self.wood_type}_wall_sign"
    
    def build(self, itf: Interface):
        self.itf = itf
        self.start = ivec3()
        self.construct_chair()
        self.construct_keyboard()
        self.construct_body()
        self.construct_casing()

    def construct_chair(self):
        chair = self.start + LEFT + 2 * FORWARD
        self.itf.placeBlock(chair, Block(self.stairs, facing="west"))
        self.construct_chair_arms(chair)

    def construct_chair_arms(self, loc):
        self.itf.placeBlock(loc + FORWARD, Block(self.sign,facing="south"))
        self.itf.placeBlock(loc + BACK, Block(self.sign,facing="north"))

    def construct_keyboard(self):
        loc = self.start + 3 * LEFT + FORWARD
        notes = self.compose_chord()
        for i in range(3):
            base = loc + i * FORWARD
            self.itf.placeBlock(base, Block("scaffolding"))
            self.itf.placeBlock(base + UP, Block("note_block",otherData=f"note={notes[i]}"))
            # Middle button
            if (i == 1):
                self.itf.placeBlock(base + UP + RIGHT, Block(self.button, otherData="face=wall", facing="west"))

    def compose_chord(self):
        # Minecraft note blocks have 25 notes.
        # The third of a triad is at note 7
        root = np.random.randint(25-7)

        if (np.random.uniform() < 0.5):
            # Major chord
            return [root, root+4, root+7]
        else:
            # Minor chord
            return [root, root+3, root+7]

    def construct_body(self):
        bottom_left = self.start + 4 * LEFT + FORWARD
        top_right = bottom_left + 2 * FORWARD + 2 * UP
        # Both sides.
        area = Area(bottom_left, top_right - bottom_left + XYZ)
        placeArea(self.itf, area, Block(self.planks))
        # Overwrite middle section.
        self.itf.placeBlock(bottom_left + FORWARD + UP, Block("lectern", otherData="has_book=true",facing="west"))
        self.itf.placeBlock(bottom_left + FORWARD + 2 * UP, Block(self.slab, otherData="type=top"))

    def construct_casing(self):
        self.construct_casing_back()
        self.construct_casing_sides()

    def construct_casing_sides(self):
        casing_side = self.start + 3 * LEFT
        self.construct_casing_side(casing_side, "north")
        self.construct_casing_side(casing_side + 4 * FORWARD, "south")

    def construct_casing_back(self):
        bottom_left = self.start + 5 * LEFT + FORWARD
        top_right = bottom_left + 2 * FORWARD + 2 * UP
        area = Area(bottom_left, top_right - bottom_left + XYZ)
        placeArea(self.itf, area, Block(self.trapdoor, otherData="open=true",facing="east"))
    
    def construct_casing_side(self, loc, dir):
        area = Area(loc, (2 * UP + LEFT) + XYZ)
        placeArea(self.itf, area, Block(self.trapdoor, otherData="open=true",facing=dir))
        # Gap next to keyboard.
        self.itf.placeBlock(loc + 2 * UP, Block("air"))
