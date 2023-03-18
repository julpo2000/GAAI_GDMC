import copy
import random

import numpy as np
from glm import ivec2, ivec3
from gdpc.lookup import DYE_COLORS

from gdpc.vector_tools import UP, Box, Rect, rotateSize2D
from gdpc.transform import Transform, rotatedBoxTransform
from gdpc.block import Block
from gdpc.editor import Editor
from gdpc.geometry import placeBox
from mc.worldData import WorldData

from agents.plot import Plot, Road
from agents.world import World
from structures.markethouse.house_sign import get_house_sign


from structures.markethouse.markethouse_model import MarkethouseModel, MarkethouseParams
from structures.foundation import SolidFoundation
from structures.furniture.interior import Interior
from structures.furniture.shelf import Shelf
from structures.furniture.workbench import Workbench
from structures.util import bottomToDoorTransform, get_random_wood_type, rotationTransform
from structures.furniture.random_generators import random_chest, random_commerce_item_generator


class MarketHouse:
    def __init__(self, world: World):
        self.world = world

    def build(self, editor: Editor, world_data: WorldData, plot: Plot):
        # TODO: This building sometimes exeeds its plot by 1 block and I don't know why
        #placeBox(editor, plot.rect.toBox(80, 1), Block("purple_wool"))

        self.world_data = world_data
        self.wood = get_random_wood_type(self.world_data)
        self.create_block_dict(self.wood)
        self.generator = random_commerce_item_generator()
        self.editor = editor
        self.plot = plot
        self.house_number_sign()

        ADDITIONAL_ROTATION = 1
        t1, size, _ = bottomToDoorTransform(plot.rect, plot.door - plot.rect.offset, plot.height - 1)
        t2, size    = rotationTransform(Rect(size=size), ADDITIONAL_ROTATION)
        transform = t1 @ t2 @ Transform(ivec3(-1,0,-1))

        t = copy.deepcopy(editor.transform)
        editor.transform.push(transform)

        rect = Rect(size=size)

        floor_rect = rect.eroded(1) # The roof overhangs 1 block # yeah, but the array is padded with zeroes... # Well yeah, but this is only used for the air and the foundation, which do in fact need it.
        # I don't understand why
        floor_rect.offset += ivec2(1,1)
        floor_rect.size   += ivec2(-1,0)

        # Clear 10 blocks above with air
        # The 10 is a magic number, and we probably clear more air than needed. It would be better
        # if the sections themselves did this.
        air_floor_rect = copy.deepcopy(floor_rect)
        air_floor_rect.offset += ivec2(-1,0)
        air_floor_rect.size   += ivec2( 1,0)
        placeBox(editor, air_floor_rect.toBox(1, 10), Block("air"))

        # Build foundation
        foundation = SolidFoundation(self.block_dict[1])
        foundation.build(editor, self.world_data, floor_rect, -1)

        # Build house
        plot_size = rect.size
        p = MarkethouseParams()
        p.upscaling = random.randint(5,6)
        house = MarkethouseModel(plot_size, params=p)
        floor1_foundation, floor1, floor2_foundation, floor2, floor3 = house.build()
        self.build_floor(editor, floor1_foundation, floor1, 5, is_ground_level=True)
        self.build_floor(editor, floor2_foundation, floor2, 4)
        self.build_floor(editor, floor2_foundation, floor3, 4, roof=True)

        editor.transform = t

    def house_number_sign(self):
        road: Road = self.world.roads[self.plot.road_id - 1]
        self.sign = get_house_sign(road, self.plot, self.world_data, self.wood)
        self.sign.states={"facing": "west"}

    def trim_map(self, map):
        for i in range(4):
            while True:
                x = 0
                if np.sum(map[x]) == 0:
                    map = map[1:]
                else:
                    break
            map = np.rot90(map)
        return map

    def determine_offset(self, map):
        first_x = map.shape[0]
        first_y = map.shape[1]
        for x in range(map.shape[0]):
                for y in range(map.shape[1]):
                    if map[x,y] == 1:
                        if x < first_x:
                            first_x = x
                        if y < first_y:
                            first_y = y
        return ivec3(first_x,0,first_y)

    def build_interior(self, foundation: np.ndarray, height):
        foundation = copy.deepcopy(foundation)
        offset = self.determine_offset(foundation) - ivec3(1,0,1)
        foundation = self.trim_map(foundation)
        wood = get_random_wood_type(self.world_data)
        area_size = ivec3(foundation.shape[0], height, foundation.shape[1])
        area = Box(offset, area_size)
        dummies = []
        for x in range(foundation.shape[0]):
            for y in range(foundation.shape[1]):
                if foundation[x,y] != 1:
                    dummies.append(Rect(ivec2(x,y), ivec2(1,1)))
        interior = Interior(area, used_furniture=[Shelf(wood, self.generator), Workbench(wood, self.generator)], dummy_furniture=dummies)
        interior.build(self.editor, area)

    def build_floor(self, editor, foundation: np.ndarray, walls: np.ndarray, height, roof=False, is_ground_level=False):
        if(is_ground_level):
            self.build_section(editor, foundation, 1)
        editor.transform.push(Transform(UP))
        self.build_section(editor, walls, height)
        if not roof:
            self.build_interior(foundation, height)
            editor.transform.push(Transform(UP * (height-1)))
            self.build_section(editor, foundation, 1, pillars=True)

    def create_block_dict(self, wood: str):
        color = random.choice(list(DYE_COLORS)[1:])
        self.block_dict = {
            1 : [Block(name) for name in ["stone_bricks", "cobblestone", "stone", "andesite", "polished_andesite"]],
            # 0 : Block(["air"]),
            4 : Block("glass"),
            5 : Block(f"{wood}_door", states={"facing": "east"}),
            6 : Block(f"{wood}_slab", states={"type": "bottom"}),
            7 : Block(f"stone_brick_slab", states={"type": "top"}),
            10 : Block(f"{wood}_planks"),
            12 : Block(f"{wood}_log"),
            14 : Block([f"{color}_wool"]),
            16 : Block(f"{wood}_fence"),
        }


    def build_section(self, editor, map: np.ndarray, height, pillars=False):
        rect = Rect(size=ivec2(map.shape[0], map.shape[1]))
        for point in rect.inner:
            block_int = map[point.x,point.y]

            if block_int == 0 or block_int == 11 or block_int == 13 or block_int == 15:
                continue

            block = self.block_dict[block_int]
            for y in range(height):
                editor.placeBlock(ivec3(point.x,y,point.y), Block("air"))

            if block_int == 4:
                stone = self.block_dict[1]
                for y in range(height):
                    editor.placeBlock(ivec3(point.x,y,point.y), stone)
                for y in range(1,height-2):
                    editor.placeBlock(ivec3(point.x,y,point.y), block)
            elif block_int == 5:
                stone = self.block_dict[1]
                for y in range(height):
                    editor.placeBlock(ivec3(point.x,y,point.y), stone)
                block.otherData = "half=lower"
                editor.placeBlock(ivec3(point.x,0,point.y), block)
                block.otherData = "half=upper"
                editor.placeBlock(ivec3(point.x,1,point.y), block)
                # clear area in front of door
                editor.placeBlock(ivec3(point.x-1,0,point.y), Block("air"))
                # build door sign
                editor.placeBlock(ivec3(point.x-1,2,point.y), self.sign)


            elif block_int == 7:
                editor.placeBlock(ivec3(point.x,-1,point.y), block)
            elif block_int == 14:
                self.place_wool(editor, height, point)
                editor.placeBlock(ivec3(point.x,-1,point.y), self.block_dict[1])
                if np.random.uniform() < 0.05:
                    dir = random.choice(["north","east","south","west"])
                    chest = random_chest(self.generator)
                    chest.facing = dir
                    editor.placeBlock(ivec3(point.x,0,point.y), chest)
            elif block_int == 16:
                editor.placeBlock(ivec3(point.x,-1,point.y), self.block_dict[1])
                self.place_wool(editor, height, point)

                for y in range(height - 2):
                    editor.placeBlock(ivec3(point.x,y,point.y), block)
            else:
                y_max = 1 if block_int == 6 or block_int == 10 else height
                for y in range(y_max):
                    editor.placeBlock(ivec3(point.x,y,point.y), block)

            # randomly build lights if it is the foundation
            if height == 1 and block_int == 1:
                if np.random.uniform() < 0.05:
                    editor.placeBlock(ivec3(point.x,0,point.y), Block("glowstone"))

    def place_wool(self, editor, height, point):
        if (point.x + point.y) % 2 == 0:
            editor.placeBlock(ivec3(point.x,height-2,point.y), self.block_dict[14])
        else:
            editor.placeBlock(ivec3(point.x,height-2,point.y), Block("white_wool"))
