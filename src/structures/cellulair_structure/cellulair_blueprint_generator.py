import math
import random
import time
from copy import copy
from dataclasses import dataclass, field
from operator import itemgetter
from typing import Dict, List, Union
from glm import ivec2, ivec3
import numpy as np
from scipy import ndimage
from scipy.ndimage import label

from agents.plot import Plot
from agents.world import World
from gdpc.model import Model
from gdpc.vector_tools import Rect, addY, distance, Box, l1Distance, perpendicular, dropY
from mc.legacy_functions import line_to_pixels, set_rect, to_axis_vector, get_ivec2_neighbors
import matplotlib.pyplot as plt
from skimage.segmentation import flood_fill

from mc.worldData import WorldData
from structures.cellulair_structure.cell_models import floor1, plain_wall, windowed_wall, striped_wall, \
    vertical_striped_wall, cross_pattern_wall, door_wall, vertical_striped_window_wall, \
    vertical_striped_ladder_wall_bottom, vertical_striped_ladder_wall_top, vertical_striped_ladder_wall_middle, \
    ladder_wall_bottom, indoor_wall1, indoor_door_wall, indoor_wall2

# generates maps to be used by the CellStackGenerator
from structures.cellulair_structure.cellulair_stack_generator import Cardinal
from structures.cellulair_structure.room_generator import RoomType, seperate_floor_into_rooms
from structures.furniture.bed import Bed
from structures.furniture.interior import Interior
from structures.furniture.interior2 import FurnitureGenerator
from structures.furniture.shelf import Shelf
from structures.furniture.small_furnitures import Lamp, PlantPot, HangingLantern, SmallTable, SmallBed, WorkbenchSmall, \
    SmallCorridorTable
from structures.furniture.workbench import Workbench
from structures.markethouse.house_sign import get_house_sign
from structures.util import get_random_wood_type
from util.range import Range


