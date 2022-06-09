import copy
import random
import numpy as np
from glm import ivec2, ivec3

from mc.nbt_util import sign_nbt
from mc.vectorUtil import BACK, DOWN, FORWARD, LEFT, RIGHT, UP, XZ, Area, Rect, Transform
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeCornerPillars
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


    def build(self, itf: Interface, world_data: WorldData):
        self.itf = itf
        t = copy.deepcopy(self.itf.transform)
        self.itf.transform.push(Transform(XZ))
        self.build_pedestal(world_data)
        self.itf.transform.push(Transform(UP*2 + XZ)) # start feet
        forward_feet = self.build_feet()
        self.itf.transform.push(Transform(UP*2)) # start torso
        self.build_torso_and_head()
        self.itf.transform.push(Transform(UP*2 + BACK)) # start first arm
        self.build_arms(forward_feet)
        # reset transform
        self.itf.transform = t


    def build_pedestal(self, world_data: WorldData):
        foundation = GroundExtendingFoundation()
        foundation.build(self.itf, world_data, Rect(size=ivec2(4,4)), -1)

        area = Area(size=ivec3(4,1,4))
        if bool(random.getrandbits(1)):
            placeArea(self.itf, area, Block(self.pedestal))
            self.itf.transform.push(Transform(UP))

        area = Area(size=ivec3(4,2,4))
        placeArea(self.itf, area, Block(self.pedestal))

        if bool(random.getrandbits(1)):
            area = Area(size=ivec3(4,2,4))
            placeCornerPillars(self.itf, area, Block("air"))
            for i in range(4):
                self.itf.placeBlock(ivec3(), Block(self.pedestal_slab))
                self.itf.placeBlock(UP + LEFT, Block(self.pedestal_stairs, facing="east"))
                self.itf.placeBlock(UP + LEFT * 2, Block(self.pedestal_stairs, facing="west"))
                self.itf.transform.push(Transform(LEFT * 3, 1))

        self.place_signs()

    def place_signs(self):
        name_sign = Block(
            f"{self.wood}_wall_sign",
            facing='east',
            nbt = sign_nbt(line1="Statue of", line3=self.person.firstname, line4=self.person.surname)
        )
        address_sign = Block(
            f"{self.wood}_wall_sign",
            facing='east',
            nbt = sign_nbt(line1="Born in", line3=self.person.city, line4=f"{self.person.street} {self.person.number}")
        )
        self.itf.placeBlock(UP + LEFT*4 + FORWARD, address_sign)
        self.itf.placeBlock(UP + LEFT*4 + FORWARD * 2, name_sign)


    def build_feet(self):
        foot1 = bool(random.getrandbits(1))
        self.build_foot(forward=foot1)
        self.itf.transform.push(Transform(FORWARD))
        if foot1:
            self.build_foot(forward=False)
            foot2 = False
        else:
            foot2 = bool(random.getrandbits(1))
            self.build_foot(forward=foot2)
        self.itf.transform.pop(Transform(FORWARD))

        return (foot1, foot2)


    def build_foot(self, forward):
        base = LEFT if forward else ivec3()
        self.itf.placeBlock(base, Block(self.primary))
        self.itf.placeBlock(base + UP, Block(self.secondary))


    def build_torso_and_head(self):
        area = Area(size=ivec3(1,3,2))
        placeArea(self.itf, area, Block(self.primary))
        self.itf.transform.push(Transform(UP*3))
        area = Area(size=ivec3(2,2,2))
        placeArea(self.itf, area, Block(self.secondary))
        self.itf.transform.pop(Transform(UP*3))


    def build_arms(self, forward_feet):
        forward = bool(random.getrandbits(1))
        self.build_arm(forward, not forward_feet[0])
        self.itf.transform.push(Transform(FORWARD*3))
        self.build_arm(not forward, not forward_feet[1])


    def build_arm(self, horizontal, is_shield_possible):
        self.itf.placeBlock(ivec3(), Block(self.primary))
        if horizontal:
            self.itf.transform.push(Transform(LEFT*2+DOWN))
            structures = [HandheldLantern(), StoneTorch(self.primary), WarBanner(self.wood)]
            structure = random.choice(structures)
            structure.build(self.itf)
            self.itf.transform.pop(Transform(LEFT*2+DOWN))

            self.itf.placeBlock(LEFT, Block(self.secondary))
            self.itf.placeBlock(LEFT * 2, Block(self.secondary))

        else:
            self.itf.transform.push(Transform(3*DOWN+RIGHT))
            structures = [Hoe(self.primary), Sword(self.primary)]
            if is_shield_possible:
                structures.append(Shield(self.wood))
            structure = random.choice(structures)
            structure.build(self.itf)
            self.itf.transform.pop(Transform(3*DOWN+RIGHT))

            self.itf.placeBlock(DOWN, Block(self.secondary))
            self.itf.placeBlock(DOWN * 2, Block(self.secondary))
