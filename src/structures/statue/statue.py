import copy
import random
import numpy as np
from glm import ivec2, ivec3

from gdpc.minecraft_tools import signBlock
from gdpc.vector_tools import NORTH, DOWN, SOUTH, EAST, WEST, UP, XZ, Box, Rect
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox
from mc.legacy_functions import placeCornerPillars
from mc.worldData import WorldData

from names.generate_names import Person
from structures.foundation import GroundExtendingFoundation

from structures.statue.statue_objects import HandheldLantern, Hoe, Shield, StoneTorch, Sword, WarBanner, convert_stone_to_other


class Statue:
    SIZE = ivec2(5, 5)


    def __init__(self, wood: str):
        self.wood = wood
        palette = self.random_palette()
        self.pedestal = palette[0]
        self.pedestal_stairs = convert_stone_to_other(self.pedestal, "stairs")
        self.pedestal_slab = convert_stone_to_other(self.pedestal, "slab")
        self.primary = palette[1]
        self.secondary = palette[2]
        self.person: Person = Person.get_random()


    def random_palette(self):
        palette = ["granite", "andesite", "diorite", "cobblestone", "mossy_cobblestone", "sandstone", "end_stone_bricks", "polished_blackstone", \
            "bricks", "stone_bricks", "mossy_stone_bricks", "nether_bricks", "red_nether_bricks", "polished_blackstone_bricks"]
        return np.random.choice(palette, 3, replace=False)


    def build(self, editor: Editor, world_data: WorldData):
        self.editor = editor
        t = copy.deepcopy(self.editor.transform)
        self.editor.transform.push(Transform(XZ))
        self.build_pedestal(world_data)
        self.editor.transform.push(Transform(UP*2 + XZ)) # start feet
        forward_feet = self.build_feet()
        self.editor.transform.push(Transform(UP*2)) # start torso
        self.build_torso_and_head()
        self.editor.transform.push(Transform(UP*2 + NORTH)) # start first arm
        self.build_arms(forward_feet)
        # reset transform
        self.editor.transform = t


    def build_pedestal(self, world_data: WorldData):
        foundation = GroundExtendingFoundation()
        foundation.build(self.editor, world_data, Rect(size=ivec2(4,4)), -1)

        area = Box(size=ivec3(4,1,4))
        if bool(random.getrandbits(1)):
            placeBox(self.editor, area, Block(self.pedestal))
            self.editor.transform.push(Transform(UP))

        area = Box(size=ivec3(4,2,4))
        placeBox(self.editor, area, Block(self.pedestal))

        if bool(random.getrandbits(1)):
            area = Box(size=ivec3(4,2,4))
            placeCornerPillars(self.editor, area, Block("air"))
            for i in range(4):
                self.editor.placeBlock(ivec3(), Block(self.pedestal_slab))
                self.editor.placeBlock(UP + EAST, Block(self.pedestal_stairs, states={"facing": "east"}))
                self.editor.placeBlock(UP + EAST * 2, Block(self.pedestal_stairs, states={"facing": "west"}))
                self.editor.transform.push(Transform(EAST * 3, 1))

        self.place_signs()

    def place_signs(self):
        name_sign = signBlock(
            f"{self.wood}",
            wall=True,
            facing='east',
            line1="Statue of", line3=self.person.firstname, line4=self.person.surname
        )
        address_sign = signBlock(
            f"{self.wood}",
            wall=True,
            facing='east',
            line1="Born in", line3=self.person.city, line4=f"{self.person.street} {self.person.number}"
        )
        self.editor.placeBlock(UP + EAST*4 + SOUTH, address_sign)
        self.editor.placeBlock(UP + EAST*4 + SOUTH * 2, name_sign)


    def build_feet(self):
        foot1 = bool(random.getrandbits(1))
        self.build_foot(forward=foot1)
        self.editor.transform.push(Transform(SOUTH))
        if foot1:
            self.build_foot(forward=False)
            foot2 = False
        else:
            foot2 = bool(random.getrandbits(1))
            self.build_foot(forward=foot2)
        self.editor.transform.pop(Transform(SOUTH))

        return (foot1, foot2)


    def build_foot(self, forward):
        base = EAST if forward else ivec3()
        self.editor.placeBlock(base, Block(self.primary))
        self.editor.placeBlock(base + UP, Block(self.secondary))


    def build_torso_and_head(self):
        area = Box(size=ivec3(1,3,2))
        placeBox(self.editor, area, Block(self.primary))
        self.editor.transform.push(Transform(UP*3))
        area = Box(size=ivec3(2,2,2))
        placeBox(self.editor, area, Block(self.secondary))
        self.editor.transform.pop(Transform(UP*3))


    def build_arms(self, forward_feet):
        forward = bool(random.getrandbits(1))
        self.build_arm(forward, not forward_feet[0])
        self.editor.transform.push(Transform(SOUTH*3))
        self.build_arm(not forward, not forward_feet[1])


    def build_arm(self, horizontal, is_shield_possible):
        self.editor.placeBlock(ivec3(), Block(self.primary))
        if horizontal:
            self.editor.transform.push(Transform(EAST*2+DOWN))
            structures = [HandheldLantern(), StoneTorch(self.primary), WarBanner(self.wood)]
            structure = random.choice(structures)
            structure.build(self.editor)
            self.editor.transform.pop(Transform(EAST*2+DOWN))

            self.editor.placeBlock(EAST, Block(self.secondary))
            self.editor.placeBlock(EAST * 2, Block(self.secondary))

        else:
            self.editor.transform.push(Transform(3*DOWN+WEST))
            structures = [Hoe(self.primary), Sword(self.primary)]
            if is_shield_possible:
                structures.append(Shield(self.wood))
            structure = random.choice(structures)
            structure.build(self.editor)
            self.editor.transform.pop(Transform(3*DOWN+WEST))

            self.editor.placeBlock(DOWN, Block(self.secondary))
            self.editor.placeBlock(DOWN * 2, Block(self.secondary))