class CellBlueprintGenerator:
    def __init__(self, height_array, plot, world_data: WorldData, world: World):
        self.height_map = np.pad(height_array, pad_width=1)
        self.world_data = world_data

        self.x_size = self.height_map.shape[0]
        self.z_size = self.height_map.shape[1]

        self.substitutions1, self.substitutions2, self.wood_types = self._get_substitutions()

        self.height_rect = Rect(size=ivec2(self.x_size, self.z_size))
        self.cell_width = 5
        self.cell_height = 4
        self.max_height = np.amax(height_array)

        self.blueprint = np.array([[[BlueprintCell() for z in range(self.z_size)] for y in range(self.max_height)] for x in range(self.x_size)])
        self._set_substitutions()
        self.ladder_locations = []
        self.door_locations = []
        self.rooms = []
        self.porch = []

        self._generate_outside_walls()
        self.clean_floor_layout = self._generate_floor_layout()
        self._make_floors_reachable()
        self._generate_floors()

        self._place_doors(plot, world)

        self._make_rooms()
        # self._plot_full_layout()
        self.interior = self._generate_furniture()

    def make_blueprint(self):
        return self.blueprint, self.height_map, self.interior, self.porch

    def _make_rooms(self):
        simple_layout = self._generate_simple_layout()
        self.rooms = []
        for y in range(len(simple_layout)):
            rooms = seperate_floor_into_rooms(simple_layout[y])
            self.rooms.append(rooms)
            for room in rooms:
                for cell in room.cells:
                    for i, point in enumerate(get_ivec2_neighbors(cell)):
                        if point not in room.cells:
                            if self.blueprint[cell.x, y, cell.y].walls[i] is None:
                                self.blueprint[cell.x, y, cell.y].walls[i] = indoor_wall2

                for door in room.door_locations:
                    loc = door[0]
                    i = door[1]
                    self.blueprint[loc.x, y, loc.y].walls[i] = indoor_door_wall
                    self.door_locations.append(addY(self._point_to_floor_plan_coord(loc, i), y))

    # def _plot_full_layout(self):
    #     layout = self._generate_full_layout()
    #
    #     fig, axs = plt.subplots(len(layout))
    #     for i, floor in enumerate(layout):
    #         axs[i].imshow(floor)
    #         axs[i].set_title("floor: " + str(i))
    #
    #     plt.show()

    def _generate_simple_layout(self):
        simple_floor_layout = []
        height_map = copy(self.height_map)
        for floor in range(self.max_height):
            floor_map = np.zeros((height_map.shape[0], height_map.shape[1]))
            for point in self.height_rect.inner:
                if height_map[point.x, point.y] == 0:
                    continue
                blueprint: BlueprintCell = self.blueprint[point.x, floor, point.y]
                set_to = 1 if blueprint.reachable else 0
                floor_map[point.x, point.y] = set_to

            for point in self.height_rect.inner:
                if height_map[point.x, point.y] > 0:
                    height_map[point.x, point.y] -= 1

            simple_floor_layout.append(floor_map)

        for ladder in self.ladder_locations:
            location = self._floor_plan_coord_to_point(ivec2(ladder.x, ladder.z))
            simple_floor_layout[ladder.y][location.x, location.y] = 2

        for door in self.door_locations:
            location = self._floor_plan_coord_to_point(ivec2(door.x, door.z))
            simple_floor_layout[door.y][location.x, location.y] = 2

        return simple_floor_layout

    def _generate_full_layout(self):
        floor_layout = []
        height_map = copy(self.height_map)
        for floor in range(self.max_height):
            floor_map = np.zeros((height_map.shape[0]*(self.cell_width - 1) + 1, height_map.shape[1]*(self.cell_width - 1) + 1))

            for point in self.height_rect.inner:
                if height_map[point.x, point.y] == 0:
                    continue
                blueprint: BlueprintCell = self.blueprint[point.x, floor, point.y]
                set_to = 3 if blueprint.reachable else 2

                x = point.x*(self.cell_width - 1)
                y = point.y*(self.cell_width - 1)
                floor_map[x + 1:x + self.cell_width - 1, y + 1:y + self.cell_width - 1] = set_to

                # add spaces were there are no walls since rooms are connected
                if height_map[point.x - 1, point.y] > 0:
                    floor_map[(point.x - 1)*(self.cell_width - 1) + 1:x + self.cell_width - 1, y + 1:y + self.cell_width - 1] = set_to
                    if height_map[point.x - 1, point.y - 1] > 0 and height_map[point.x, point.y - 1] > 0:
                        floor_map[x, y] = set_to
                if height_map[point.x, point.y - 1] > 0:
                    floor_map[x + 1:x + self.cell_width - 1, (point.y - 1)*(self.cell_width - 1) + 1:y + self.cell_width - 1] = set_to

            for point in self.height_rect.inner:
                if height_map[point.x, point.y] == 0:
                    continue
                blueprint: BlueprintCell = self.blueprint[point.x, floor, point.y]
                x = point.x*(self.cell_width - 1)
                y = point.y*(self.cell_width - 1)
                for i in range(4):
                    if blueprint.walls[i] is not None:
                        if i == 0:
                            floor_map[x:x + 1, y:y + self.cell_width] = 1
                        if i == 2:
                            floor_map[x + self.cell_width - 1:x + self.cell_width, y:y + self.cell_width] = 1

                        if i == 1:
                            floor_map[x:x + self.cell_width, y:y + 1] = 1

                        if i == 3:
                            floor_map[x:x + self.cell_width, y + self.cell_width - 1:y + self.cell_width] = 1

            for point in self.height_rect.inner:
                if height_map[point.x, point.y] > 0:
                    height_map[point.x, point.y] -= 1

            floor_layout.append(floor_map)

        for ladder in self.ladder_locations:
            floor_layout[ladder.y][ladder.x, ladder.z] = 5

        for door in self.door_locations:
            floor_layout[door.y][door.x, door.z] = 4

        return floor_layout

    def _get_substitutions(self):
        wood_types = self.world_data.wood_types
        if len(wood_types) < 2:
            if "oak" not in wood_types:
                wood_types.append("oak")

        if len(wood_types) < 2:
            if "spruce" not in wood_types:
                wood_types.append("spruce")

        materials = random.sample(wood_types, 2)
        primary = materials[0]
        secondary = materials[1]
        return {"minecraft:oak_planks": primary + "_planks", "minecraft:spruce_planks": secondary + "_planks",
                "minecraft:birch_planks": secondary + "_planks", "minecraft:oak_log": primary + "_log",
                "minecraft:oak_stairs": secondary + "_stairs"},\
               {"minecraft:oak_planks": secondary + "_planks", "minecraft:spruce_planks": primary + "_planks",
                "minecraft:birch_planks": primary + "_planks", "minecraft:oak_log": secondary + "_log",
                "minecraft:oak_stairs": primary + "_stairs"}, wood_types

    def _set_substitutions(self):
        shape = self.blueprint.shape
        for y in range(shape[1]):
            if y % 2 == 1:
                substitutions = self.substitutions1
            else:
                substitutions = self.substitutions2
            for x in range(shape[0]):
                for z in range(shape[2]):
                    blueprint_cell: BlueprintCell = self.blueprint[x, y, z]
                    blueprint_cell.roof_substitution = self.substitutions2
                    blueprint_cell.floor_substitution = substitutions
                    for i in range(4):
                        blueprint_cell.wall_substitution[i] = self.substitutions1

    def _place_doors(self, plot: Plot, world):
        # places doors in each self standing structure, probably only 1 structure per plot
        # each door gets placed as close a possible to the Plot.door position
        x_left_over = (plot.rect.size.x - 3) % 4
        z_left_over = (plot.rect.size.y - 3) % 4
        local_door_coords = plot.door - plot.rect.offset + ivec2(self.cell_width - 1, self.cell_width - 1) - ivec2(x_left_over // 2, z_left_over // 2)
        structure_map = np.clip(copy(self.height_map), 0, 1)
        feature_array, num_features = label(structure_map)

        for i in range(1, num_features + 1):
            closest_dist = math.inf
            closest_point = None
            for point in self.height_rect.inner:
                if feature_array[point.x, point.y] != i:
                    continue
                if self.height_map[point.x, point.y] == 0:
                    continue
                neighbors = self._get_neighbors_height(point)
                for k in range(4):
                    if neighbors[k] == 0:
                        wall_model = self.blueprint[point.x, 0, point.y].walls[k]
                        if wall_model not in [vertical_striped_ladder_wall_bottom, ladder_wall_bottom]:
                            location = self._point_to_floor_plan_coord(point, k)
                            dist = distance(local_door_coords, location)
                            if dist < closest_dist:
                                closest_dist = dist
                                closest_point = (point, k)

            if closest_point is not None:
                point = closest_point[0]
                k = closest_point[1]
                self.blueprint[point.x, 0, point.y].walls[k] = door_wall
                self.door_locations.append(addY(self._point_to_floor_plan_coord(point, k), 0))

                rotation_offset = ivec2(0, 0)
                if k == 0:
                    rotation_offset = ivec2(-3, 0)
                elif k == 1:
                    rotation_offset = ivec2(0, -3)
                elif k == 2:
                    rotation_offset = ivec2(3, 0)
                elif k == 3:
                    rotation_offset = ivec2(0, 3)

                offset = self._point_to_floor_plan_coord(point, k) + rotation_offset

                sign_block = self._make_address_sign(plot, world, k)
                sign_loc = self._point_to_floor_plan_coord(point, k) + rotation_offset + 1 - to_axis_vector(rotation_offset)
                self.sign = (sign_block, sign_loc)

                rect = Rect(offset=offset, size=ivec2(3, 3))
                self.porch += [addY(point, - 1) for point in rect.inner]

                # local_road_ege_coords = plot.road_edge - plot.rect.offset + ivec2(self.cell_width - 1, self.cell_width - 1) - ivec2(x_left_over // 2, z_left_over // 2)
                # test = line_to_pixels(Range(rect.middle, local_road_ege_coords), width=2)
                # self.porch += [addY(point, -1) for point in test]

    def _make_address_sign(self, plot, world, k):
        road = world.get_road_from_id(plot.road_id)
        sign = get_house_sign(road=road, plot=plot, world_data=self.world_data, wood=random.choice(self.wood_types))
        if k == 0:
            sign.facing = "west"
        if k == 1:
            sign.facing = "north"
        if k == 2:
            sign.facing = "east"
        if k == 3:
            sign.facing = "south"
        return sign


    def _point_to_floor_plan_coord(self, point, i=None):
        # returns pixel touching center of wall i, center of room if i is none
        x = point.x * (self.cell_width - 1)
        y = point.y * (self.cell_width - 1)
        if i == 0:
            return ivec2(x + 1, y + 2)
        if i == 1:
            return ivec2(x + 2, y + 1)
        if i == 2:
            return ivec2(x + 3, y + 2)
        if i == 3:
            return ivec2(x + 2, y + 3)

        print("returning middle point ????")
        return ivec2(x + 2, y + 2)

    def _floor_plan_coord_to_point(self, coord):
        # returns pixel touching center of wall i, center of room if i is none
        x = coord.x // (self.cell_width - 1)
        y = coord.y // (self.cell_width - 1)
        return ivec2(x, y)

    def _generate_floors(self):
        for point in self.height_rect.inner:
            point_height = self._get_height(point)
            if point_height < 1:
                continue

            for floor in range(point_height):
                blueprint_cell = self.blueprint[point.x, floor, point.y]
                if blueprint_cell.reachable:
                    blueprint_cell.floor = floor1

    def _generate_outside_walls(self):
        for point in self.height_rect.inner:
            point_height = self._get_height(point)
            if point_height < 1:
                continue

            self._outside_wall_selection(point)

    def _outside_wall_selection(self, point):
        neighbors = self._get_neighbors_height(point)
        point_height = self._get_height(point)

        if self._is_tower(point):
            self._tower_wall_selection(point)
            return

        for floor in range(point_height):
            blueprint_cell = self.blueprint[point.x, floor, point.y]
            for i in range(4):
                if neighbors[i] <= floor:
                    if floor == 0 or neighbors[i] < floor:
                        blueprint_cell.walls[i] = windowed_wall
                    else:
                        blueprint_cell.walls[i] = plain_wall

    def _is_tower(self, point):
        neighbors = self._get_neighbors_height(point)
        point_height = self._get_height(point)
        if point_height > max(neighbors.values()) and point_height > 2:
            return True
        else:
            return False

    def _tower_wall_selection(self, point):
        neighbors = self._get_neighbors_height(point)
        point_height = self._get_height(point)
        ladder_side = -1

        for floor in range(point_height):
            blueprint_cell = self.blueprint[point.x, floor, point.y]
            blueprint_cell.late_place = True
            for i in range(4):
                if neighbors[i] == 0 and (ladder_side == -1 or ladder_side == i):
                    ladder_side = i
                    layout_coord = self._point_to_floor_plan_coord(point, i)
                    self.ladder_locations.append(addY(layout_coord, floor))

                    if floor == 0:
                        blueprint_cell.walls[i] = vertical_striped_ladder_wall_bottom
                        continue
                    if floor == point_height - 1:
                        blueprint_cell.walls[i] = vertical_striped_ladder_wall_top
                        continue
                    blueprint_cell.walls[i] = vertical_striped_ladder_wall_middle
                    continue
                if neighbors[i] <= floor:
                    if floor == point_height - 1 and neighbors[i] < floor:
                        blueprint_cell.walls[i] = vertical_striped_window_wall
                    else:
                        blueprint_cell.walls[i] = vertical_striped_wall

    def _generate_floor_layout(self):
        floor_layout = []
        height_map = copy(self.height_map)
        for floor in range(self.max_height):
            floor_map = np.zeros((height_map.shape[0]*(self.cell_width - 1) + 1, height_map.shape[1]*(self.cell_width - 1) + 1))

            for point in self.height_rect.inner:
                if height_map[point.x, point.y] > 0:
                    x = point.x*(self.cell_width - 1)
                    y = point.y*(self.cell_width - 1)
                    floor_map[x + 1:x + self.cell_width - 1, y + 1:y + self.cell_width - 1] = 1

                    # add spaces were there are no walls since rooms are connected
                    if height_map[point.x - 1, point.y] > 0:
                        floor_map[(point.x - 1)*(self.cell_width - 1) + 1:x + self.cell_width - 1, y + 1:y + self.cell_width - 1] = 1
                        if height_map[point.x - 1, point.y - 1] > 0 and height_map[point.x, point.y - 1] > 0:
                            floor_map[x, y] = 1
                    if height_map[point.x, point.y - 1] > 0:
                        floor_map[x + 1:x + self.cell_width - 1, (point.y - 1)*(self.cell_width - 1) + 1:y + self.cell_width - 1] = 1

            for point in self.height_rect.inner:
                if height_map[point.x, point.y] > 0:
                    height_map[point.x, point.y] -= 1

            floor_layout.append(floor_map)

        return floor_layout

    # def _plot_floor_layout_reachability(self):
    #     reachable_floors = copy(self.clean_floor_layout)
    #
    #     for ladder_loc in self.ladder_locations:
    #         # only consider a floor reachable if
    #         if ivec3(ladder_loc.x, ladder_loc.y - 1, ladder_loc.z) in self.ladder_locations:
    #             reachable_floors[ladder_loc.y] = flood_fill(reachable_floors[ladder_loc.y], seed_point=(ladder_loc.x, ladder_loc.z), new_value=2)
    #         reachable_floors[ladder_loc.y][ladder_loc.x, ladder_loc.z] = 3
    #
    #     # plot
    #     if len(reachable_floors) > 1:
    #         fig, axs = plt.subplots(len(reachable_floors))
    #         for i, floor in enumerate(reachable_floors):
    #             axs[i].imshow(floor)
    #             axs[i].set_title("floor: " + str(i))
    #
    #         plt.show()

    def _get_floor_reachability(self):
        floor_reachability = copy(self.clean_floor_layout)
        for ladder_loc in self.ladder_locations:
            floor_reachability[ladder_loc.y] = flood_fill(floor_reachability[ladder_loc.y],
                                                        seed_point=(ladder_loc.x, ladder_loc.z), new_value=2)
            floor_reachability[ladder_loc.y][ladder_loc.x, ladder_loc.z] = 3
        return floor_reachability

    def _get_unreachable_points_from_layout(self, floor_reachability):
        unreachables = []
        for floor in floor_reachability:
            unreachable_coordinates = np.where(floor == 1)
            points = [self._floor_plan_coord_to_point(ivec2(unreachable_coordinates[0][i], unreachable_coordinates[1][i])) for i in range(len(unreachable_coordinates[0]))]
            points = list(set(points))
            unreachables.append(points)

        # we assume ground floor is already fully reachable
        unreachables[0] = []
        return unreachables

    def _make_floors_reachable(self):
        improving = True
        i = 0
        while improving:
            floor_reachability = self._get_floor_reachability()
            improving = self._try_improve_reachability(floor_reachability)
            i += 1
            if i > 20:
                print("had to cut ladder placement short")
                improving = False

        # we are done improving what we can, anything still unreachable should not generate floors
        floor_reachability = self._get_floor_reachability()
        unreachable_points = self._get_unreachable_points_from_layout(floor_reachability)

        for i, floor in enumerate(unreachable_points):
            for point in floor:
                self.blueprint[point.x, i, point.y].reachable = False


    def _try_improve_reachability(self, floor_reachability):
        unreachables = self._get_unreachable_points_from_layout(floor_reachability)

        point_evals = []
        for i in range(len(unreachables)):
            if len(unreachables[i]) > 0:
                for point in unreachables[i]:
                    floors = 1
                    if point not in unreachables[i - 1]:
                        for points in unreachables:
                            if point in points:
                                floors += 1
                    point_evals.append((point, i, floors))

        point_evals = sorted(point_evals, key=itemgetter(2), reverse=True)

        for point in point_evals:
            if point[2] > 1:
                if self._try_ladder_placement(point[0], point[1], point[2]):
                    return True, None
                else:
                    continue
        return False

    def _try_ladder_placement(self, point, start_height, total_floors):
        neighbors = self._get_neighbors_height(point)
        ladder_side = -1
        lowest_floor = start_height - 1
        top_height = total_floors + lowest_floor - 1

        # print("try ladder placement at:", point, "start height:", start_height, "top height: ", top_height, "total floors: ", total_floors, "lowest floor:", lowest_floor)

        for i in range(4):
            if (neighbors[i] <= lowest_floor or neighbors[i] == 0) and ladder_side == -1:
                ladder_side = i

        # gonna place at least some ladders
        if ladder_side != -1:
            for floor in range(lowest_floor, top_height + 1):
                blueprint_cell = self.blueprint[point.x, floor, point.y]
                layout_coord = self._point_to_floor_plan_coord(point, ladder_side)
                self.ladder_locations.append(addY(layout_coord, floor))

                if floor == lowest_floor:
                    blueprint_cell.walls[ladder_side] = vertical_striped_ladder_wall_bottom
                    continue
                if floor == top_height:
                    blueprint_cell.walls[ladder_side] = vertical_striped_ladder_wall_top

                    continue
                blueprint_cell.walls[ladder_side] = vertical_striped_ladder_wall_middle

            return True
        # failed to place any ladder on this point
        return False

    def _get_height(self, point: ivec2) -> int:
        return self.height_map[point.x, point.y]

    def _get_neighbors_height(self, point) -> Dict[Cardinal, int]:
        info = {Cardinal.SOUTH: self._get_height(point + ivec2(1, 0)),
                Cardinal.WEST: self._get_height(point + ivec2(0, 1)),
                Cardinal.NORTH: self._get_height(point + ivec2(-1, 0)),
                Cardinal.EAST: self._get_height(point + ivec2(0, -1))}
        return info

    def _generate_furniture(self):
        interiors = []
        simple_layout = self._generate_simple_layout()
        full_layout = self._generate_full_layout()
        low_roofed_map = self._get_low_roofed_area()

        for floor in range(self.max_height):
            # include everything
            placeable_area_array = np.ones_like(full_layout[floor])
            area = Box(offset=ivec3(1, floor*self.cell_height, 1), size=ivec3(self.x_size*(self.cell_width - 1) + 1, self.cell_height - 2, self.z_size*(self.cell_width - 1) + 1))

            # exclude outside
            not_builable = (simple_layout[floor] == 0).astype(int)
            indexs = np.argwhere(not_builable)
            points = [ivec2(point[0], point[1]) for point in indexs]
            for point in points:
                set_rect(placeable_area_array, Rect(offset=point*4, size=ivec2(self.cell_width, self.cell_width)), value=0)

            # exclude around ladders/doors
            not_builable = (full_layout[floor] == 4).astype(int) + (full_layout[floor] == 5).astype(int)
            indexs = np.argwhere(not_builable)
            points = [ivec2(point[0], point[1]) for point in indexs]
            for point in points:
                set_rect(placeable_area_array, Rect(offset=point - 1, size=ivec2(3, 3)), value=0)


            # exclude walls
            walls = (full_layout[floor] == 1).astype(int)
            placeable_area_array = np.clip(placeable_area_array - walls, 0, 1)

            # split each separate part into separate rooms
            feature_array, num_rooms = label(placeable_area_array)

            for room in range(1, num_rooms + 1):
                map = (feature_array == room).astype(int) * placeable_area_array
                wood_type = get_random_wood_type(self.world_data)

                indexes = np.argwhere(map)
                cell_loc = self._floor_plan_coord_to_point(ivec2(indexes[0][0], indexes[0][1]))
                current_room = None
                for room in self.rooms[floor]:
                    if cell_loc in room.cells:
                        current_room = room

                corridor_furniture = [PlantPot(wood_type), Lamp(wood_type), SmallCorridorTable(wood_type), Shelf(wood_type, no_top=True)]
                general_furniture = [SmallTable(wood_type), SmallCorridorTable(wood_type), Shelf(wood_type, no_top=True)]
                furniture = corridor_furniture
                if current_room:
                    if current_room.type is RoomType.CORRIDOR:
                        furniture = corridor_furniture
                    if current_room.type is RoomType.MISC:
                        if len(current_room.cells) == 1:
                            current_room.type = RoomType.TINY_ROOM
                            furniture = [Lamp(wood_type)]
                        elif random.getrandbits(1):
                            current_room.type = RoomType.WORKROOM
                            furniture = [WorkbenchSmall(wood_type)] + general_furniture
                        else:
                            current_room.type = RoomType.BEDROOM
                            furniture = [SmallBed(wood_type)] + general_furniture

                interiors.append(FurnitureGenerator(area, wood_type, furniture, map, low_roofed_map[floor], walls))

        return interiors

    def _get_low_roofed_area(self):
        low_roofed_map = []
        for floor in range(self.max_height):
            floor_roof_height_map = np.zeros(
                (self.x_size * (self.cell_width - 1) + 1, self.z_size * (self.cell_width - 1) + 1))
            for x in range(self.x_size):
                for z in range(self.z_size):
                    if self.height_map[x, z] > floor + 1:
                        if self.blueprint[x, floor + 1, z].reachable:
                            set_rect(floor_roof_height_map, Rect(offset=ivec2(x, z) * 4, size=ivec2(self.cell_width, self.cell_width)))

                floor_roof_height_map[x * (self.cell_width - 1):x * (self.cell_width - 1) + 1, 0:] = 1

            for z in range(self.z_size):
                floor_roof_height_map[0:, z * (self.cell_width - 1):z * (self.cell_width - 1) + 1] = 1

            low_roofed_map.append(floor_roof_height_map)
        return low_roofed_map


@dataclass
class BlueprintCell:
    walls: List[Union[Model, None]] = field(default_factory=list)
    floor: Union[Model, None] = None
    wall_substitution: Union[List, None] = field(default_factory=list)
    floor_substitution: Union[dict, None] = None
    roof_substitution: Union[dict, None] = None
    late_place = False
    reachable = True
    room_type: RoomType = 0

    def __post_init__(self):
        self.walls = [None, None, None, None]
        self.wall_substitution = [None, None, None, None]






