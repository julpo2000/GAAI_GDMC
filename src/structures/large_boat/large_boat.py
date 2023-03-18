import random
import copy
from glm import ivec2, ivec3
import numpy as np
from gdpc.vector_tools import NORTH, DOWN, SOUTH, EAST, WEST, UP, XYZ, XZ, Box, Rect, addY, dropY
from gdpc.transform import Transform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox, placeLine
from gdpc.lookup import DYE_COLORS
from mc.legacy_functions import line_to_voxels, placeCornerPillars
from models import ship_main, ship_ladder, ship_bow, ship_stern, ship_sail, ship_cannon, ship_crowsnest
from structures.furniture.random_generators import random_commerce_item_generator, random_container, container_item_format, container_with_items
from structures.furniture.small_objects import Lighting
from structures.large_boat.captains_log import CaptainsLog
from util.range import Range
from structures.container_item.container_item_factory import *
from typing import List
from structures.util import get_random_wood_type

class LargeBoat:
    SIZE = ivec2(11,46)

    def __init__(self, world_data):
        k = random.randint(3,6)
        self.cargo_generators: List[object] = random_commerce_item_generator(k)
        self.cargo_log: dict = {}
        self.world_data = world_data
        self.generate_substitutions()


    def generate_substitutions(self):
        self.color = np.random.choice(list(DYE_COLORS)[1:])
        self.wood = get_random_wood_type(self.world_data)
        self.fence = Block(f"{self.wood}_fence")
        self.substitute = {
            "minecraft:red_wool": [f"{self.color}_wool"],
            "minecraft:oak_planks": [f"{self.wood}_planks"],
            "minecraft:oak_stairs": [f"{self.wood}_stairs"],
            "minecraft:oak_slab": [f"{self.wood}_slab"],
            "minecraft:oak_fence": [f"{self.wood}_fence"],
            "minecraft:oak_trapdoor": [f"{self.wood}_trapdoor"],
            "minecraft:stripped_oak_log": [f"stripped_{self.wood}_log"],
        }


    def build(self, editor: Editor, plot):
        self.plot = plot
        self.editor = editor
        t = copy.deepcopy(editor.transform)

        ship_stern.build(editor, Transform(EAST), self.substitute)
        self.editor.transform.push(Transform(SOUTH * 3))
        for _ in range(3):
            ship_main.build(self.editor, Transform(EAST), self.substitute)
            self.editor.transform.push(Transform(SOUTH))

        sections = random.randint(3,4)
        crow = np.random.randint(sections)

        for i in range(sections):
            sails = self.determine_number_of_sails(sections-1, i)
            self.build_section(length=7, sails=sails, stern=i==0, bow=i==(sections-1), crow=i==crow)

        ship_bow.build(editor, Transform(EAST), self.substitute)
        self.captains_log()
        editor.transform = t

    def determine_number_of_sails(self, sections, i):
        if i == 0 or i == sections:
            if np.random.uniform() < 0.2:
                return 2
            else:
                return 1
        else:
            return 2

    def captains_log(self):
        cl = CaptainsLog(self.cargo_log, self.world_data, self.plot.rect.middle + self.world_data.build_rect.offset)
        book = cl.generate()
        Editor().runCommand(f"give @a written_book{book}")
        # nbt = f"Book:{{id:written_book,Count:1,tag:{book}}}"
        formatted_item = container_item_format("written_book", slot=13, count=1, other_data=f"tag:{book}")
        chest = container_with_items(Block("chest", states={"facing": "north"}), [formatted_item])
        # lectern = Block("lectern", states={"facing": "north"}, data='has_book=true', nbt=nbt)
        self.editor.placeBlock(ivec3(5,5,3), chest)


    def n_neighbours(self, vox: ivec3, voxels):
        count = 0
        for y in range(-1,2):
            for x in range(-1,2):
                for z in range(-1,2):
                    if (x + y + z) % 2 == 1:
                        if (y != 0) and (x != 0 or z != 0):
                            continue
                        neighbour = vox + ivec3(x,y,z)
                        if neighbour in voxels:
                            count += 1
        return count


    def place_rope(self, first, last, n=4, add=UP):
        # for i in range(2):
        #     placeLine(self.editor, first + UP * i, last + UP * i, Block("oak_fence", data="north=true,east=true,south=true,west=true"))
        voxels = line_to_voxels(Range(first, last), width=2)

        for _ in range(2):
            for vox in voxels:
                if self.n_neighbours(vox, voxels) >= n:
                    self.editor.placeBlock(vox, self.fence)
                    self.editor.placeBlock(vox + add, self.fence)
        

    def build_section(self, length, sails, stern, bow, crow):
        self.build_hull(length)

        for j in range(sails):
            ship_sail.build(self.editor, Transform(UP + UP * 10 * j), self.substitute)
            first = UP * 5 + UP * 10 * (j+1) + EAST * 4 + SOUTH
            last = UP * 6 + SOUTH + EAST
            self.place_rope(first, last)
            first += EAST * 2
            last += EAST * 8
            self.place_rope(first, last)
            if (stern):
                first += NORTH + WEST * 2
                last = EAST * 4 + UP * 6 + NORTH * 6
                self.place_rope(first, last)
            if (bow):
                first = ivec3(5,7,2) + UP * 10 * (j+1)
                last = ivec3(5,6,18)
                self.place_rope(first, last, add=SOUTH)
        
        mast_top = Transform(UP * 9 + UP * 10 * (j+1) + EAST * 3 + NORTH)
        if crow:
            ship_crowsnest.build(self.editor, mast_top, self.substitute)
            mast_top.translation += UP * 3

        mast_top.translation += XZ * 2

        self.build_flag(mast_top)
        
        self.editor.transform.push(Transform(SOUTH * length))

    def build_flag(self, mast_top):
        x = random.randint(3,5)
        z = random.randint(1,3)
        y = random.randint(0,2)
        placeLine(self.editor, mast_top.translation, mast_top.translation + UP, self.fence)
        placeLine(self.editor, mast_top.translation + UP * 2, mast_top.translation + UP * 2 + ivec3(x,y,z), Block(f"{self.color}_wool"))


    def build_hull(self, length):
        last_cannon = 0
        for i in range(length):
            last_cannon += 1
            if np.random.uniform() < 0.1:
                ship_ladder.build(self.editor, Transform(SOUTH * i), self.substitute)
            else:
                ship_main.build(self.editor, Transform(SOUTH * i + EAST), self.substitute)
                if last_cannon >= 3 and np.random.uniform() < 0.4:
                    ship_cannon.build(self.editor, Transform(SOUTH * i + UP * 5 + EAST * 7 + NORTH), self.substitute)
                    ship_cannon.build(self.editor, Transform(SOUTH * i + UP * 5 + EAST * 3 + SOUTH, 2), self.substitute)
                    last_cannon = 0
                if np.random.uniform() < 0.6:
                    self.random_cargo(ivec3(3,1,i))
                if np.random.uniform() < 0.6:
                    self.random_cargo(ivec3(7,1,i))

    def random_cargo(self, loc) -> Block:
        generator = random.choices(self.cargo_generators)[0]
        self.add_to_cargo_log(generator)
        barrel = random_container(generator, "barrel")
        barrel.facing = "up"
        self.editor.placeBlock(loc, barrel)

    def add_to_cargo_log(self, generator):
        if generator in self.cargo_log:
            self.cargo_log[generator] += 1
        else:
            self.cargo_log[generator] = 1 
