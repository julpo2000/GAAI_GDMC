import copy
from math import ceil
import random

import numpy as np
from glm import ivec2, ivec3
from gdpc.lookup import COLORS

from mc.vectorUtil import DOWN, UP, Rect, Transform
from mc.block import Block
from mc.interface import Interface
from mc.geometry import placeArea
from mc.worldData import WorldData

from structures.cell_house.cell_house_model import CellHouseModel, CellParams
from structures.cell_house.cell_kernels import Cell
from structures.foundation import SolidFoundation
from structures.util import get_random_wood_type


class CellHouse:
    def build(self, itf: Interface, rect: Rect, world_data: WorldData):
        self.create_block_dict(get_random_wood_type(world_data))

        t = copy.deepcopy(itf.transform)
        itf.transform.push(Transform(DOWN))

        floor_rect = rect.eroded(1) # The roof overhangs 1 block

        # Clear 10 blocks above with air
        # The 10 is a magic number, and we probably clear more air than needed. It would be better
        # if the sections themselves did this.
        placeArea(itf, floor_rect.toArea(1, 10), Block("air"))

        # Build foundation
        foundation = SolidFoundation(self.block_dict[1])
        foundation.build(itf, world_data, floor_rect, -1)

        # Build house
        plot_size = rect.size
        p = CellParams()
        p.upscaling = random.randint(4,5)
        house = CellHouseModel(plot_size, params=p)
        floor1_foundation, floor1, floor2_foundation, floor2, floor3 = house.build()
        self.build_floor(itf, floor1_foundation, floor1, 5, is_ground_level=True)
        self.build_floor(itf, floor2_foundation, floor2, 4)
        self.build_floor(itf, floor2_foundation, floor3, 4, roof=True)

        itf.transform = t


    def build_floor(self, itf, foundation: np.ndarray, walls: np.ndarray, height, roof=False, is_ground_level=False):
        if(is_ground_level):
            self.build_section(itf, foundation, 1)
        itf.transform.push(Transform(UP))
        self.build_section(itf, walls, height)
        if not roof:
            itf.transform.push(Transform(UP * (height-1)))
            self.build_section(itf, foundation, 1, pillars=True)

    def create_block_dict(self, wood: str):
        color = random.choice(COLORS[1:])
        self.block_dict = {
            1 : Block(["stone_bricks", "cobblestone", "stone", "andesite", "polished_andesite"]),
            # 0 : Block(["air"]),
            4 : Block("glass"),
            5 : Block(f"{wood}_door"),
            6 : Block(f"{wood}_slab", otherData="type=bottom"),
            7 : Block(f"stone_brick_slab", otherData="type=top"),
            10 : Block(f"{wood}_planks"),
            12 : Block(f"{wood}_log"),
            14 : Block([f"{color}_wool"]),
            16 : Block(f"{wood}_fence"),
        }


    def build_section(self, itf, map: np.ndarray, height, pillars=False):
        rect = Rect(size=ivec2(map.shape[0], map.shape[1]))
        for point in rect.inner:
            block_int = map[point.x,point.y]

            if block_int == 0 or block_int == 11 or block_int == 13 or block_int == 15:
                continue

            block = self.block_dict[block_int]
            for y in range(height):
                itf.placeBlock(ivec3(point.x,y,point.y), Block("air"))

            if block_int == 4:
                stone = self.block_dict[1]
                for y in range(height):
                    itf.placeBlock(ivec3(point.x,y,point.y), stone)
                for y in range(1,height-2):
                    itf.placeBlock(ivec3(point.x,y,point.y), block)
            elif block_int == 5:
                stone = self.block_dict[1]
                for y in range(height):
                    itf.placeBlock(ivec3(point.x,y,point.y), stone)
                block.otherData = "half=lower"
                itf.placeBlock(ivec3(point.x,0,point.y), block)
                block.otherData = "half=upper"
                itf.placeBlock(ivec3(point.x,1,point.y), block)
            elif block_int == 7:
                itf.placeBlock(ivec3(point.x,-1,point.y), block)
            elif block_int == Cell.WOOL:
                self.place_wool(itf, height, point)
                itf.placeBlock(ivec3(point.x,-1,point.y), self.block_dict[Cell.WALL])
            elif block_int == Cell.WOOL_PILLAR:
                itf.placeBlock(ivec3(point.x,-1,point.y), self.block_dict[Cell.WALL])
                self.place_wool(itf, height, point)

                for y in range(height - 2):
                    itf.placeBlock(ivec3(point.x,y,point.y), block)
            else:
                y_max = 1 if block_int == 6 or block_int == 10 else height
                for y in range(y_max):
                    itf.placeBlock(ivec3(point.x,y,point.y), block)

    def place_wool(self, itf, height, point):
        if (point.x + point.y) % 2 == 0:
            itf.placeBlock(ivec3(point.x,height-2,point.y), self.block_dict[Cell.WOOL])
        else:
            itf.placeBlock(ivec3(point.x,height-2,point.y), Block("white_wool"))
