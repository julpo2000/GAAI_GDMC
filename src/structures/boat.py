import copy
import random
from glm import ivec2, ivec3
import numpy as np
from gdpc.vector_tools import NORTH, DOWN, SOUTH, EAST, WEST, UP, XYZ, XZ, Box, Rect, addY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox
from gdpc.lookup import DYE_COLORS

from structures.furniture.small_objects import Lighting

class Boat:
    SIZE = ivec2(8, 3)


    def __init__(self, wood):
        self.wood = wood


    def build(self, editor: Editor):
        self.editor = editor
        self.editor.transform.push(Transform(SOUTH))
        self.build_deck_half(True)
        self.editor.transform.push(Transform(EAST * 7,2))
        self.build_deck_half(False)
        self.editor.transform.pop(Transform(EAST * 7,2))
        self.editor.transform.pop(Transform(SOUTH))


    def build_deck_half(self, has_mast):
        self.editor.transform.push(Transform(EAST))
        self.build_front()
        self.editor.transform.push(Transform(EAST))
        self.build_deck_section()
        self.editor.placeBlock(DOWN, Block(f"{self.wood}_trapdoor", states={"waterlogged": "true", "half": "top"}))
        self.editor.transform.push(Transform(EAST))
        self.build_deck_section()
        if has_mast:
            self.build_mast()
        self.editor.placeBlock(DOWN, Block(f"{self.wood}_slab", states={"waterlogged": "true", "type": "top"}))
        self.editor.transform.pop(Transform(EAST * 3))

    def build_deck_section(self):
        supports_light = True
        needs_sides = False
        if np.random.uniform() < 0.7: # Preference for slab, looks cooler
            main_block = Block(f"{self.wood}_slab")
            supports_light = False
            needs_sides = True
        elif np.random.uniform() < 0.5:
            main_block = Block(f"{self.wood}_planks")
        else:
            main_block = Block(f"stripped_{self.wood}_log", states={"axis": "x"})


        self.editor.placeBlock(ivec3(), main_block)
        if supports_light:
            self.build_light_or_air()

        return self.build_deck_section_sides(needs_sides)


    def build_deck_section_sides(self, needs_sides):
        if needs_sides:
            # slab needs sides
            if np.random.uniform() < 0.5:
                side_block = Block(f"{self.wood}_trapdoor", states={"open": "true"})
            else:
                side_block = Block(f"{self.wood}_wall_sign")
        else:
            # Others can also have air on the sides
            if np.random.uniform() < 0.333:
                side_block = Block(f"{self.wood}_trapdoor", states={"open": "true"})
            elif np.random.uniform() < 0.5:
                side_block = Block(f"{self.wood}_wall_sign")
            else:
                return

        side_block.facing = "north"
        self.editor.placeBlock(NORTH, side_block)
        side_block.facing = "south"
        self.editor.placeBlock(SOUTH, side_block)


    def build_light_or_air(self, disable_air: bool = False):
        if disable_air or np.random.uniform() < 0.8:
            self.editor.transform.push(Transform(UP))
            Lighting.build(self.editor, ivec3())
            self.editor.transform.pop(Transform(UP))

    def build_front(self):
        self.editor.placeBlock(ivec3(), Block(f"{self.wood}_stairs", states={"facing": "east", "half": "top"}))
        if np.random.uniform() < 0.5: # viking
            self.editor.placeBlock(UP, Block(f"{self.wood}_stairs", states={"facing": "east"}))
            self.editor.placeBlock(UP + WEST, Block(f"{self.wood}_slab"))
        elif np.random.uniform() < 0.65: # prefer fence over air
            self.editor.placeBlock(UP, Block(f"{self.wood}_fence"))
        else:
            self.build_light_or_air()

    def build_mast(self):
        # Base
        self.editor.placeBlock(ivec3(), Block(f"stripped_{self.wood}_log", states={"axis": "y"}))
        # Mast
        mast_height = random.randint(2,3)
        area = Box(UP, XYZ + mast_height * UP)
        placeBox(self.editor, area, Block(f"{self.wood}_fence"))
        # sail
        sail_height = random.randint(0,2)
        area = Box(mast_height * UP + NORTH, XYZ + sail_height * UP + 2 * SOUTH)
        for i in range(2):
            placeBox(self.editor, area, Block(f"{self.wood}_fence"))
        area.begin += EAST
        color = random.choice(list(DYE_COLORS))
        placeBox(self.editor, area, Block(f"{color}_wall_banner", states={"facing": "east"}))
        # light
        self.editor.transform.push(Transform(UP * (mast_height + sail_height)))
        self.build_light_or_air(disable_air=True)
        self.editor.transform.pop(Transform(UP * (mast_height + sail_height)))
