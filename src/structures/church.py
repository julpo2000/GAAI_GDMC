import copy
import random
from enum import IntEnum
import random
from re import T
from typing import Dict
from glm import ivec2, ivec3
import numpy as np
from agents.plot import Plot
from agents.world import World
from gdpc.block import Block
from gdpc.geometry import placeBox
from gdpc.editor import Editor
from gdpc.vector_tools import UP, XYZ, EAST, WEST, NORTH, XZ, Box, Rect, addY
from gdpc.transform import Transform, rotatedBoxTransform
from mc.legacy_functions import flipXBoxTransform
from mc.worldData import WorldData
from models import church_main, church_floor, church_chairs, church_podium, church_door, church_roof_side_inner_arch, church_roof_top_inner, church_main_arch, church_roof_side_wall, church_main_wall_side, church_main_wall_top, church_roof_top_wall, church_roof_side, church_roof_top_cross, church_roof_top, church_roof_top_arch, church_roof_top_roofing, church_roof_side_arch
from gdpc.lookup import DYE_COLORS
from structures.foundation import SolidFoundation
from structures.furniture.small_objects import ArmourStand
from structures.util import bottomToDoorTransform, get_random_wood_type
from structures.util import fittingRotationCenterTransform
from gdpc.minecraft_tools import signBlock

class Cardinal(IntEnum):
    NORTH = 0
    EAST  = 1
    SOUTH = 2
    WEST  = 3

cardinal_vec = {
    Cardinal.SOUTH : ivec2( 1, 0),
    Cardinal.WEST  : ivec2( 0, 1),
    Cardinal.NORTH : ivec2(-1, 0),
    Cardinal.EAST  : ivec2( 0,-1),
}


