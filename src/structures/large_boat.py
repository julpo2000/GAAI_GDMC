import random
import copy
from glm import ivec2, ivec3
import numpy as np
from mc.vectorUtil import BACK, DOWN, FORWARD, LEFT, RIGHT, UP, XYZ, XZ, Area, Rect, Transform, addY, line_to_voxels
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea, placeCornerPillars, placeLine
from gdpc.lookup import COLORS
from models import ship_main, ship_ladder, ship_bow, ship_stern, ship_sail, ship_cannon, ship_crowsnest
from structures.furniture.random_generators import random_commerce_item_generator, random_container
from structures.furniture.small_objects import Lighting
from util.range import Range
from structures.container_item.container_item_factory import *
from typing import List

class LargeBoat:

    def __init__(self, wood):
        self.wood = wood
        k = random.randint(2,4)
        self.cargo_generators: List[object] = random_commerce_item_generator(k)
        self.cargo_log: dict = {}


    def build(self, itf: Interface):
        self.itf = itf
        t = copy.deepcopy(itf.transform)

        self.itf.transform.push(Transform(DOWN))
        ship_stern.build(itf, Transform(LEFT))
        self.itf.transform.push(Transform(FORWARD * 3))
        for _ in range(3):
            ship_main.build(self.itf, Transform(LEFT))
            self.itf.transform.push(Transform(FORWARD))

        for i in range(3):
            self.build_section(length=7, sails=2, stern=i==0, bow=i==2, crow=i==2)
        ship_bow.build(itf, Transform(LEFT))
        itf.transform = t
        print(self.cargo_log)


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
        #     placeLine(self.itf, first + UP * i, last + UP * i, Block("oak_fence", otherData="north=true,east=true,south=true,west=true"))
        voxels = line_to_voxels(Range(first, last), width=2)

        for _ in range(2):
            for vox in voxels:
                if self.n_neighbours(vox, voxels) >= n:
                    self.itf.placeBlock(vox, Block("oak_fence"))
                    self.itf.placeBlock(vox + add, Block("oak_fence"))
        

    def build_section(self, length, sails, stern, bow, crow):
        self.build_hull(length)

        for j in range(sails):
            ship_sail.build(self.itf, Transform(UP + UP * 10 * j))
            first = UP * 5 + UP * 10 * (j+1) + LEFT * 4 + FORWARD
            last = UP * 6 + FORWARD + LEFT
            self.place_rope(first, last)
            first += LEFT * 2
            last += LEFT * 8
            self.place_rope(first, last)
            if (stern):
                first += BACK + RIGHT * 2
                last = LEFT * 4 + UP * 6 + BACK * 6
                self.place_rope(first, last)
            elif (bow):
                first = ivec3(5,7,2) + UP * 10 * (j+1)
                last = ivec3(5,6,18)
                self.place_rope(first, last, add=FORWARD)
        
        mast_top = Transform(UP * 9 + UP * 10 * (j+1) + LEFT * 3 + BACK)
        if crow:
            ship_crowsnest.build(self.itf, mast_top)
            mast_top.translation += UP * 3

        mast_top.translation += XZ * 2

        self.build_flag(mast_top)
        
        self.itf.transform.push(Transform(FORWARD * length))

    def build_flag(self, mast_top):
        x = random.randint(3,5)
        z = random.randint(1,3)
        y = random.randint(0,2)
        placeLine(self.itf, mast_top.translation, mast_top.translation + UP, Block("oak_fence"))
        placeLine(self.itf, mast_top.translation + UP * 2, mast_top.translation + UP * 2 + ivec3(x,y,z), Block("red_wool"))


    def build_hull(self, length):
        last_cannon = 0
        for i in range(length):
            last_cannon += 1
            if np.random.uniform() < 0.1:
                ship_ladder.build(self.itf, Transform(FORWARD * i))
            else:
                ship_main.build(self.itf, Transform(FORWARD * i + LEFT))
                if last_cannon >= 3 and np.random.uniform() < 0.4:
                    ship_cannon.build(self.itf, Transform(FORWARD * i + UP * 5 + LEFT * 7 + BACK))
                    ship_cannon.build(self.itf, Transform(FORWARD * i + UP * 5 + LEFT * 3 + FORWARD, 2))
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
        self.itf.placeBlock(loc, barrel)

    def add_to_cargo_log(self, generator):
        if generator in self.cargo_log:
            self.cargo_log[generator] += 1
        else:
            self.cargo_log[generator] = 1 
