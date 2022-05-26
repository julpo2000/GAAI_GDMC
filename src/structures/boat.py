import copy
import random
from glm import ivec2, ivec3
import numpy as np
from mc.vectorUtil import BACK, DOWN, FORWARD, LEFT, RIGHT, UP, XYZ, XZ, Area, Rect, Transform, addY
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeCornerPillars, placeLine
from gdpc.lookup import COLORS

from structures.furniture.small_objects import Lighting

class Boat:

    def __init__(self, wood):
        self.wood = wood


    def build(self, itf: Interface):
        self.itf = itf
        self.itf.transform.push(Transform(FORWARD))
        self.build_deck_half(True)
        self.itf.transform.push(Transform(LEFT * 7,2))
        self.build_deck_half(False)
        self.itf.transform.pop(Transform(LEFT * 7,2))
        self.itf.transform.pop(Transform(FORWARD))


    def build_deck_half(self, has_mast):
        self.itf.transform.push(Transform(LEFT))
        self.build_front()
        self.itf.transform.push(Transform(LEFT))
        self.build_deck_section()
        self.itf.placeBlock(DOWN, Block(f"{self.wood}_trapdoor", otherData="waterlogged=true,half=top"))
        self.itf.transform.push(Transform(LEFT))
        self.build_deck_section()
        if has_mast:
            self.build_mast()
        self.itf.placeBlock(DOWN, Block(f"{self.wood}_slab", otherData="waterlogged=true,type=top"))
        self.itf.transform.pop(Transform(LEFT * 3))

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
            main_block = Block(f"stripped_{self.wood}_log", axis="x")
            

        self.itf.placeBlock(ivec3(), main_block)
        if supports_light:
            self.build_light_or_air()   

        return self.build_deck_section_sides(needs_sides)


    def build_deck_section_sides(self, needs_sides):
        if needs_sides:
            # slab needs sides
            if np.random.uniform() < 0.5:
                side_block = Block(f"{self.wood}_trapdoor", otherData="open=true")
            else:
                side_block = Block(f"{self.wood}_wall_sign")
        else:
            # Others can also have air on the sides
            if np.random.uniform() < 0.333:
                side_block = Block(f"{self.wood}_trapdoor", otherData="open=true")
            elif np.random.uniform() < 0.5:
                side_block = Block(f"{self.wood}_wall_sign")
            else:
                return

        side_block.facing = "north"
        self.itf.placeBlock(BACK, side_block)
        side_block.facing = "south"
        self.itf.placeBlock(FORWARD, side_block)
        

    def build_light_or_air(self, disable_air: bool = False):
        if disable_air or np.random.uniform() < 0.8:
            self.itf.transform.push(Transform(UP))
            Lighting.build(self.itf, ivec3())
            self.itf.transform.pop(Transform(UP))

    def build_front(self):
        self.itf.placeBlock(ivec3(), Block(f"{self.wood}_stairs", facing="east", otherData="half=top"))
        if np.random.uniform() < 0.5: # viking
            self.itf.placeBlock(UP, Block(f"{self.wood}_stairs", facing="east"))
            self.itf.placeBlock(UP + RIGHT, Block(f"{self.wood}_slab"))
        elif np.random.uniform() < 0.65: # prefer fence over air
            self.itf.placeBlock(UP, Block(f"{self.wood}_fence"))
        else:
            self.build_light_or_air()

    def build_mast(self):
        # Base
        self.itf.placeBlock(ivec3(), Block(f"stripped_{self.wood}_log", axis="y"))
        # Mast
        mast_height = random.randint(2,3)
        area = Area(UP, XYZ + mast_height * UP)
        placeArea(self.itf, area, Block(f"{self.wood}_fence"))
        # sail
        sail_height = random.randint(0,2)
        area = Area(mast_height * UP + BACK, XYZ + sail_height * UP + 2 * FORWARD)
        for i in range(2):
            placeArea(self.itf, area, Block(f"{self.wood}_fence"))
        area.begin += LEFT
        color = random.choice(COLORS)
        placeArea(self.itf, area, Block(f"{color}_wall_banner", facing="east"))
        # light
        self.itf.transform.push(Transform(UP * (mast_height + sail_height)))
        self.build_light_or_air(disable_air=True)
        self.itf.transform.pop(Transform(UP * (mast_height + sail_height)))



    

        