class Church:
    has_door = False

    def __init__(self):
        self.pad = 3
        # self.map = np.pad(np.array([
        #     # [0,0,0,0,0,0,0,7,5,7,0,0,0,0,0],
        #     # [8,3,3,3,3,3,3,5,5,5,3,3,3,0,0],
        #     # [5,5,5,5,5,5,5,5,5,5,5,8,5,4,0],
        #     # [6,6,6,10,10,6,6,6,6,6,6,6,6,5,4],
        #     # [6,6,6,10,10,6,6,6,6,6,6,6,6,5,4],
        #     # [5,5,5,5,5,5,5,5,5,5,5,8,5,4,0],
        #     # [8,3,3,3,3,3,3,3,3,3,3,3,3,0,0],
        #     # [0,0,0,0,0,0,0,7,5,7,0,0,0,0,0],
        #     # [14, 11, 14, 3 , 3 , 3 , 3 , 3 , 3 , 3 , 13, 9 , 13, 3 , 3 , 3 , 3 , 3 , 3 , 3 , 3 , 3 , 0 , 0 , 0],
        #     # [11, 17, 11, 5 , 5 , 5 , 5 , 5 , 5 , 5 , 9 , 9 , 9 , 5 , 5 , 5 , 5 , 5 , 5 , 5 , 5 , 5 , 3 , 0 , 0],
        #     # [14, 11, 14, 6 , 6 , 6 , 6 , 6 , 6 , 6 , 9 , 9 , 9 , 6 , 6 , 6 , 6 , 6 , 6 , 6 , 6 , 6 , 5 , 3 , 0],
        #     # [9 , 9 , 9 , 9 , 10, 9 , 9 , 9 , 10, 9 , 9 , 9 , 9 , 9 , 10, 9 , 9 , 9 , 10, 9 , 8 , 7 , 6 , 5 , 3],
        #     # [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 17, 10, 10, 10, 10, 10, 10, 10, 10, 9 , 8 , 6 , 5 , 3],
        #     # [11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 17, 23, 17, 11, 11, 11, 11, 11, 11, 11, 10, 9 , 6 , 5 , 3],
        #     # [10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10, 17, 10, 10, 10, 10, 10, 10, 10, 10, 9 , 8 , 6 , 5 , 3],
        #     # [9 , 9 , 9 , 9 , 10, 9 , 9 , 9 , 10, 9 , 9 , 9 , 9 , 9 , 10, 9 , 9 , 9 , 10, 9 , 8 , 7 , 6 , 5 , 3],
        #     # [14, 11, 14, 6 , 6 , 6 , 6 , 6 , 6 , 6 , 9 , 9 , 9 , 6 , 6 , 6 , 6 , 6 , 6 , 6 , 6 , 6 , 5 , 3 , 0],
        #     # [11, 17, 11, 5 , 5 , 5 , 5 , 5 , 5 , 5 , 9 , 9 , 9 , 5 , 5 , 5 , 5 , 5 , 5 , 5 , 5 , 5 , 3 , 0 , 0],
        #     # [14, 11, 14, 3 , 3 , 3 , 3 , 3 , 3 , 3 , 13, 9 , 13, 3 , 3 , 3 , 3 , 3 , 3 , 3 , 3 , 3 , 0 , 0 , 0],
        # ]), pad_width=self.pad)

        map_array = np.array([
            [5,2,2,3,2,2],
            [3,3,3,3,3,3],
            [5,2,2,3,2,2]])

        # make 2 biggest tower 1 bigger
        if random.getrandbits(1):
            map_array[0, 0] += 1
            map_array[2, 0] += 1

        # add some more meat around the middle
        middle_bigger = random.getrandbits(1)
        if middle_bigger:
            map_array[1, 2] += 1
            map_array[1, 3] += 1
            map_array[0, 2] += 1
            map_array[2, 2] += 1

        # make a tower at other end
        if random.getrandbits(1):
            map_array[1, 5] += 2
            if not middle_bigger:
                map_array[0, 5] += 1
                map_array[2, 5] += 1
            else:
                map_array[2, 4] += 1
                map_array[0, 4] += 1
                map_array[0, 3] -= 1
                map_array[2, 3] -= 1

        self.map = np.pad(map_array, pad_width=self.pad)

        self.map_rect = Rect(size=ivec2(self.map.shape[0], self.map.shape[1]))
        self.model_size = 7
        self.center = int(self.map.shape[0]/2)


    def generate_substitutions(self, world_data):
        self.colors = np.random.choice(list(DYE_COLORS), 2, False)
        self.wood = get_random_wood_type(world_data)
        # TODO fix substitutions post-gdpc update
        # self.substitute = {
        #     "minecraft:stone_bricks": ["stone_bricks", "mossy_stone_bricks", "cracked_stone_bricks", "stone", "andesite"],
        #     "minecraft:stone_brick_stairs": ["stone_brick_stairs", "stone_stairs", "andesite_stairs"],
        #     "minecraft:stone_brick_wall": ["stone_brick_wall", "mossy_stone_brick_wall", "andesite_wall"],
        #     "minecraft:glass": [f"{self.colors[0]}_stained_glass"],
        #     "minecraft:black_stained_glass": [f"{self.colors[1]}_stained_glass"],
        #     "minecraft:spruce_planks": [f"{self.wood}_planks"],
        #     "minecraft:spruce_stairs": [f"{self.wood}_stairs"],
        #     "minecraft:spruce_door": [f"{self.wood}_door"],
        #     "minecraft:spruce_slab": [f"{self.wood}_slab"],
        #     "minecraft:spruce_trapdoor": [f"{self.wood}_trapdoor"],
        #     "minecraft:stripped_spruce_log": [f"stripped_{self.wood}_log"],
        #     "minecraft:lantern": ["lantern", "soul_lantern"],
        # }
        self.substitute = {
            "minecraft:stone_bricks": "stone_bricks",
            "minecraft:stone_brick_stairs": "stone_brick_stairs",
            "minecraft:stone_brick_wall": "stone_brick_wall",
            "minecraft:glass": f"{self.colors[0]}_stained_glass",
            "minecraft:black_stained_glass": f"{self.colors[1]}_stained_glass",
            "minecraft:spruce_planks": f"{self.wood}_planks",
            "minecraft:spruce_stairs": f"{self.wood}_stairs",
            "minecraft:spruce_door": f"{self.wood}_door",
            "minecraft:spruce_slab": [f"{self.wood}_slab"],
            "minecraft:spruce_trapdoor": f"{self.wood}_trapdoor",
            "minecraft:stripped_spruce_log": f"stripped_{self.wood}_log",
            "minecraft:lantern": "lantern",
        }


    def size(self):
        # Arthur NOTE: idk why it's 3 blocks shorter in the Y-axis
        return (ivec2(self.map.shape[0], self.map.shape[1]) - 2*self.pad) * (self.model_size + 1) - 1 - ivec2(0,3)

    def creators_statue(self, loc):
        starting_spot = loc.translation + EAST
        for i in range(len(ArmourStand().playerNames)):
            self.editor.placeBlock(starting_spot+EAST*i, Block("polished_andesite"))
            self.editor.placeBlock(starting_spot+EAST*i + NORTH, signBlock("oak", wall=True, facing="north", line2=ArmourStand().signNames[i]))
            ArmourStand.build(self.editor,starting_spot+EAST*i + UP, rotation=self.editor.transform.rotation, playerName=ArmourStand().playerNames[i])


    def build_floor(self):
        for point in self.map_rect.eroded().inner:
            height = self.get(point)
            if height > 0:
                # always build floor
                church_floor.build(self.editor, Transform(addY(point * self.model_size, -2)), self.substitute)
                air_area = Box(addY(point * self.model_size, 0), XYZ * self.model_size + XYZ + (UP * height * self.model_size))
                placeBox(self.editor, air_area, Block("air"))
                # build chairs everywhere but the front two points
                if point.y < self.map.shape[1] - self.pad - 2 and self.get(point + ivec2(0,1)) != 0:
                    church_chairs.build(self.editor, Transform(addY(point * self.model_size, 0)), self.substitute)
                elif point.y == self.map.shape[1] - self.pad - 1 and point.x == self.center:
                    church_podium.build(self.editor, Transform(addY(point * self.model_size, 0)), self.substitute)
                    self.creators_statue(Transform(addY(point * self.model_size, 0)))


    def build(self, editor: Editor, plot: Plot, world_data):
        self.editor = editor
        self.generate_substitutions(world_data)

        # Build foundation
        # TODO: it could look better at points where hills were removed
        foundation = SolidFoundation(Block(self.substitute["minecraft:stone_bricks"]), always_penetrate=True)
        foundation.build(editor, world_data, plot.rect, plot.height-1)

        # Build church
        transform, size, _ = bottomToDoorTransform(plot.rect, plot.door - plot.rect.offset, plot.height)
        assert size == self.size(), f"The church got assigned a plot of size {size} while it should be {self.size()}"
        transform @= Transform((self.model_size * -self.pad + 1) * XZ)
        self.editor.transform.push(transform)
        t = copy.deepcopy(editor.transform)

        self.build_floor()
        while np.sum(self.map) > 0:
            for point in self.map_rect.eroded().inner:
                neighbor_info = self.get_neighbors(point)
                height = self.get(point)
                if height > 1:
                    self.build_main(point, neighbor_info)
                elif height == 1:
                    self.build_roof(point, neighbor_info)
                elif height == 0:
                    self.build_arches(point, neighbor_info)
            editor.transform.push(Transform(UP * self.model_size))
            self.next_floor()

        editor.transform = t
        editor.transform.pop(transform)


    def build_side_roof_walls(self, point, neighbor_info, neighbor_heights):
        model_area = Box(addY(point * self.model_size, 0), XYZ * self.model_size)
        if neighbor_info[Cardinal.WEST] == 0:
            t = rotatedBoxTransform(model_area, 2)
            if point.x < self.center:
                scaled = flipXBoxTransform(model_area)
                t = t @ scaled
            church_roof_side_wall.build(self.editor, t, self.substitute)
        if neighbor_info[Cardinal.EAST] == 0:
            t = rotatedBoxTransform(model_area, 0)
            if point.x >= self.center:
                scaled = flipXBoxTransform(model_area)
                t = t @ scaled
            church_roof_side_wall.build(self.editor, t, self.substitute)


    def build_roof(self, point: ivec2, neighbor_info: Dict[Cardinal,bool]):
        neighbor_heights = self.get_neighbor_heights(neighbor_info)
        if self.is_side_roof(point):
            self.build_side_roofs(point, neighbor_info)
            self.build_side_roof_walls(point, neighbor_info, neighbor_heights)
        else:
            church_roof_top_cross.build(self.editor, Transform(addY(point * self.model_size, 0)), self.substitute)
            self.build_top_roofs(point, neighbor_info, neighbor_heights)

        # neighbor_heights = self.get_neighbor_heights(neighbor_info)
        # if self.build_top_cross(neighbor_heights, neighbor_info, point):
        #     return

        # if np.count_nonzero(neighbor_heights) == 1:
        #     self.build_side_roofs(point, neighbor_info)
        #     self.build_top_roofs(point, neighbor_info, neighbor_heights)

        # elif np.count_nonzero(neighbor_heights) == 2:
        #     if not self.build_top_roofing(point, neighbor_info):
        #         self.build_side_roofs(point, neighbor_info)

        # elif np.count_nonzero(neighbor_heights) == 3:
        #     if not self.build_side_roofs(point, neighbor_info):
        #         self.build_top_roofs(point, neighbor_info, neighbor_heights)

        # else:
        #     self.build_top_roofing(point, neighbor_heights)

    def get_neighbor_heights(self, neighbor_info):
        neighbor_heights = [neighbor_info[cardinal] for cardinal in Cardinal]
        return neighbor_heights


    def build_top_cross(self, neighbor_heights, neighbor_info, point):
        if neighbor_heights[0] == neighbor_heights[1] == neighbor_heights[2] == neighbor_heights[3]:
            church_roof_top_cross.build(self.editor, Transform(addY(point * self.model_size, 0)), self.substitute)
        if np.sum(neighbor_heights) == 0:
            for cardinal in Cardinal:
                height = neighbor_info[cardinal]
                if (height == 0):
                    t = rotatedBoxTransform(Box(addY(point * self.model_size, 0), XYZ * self.model_size), int(cardinal))
                    church_roof_top_wall.build(self.editor, t, self.substitute)
            return True


    def build_top_roofs(self, point, neighbor_info, neighbor_heights):
        for cardinal in Cardinal:
            if neighbor_info[cardinal] == 0 or self.is_side_roof(point + cardinal_vec[cardinal]):
                t = rotatedBoxTransform(Box(addY(point * self.model_size, 0), XYZ * self.model_size), int(cardinal))
                church_roof_top_wall.build(self.editor, t, self.substitute)
            if neighbor_info[cardinal] > 1:
                t = rotatedBoxTransform(Box(addY(point * self.model_size, 0), XYZ * self.model_size), (3 + int(cardinal)) % 4)
                church_roof_top_inner.build(self.editor, t, self.substitute)


    def build_side_roofs(self, point, neighbor_info, inverse=False):
        model_area = Box(addY(point * self.model_size, 0), XYZ * self.model_size)
        if point.x < self.center:
            t = rotatedBoxTransform(model_area, 0)
            church_roof_side.build(self.editor, t, self.substitute)
        else:
            t = rotatedBoxTransform(model_area, 2)
            church_roof_side.build(self.editor, t, self.substitute)
        # inner arches
        if neighbor_info[Cardinal.EAST] > 1:
            t = rotatedBoxTransform(model_area, 0)
            if point.x >= self.center:
                scaled = flipXBoxTransform(model_area)
                t = t @ scaled
            church_roof_side_inner_arch.build(self.editor, t, self.substitute)
        if neighbor_info[Cardinal.WEST] > 1:
            t = rotatedBoxTransform(model_area, 2)
            if point.x < self.center:
                scaled = flipXBoxTransform(model_area)
                t = t @ scaled
            church_roof_side_inner_arch.build(self.editor, t, self.substitute)


    def build_top_roofing(self, point, neighbor_heights) -> bool:
        if neighbor_heights[0] == neighbor_heights[2] == 0:
            # TODO make one model
            t = rotatedBoxTransform(Box(addY(point * self.model_size, 0), XYZ * self.model_size), 0)
            church_roof_top_wall.build(self.editor, t, self.substitute)
            church_roof_top_cross.build(self.editor, t, self.substitute)
            t = rotatedBoxTransform(Box(addY(point * self.model_size, 0), XYZ * self.model_size), 2)
            church_roof_top_wall.build(self.editor, t, self.substitute)
            return True
        if neighbor_heights[1] == neighbor_heights[3] == 0:
            t = rotatedBoxTransform(Box(addY(point * self.model_size, 0), XYZ * self.model_size), 1)
            church_roof_top_cross.build(self.editor, t, self.substitute)
            church_roof_top_wall.build(self.editor, t, self.substitute)
            t = rotatedBoxTransform(Box(addY(point * self.model_size, 0), XYZ * self.model_size), 3)
            church_roof_top_wall.build(self.editor, t, self.substitute)
            return True
        # elif abs(neighbor_heights[1] - neighbor_heights[3]) == 1:
        #     t = rotatedBoxTransform(Box(addY(point * self.model_size, 0), XYZ * self.model_size), 0)
        #     church_roof_top_cross.build(self.editor, t)
        #     return True
        return False


    def is_side_roof(self, point, go_west = None):
        if self.get(point) != 1:
            return False

        # Center roof with uneven size is a top roof
        if point.x == self.center and self.map.shape[0] % 2 == 1:
            return False

        n = self.get_neighbors(point)

        # special case of even numbered size churches with a side roof as top roof
        for cardinal in [Cardinal.NORTH, Cardinal.SOUTH]:
            n_of_n = self.get_neighbors(point + cardinal_vec[cardinal])[cardinal]
            if n[cardinal] == 1 and n_of_n == 0 and n[(cardinal + 2) % 4] == 0:
                return True
            # if n[(cardinal + 2) % 4] == 0 and n[cardinal] > 1:
            #     return True

        north_or_south = Cardinal.NORTH if point.x >= self.center else Cardinal.SOUTH
        if n[north_or_south] > 1:
            # regular side roofs
            return True
        if n[Cardinal.EAST] == 1 and (go_west is None or go_west is False):
            # side roofs between two towers
            if self.is_side_roof(point + cardinal_vec[Cardinal.EAST], False):
                return True
        if n[Cardinal.WEST] == 1 and (go_west is None or go_west is True):
            # side roofs between two towers
            if self.is_side_roof(point + cardinal_vec[Cardinal.WEST], True):
                return True
            # elif self.is_side_roof(point + cardinal_vec[Cardinal.WEST]):
            #     return True


        return False

        # return abs(n[Cardinal.NORTH] - n[Cardinal.SOUTH]) == 2
        # north_south = abs(n[Cardinal.NORTH] - n[Cardinal.SOUTH]) == 2
        # west_east = abs(n[Cardinal.WEST] - n[Cardinal.EAST]) == 2
        # return north_south or west_east


    def build_arches(self, point: ivec2, neighbor_info):
        model_area = Box(addY(point * self.model_size, 0), XYZ * self.model_size)
        for cardinal in Cardinal:
            height = neighbor_info[cardinal]
            # Main arch
            if height > 1:
                t = rotatedBoxTransform(model_area, (2 + int(cardinal)) % 4)
                church_main_arch.build(self.editor, t, self.substitute)
            elif height == 1:
                # n_n = self.get_neighbor_neighbors(point, cardinal)
                if not self.is_side_roof(point + cardinal_vec[cardinal]):
                    t = rotatedBoxTransform(model_area, (2 + int(cardinal)) % 4)
                    church_roof_top_arch.build(self.editor, t, self.substitute)
                elif cardinal == Cardinal.EAST or cardinal == Cardinal.WEST:
                    t = rotatedBoxTransform(model_area, (3 + int(cardinal)) % 4)
                    if cardinal == Cardinal.WEST:
                        scaled = flipXBoxTransform(model_area)
                        t = t @ scaled
                    if point.x >= self.center:
                        scaled = flipXBoxTransform(model_area)
                        t = t @ scaled
                    church_roof_side_arch.build(self.editor, t, self.substitute)


    def next_floor(self):
        for point in self.map_rect.eroded().inner:
            if self.get(point) > 0:
                self.map[point.x,point.y] -= 1


    def build_main(self, point: ivec2, neighbor_info: Dict[Cardinal,bool]):
        model_area = Box(addY(point * self.model_size, 0), XYZ * self.model_size)
        for cardinal in Cardinal:
            height = neighbor_info[cardinal]
            if height == 0:
                t = rotatedBoxTransform(model_area, int(cardinal))
                if point.y == self.pad and point.x == self.center and cardinal == Cardinal.EAST and not self.has_door:
                    church_door.build(self.editor, t, self.substitute)
                    self.has_door = True
                else:
                    church_main.build(self.editor, t, self.substitute)
            elif height == 1:
                if (cardinal == Cardinal.WEST or cardinal == Cardinal.EAST) and self.is_side_roof(point + cardinal_vec[cardinal]):
                    t = rotatedBoxTransform(model_area, (3 + int(cardinal)) % 4)
                    if point.x < self.center:
                        scaled = flipXBoxTransform(model_area)
                        t = t @ scaled
                    if cardinal == Cardinal.EAST:
                        scaled = flipXBoxTransform(model_area)
                        t = t @ scaled
                    church_main_wall_side.build(self.editor, t, self.substitute)
                else:
                    if self.is_side_roof(point + cardinal_vec[Cardinal.NORTH]) and point.x + cardinal_vec[Cardinal.NORTH].x >= self.center:
                        t = rotatedBoxTransform(model_area, int(cardinal))
                        church_main.build(self.editor, t, self.substitute)
                    elif self.is_side_roof(point + cardinal_vec[Cardinal.SOUTH]) and point.x + cardinal_vec[Cardinal.SOUTH].x < self.center:
                        t = rotatedBoxTransform(model_area, int(cardinal))
                        church_main.build(self.editor, t, self.substitute)
                    elif not self.is_side_roof(point + cardinal_vec[cardinal]):
                        t = rotatedBoxTransform(model_area, (3 + int(cardinal)) % 4)
                        church_main_wall_top.build(self.editor, t, self.substitute)


    def get_neighbors(self, point) -> Dict[Cardinal,int]:
        info = {}
        info[Cardinal.SOUTH] = self.get(point + ivec2(1,0) )
        info[Cardinal.WEST]  = self.get(point + ivec2(0,1) )
        info[Cardinal.NORTH] = self.get(point + ivec2(-1,0))
        info[Cardinal.EAST]  = self.get(point + ivec2(0,-1))
        return info


    def get_neighbor_neighbors(self, point, cardinal):
        return self.get_neighbors(point + cardinal_vec[cardinal])


    def get(self, point: ivec2) -> int:
        return self.map[point.x,point.y]
