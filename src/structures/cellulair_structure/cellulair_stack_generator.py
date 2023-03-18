from copy import copy
from enum import IntEnum
from typing import Dict, List
from glm import ivec2, ivec3
import numpy as np
from gdpc.vector_tools import XZ, Box, Rect, addY
from gdpc.transform import Transform, rotatedBoxTransform
from mc.legacy_functions import flipXBoxTransform, flipZBoxTransform
from structures.cellulair_structure.cell_models import floor1, plain_wall, windowed_wall, striped_wall, \
    vertical_striped_wall, cross_pattern_wall, door_wall, rfq_end_end, rfq_roof_end, rfq_wall_end, rfq_end_wall, \
    rfq_wall_wall, rfq_wall_roof, rfq_roof_roof, rfq_roof_wall, rfq_end_roof, rfq_end_roof_corner, rfq_roof_roof_corner, \
    rfq_roof_end_corner0, rfq_roof_end_corner1, rfq_end_end_corner1, rfq_end_end_corner0, rfq_end_wall_corner2
from structures.cellulair_structure.cellulair_classes import Wall, Cell, Stack, RoofQuarter, Roof, Floor


class Cardinal(IntEnum):
    NORTH = 0,
    EAST = 1,
    SOUTH = 2,
    WEST = 3,


class ExtendedCardinal(IntEnum):
    NORTWEST = 0,
    NORTH = 1,
    NORTHEAST = 2,
    EAST = 3,
    SOUTHEAST = 4,
    SOUTH = 5,
    SOUTHWEST = 6,
    WEST = 7,


# generates all the data objects ready to be build based on a height_map
class CellStackGenerator:
    def __init__(self, blueprint, height_array):
        self.pad = 1

        self.blueprint = blueprint
        self.height_map = height_array

        self.height_rect = Rect(size=ivec2(self.height_map.shape[0], self.height_map.shape[1]))
        self.cell_width = 5
        self.cell_height = 4
        self.model_dims = ivec3(self.cell_width + 2, self.cell_height, self.cell_width + 2)
        self.max_height = np.amax(height_array)

        self.walls = [plain_wall, windowed_wall, striped_wall, vertical_striped_wall, cross_pattern_wall]

    # def size(self):
    #     return (ivec2(self.height_map.shape[0], self.height_map.shape[1])) * (self.cell_width - 1) + 3

    # a stack is basically a list of cells which are place on top of each other with a roof
    def generate_stacks(self):
        stacks: List[Stack] = []
        for point in self.height_rect.inner:
            if self._get_height(point) > 0:
                stacks.append(self._generate_structure_stack(point))
        return stacks

    def generate_air_area(self):
        air_area = []
        for point in self.height_rect.inner:
            if self.height_map[point.x, point.y] == 0:
                continue
            x = point.x*(self.cell_width - 1)
            y = point.y*(self.cell_width - 1)
            air_area.append(Box(offset=ivec3(x + 1, 0, y + 1), size=ivec3(self.cell_width, 20, self.cell_width)))
        return air_area

    def _generate_structure_stack(self, point):
        # ground floor is all windows
        cells = []
        late_place = False

        # for each floor in the stack add a cell to the stack
        for floor in range(self._get_height(point)):
            cell_blueprint = self.blueprint[point.x, floor, point.y]
            late_place = cell_blueprint.late_place
            model_area = Box(addY(point * self.cell_width - point, floor * self.cell_height - 1), self.model_dims)

            # build floor if the blueprint prescribes it
            floor_model = cell_blueprint.floor
            if floor_model is not None:
                floor_object = Floor(model=floor1, transform=Transform(model_area.offset + XZ), substitutions=cell_blueprint.floor_substitution)
            else:
                floor_object = None

            walls = []

            # select all 4 walls for the from the blueprint
            for i in range(4):
                model = cell_blueprint.walls[i]
                if model is not None:
                    walls.append(Wall(model=model, transform=rotatedBoxTransform(model_area, rotation=i),
                                      substitutions=cell_blueprint.wall_substitution[i]))

            cells.append(Cell(walls=walls, floor=floor_object))

        # select single roof for top of stack
        roof = self._select_roof(point)
        return Stack(cells=cells, roof=roof, late_place=late_place)

    def _select_roof(self, point):
        all_neighbors = self._get_all_neighbors_height(point)
        point_height = self._get_height(point)

        roof_pieces = []

        for i in range(4):
            index = i * 2
            if i % 2 == 0:
                relevant_neighbors = [all_neighbors[index % 8], all_neighbors[(index - 1) % 8], all_neighbors[(index + 1) % 8]]
            else:
                relevant_neighbors = [all_neighbors[index % 8], all_neighbors[(index + 1) % 8], all_neighbors[(index - 1) % 8]]

            transform = self._get_roof_quarter_transform(point, i)
            cell_blueprint = self.blueprint[point.x, point_height - 1, point.y]

            # big boy else/if, each quarter_roof has 3 neighbors to consider
            # we first consider neighbor[1] which is the height of the neighbor in the z direction (direction all roofs follow)
            # then we consider the height of neighbor[2] which is the direction when sliding of the roof
            # then we consider the diagonal neighbor
            # each neighbor can be either higher(wall), equal(roof) or lower(end) than the current point.
            # NOT ALL CASES ARE CONSIDERED. (nor is it needed)
            model = rfq_wall_wall
            # wall_xxx
            if relevant_neighbors[1] > point_height and relevant_neighbors[2] > point_height:
                model = rfq_wall_wall
            elif relevant_neighbors[1] > point_height and relevant_neighbors[2] == point_height:
                model = rfq_wall_roof
            elif relevant_neighbors[1] > point_height and relevant_neighbors[2] < point_height:
                model = rfq_wall_end

            # roof_xxx
            elif relevant_neighbors[1] == point_height and relevant_neighbors[2] > point_height:
                model = rfq_roof_wall
            elif relevant_neighbors[1] == point_height and relevant_neighbors[2] == point_height:
                if relevant_neighbors[0] > point_height:
                    model = rfq_roof_roof_corner
                else:
                    model=rfq_roof_roof
            elif relevant_neighbors[1] == point_height and relevant_neighbors[2] < point_height:
                if relevant_neighbors[0] == point_height:
                    model=rfq_roof_end_corner0
                elif relevant_neighbors[0] > point_height:
                    model = rfq_roof_end_corner1
                else:
                    model = rfq_roof_end

            # end_xxx
            elif relevant_neighbors[1] < point_height and relevant_neighbors[2] > point_height:
                if relevant_neighbors[0] <= point_height: # watch out again jelmer
                    model = rfq_end_wall_corner2
                else:
                    model = rfq_end_wall
            elif relevant_neighbors[1] < point_height and relevant_neighbors[2] == point_height:
                if relevant_neighbors[0] >= point_height: # watch out jelmer
                    model = rfq_end_roof_corner
                else:
                    model = rfq_end_roof
            elif relevant_neighbors[1] < point_height and relevant_neighbors[2] < point_height:
                if relevant_neighbors[0] > point_height:
                    model = rfq_end_end_corner1
                elif relevant_neighbors[0] == point_height:
                    model = rfq_end_end_corner0
                else:
                    model = rfq_end_end

            roof_pieces.append(RoofQuarter(model=model, transform=transform,
                                           substitutions=cell_blueprint.roof_substitution))

        return Roof(roof_quarters=roof_pieces)

    def _get_roof_quarter_transform(self, point, i):
        # generates appropriate transform for a quarter_roof
        model_area = Box(addY(point * self.cell_width - point, self._get_height(point) * self.cell_height - 1),
                          self.model_dims)

        transform = Transform(translation=copy(model_area.offset))
        if i % 2 != 0:
            transform @= flipZBoxTransform(model_area)
        if i > 1:
            transform @= flipXBoxTransform(model_area)
        if i == 0 or i == 1:
            transform @= flipZBoxTransform(model_area)
        return transform

    def _get_height(self, point: ivec2) -> int:
        return self.height_map[point.x, point.y]

    def _get_neighbors_height(self, point) -> Dict[Cardinal, int]:
        info = {Cardinal.SOUTH: self._get_height(point + ivec2(1, 0)),
                Cardinal.WEST: self._get_height(point + ivec2(0, 1)),
                Cardinal.NORTH: self._get_height(point + ivec2(-1, 0)),
                Cardinal.EAST: self._get_height(point + ivec2(0, -1))}
        return info

    def _get_all_neighbors_height(self, point) -> Dict[ExtendedCardinal, int]:
        info = {ExtendedCardinal.SOUTH: self._get_height(point + ivec2(1, 0)),
                ExtendedCardinal.WEST: self._get_height(point + ivec2(0, 1)),
                ExtendedCardinal.NORTH: self._get_height(point + ivec2(-1, 0)),
                ExtendedCardinal.EAST: self._get_height(point + ivec2(0, -1)),

                ExtendedCardinal.NORTWEST: self._get_height(point + ivec2(-1, 1)),
                ExtendedCardinal.NORTHEAST: self._get_height(point + ivec2(-1, -1)),
                ExtendedCardinal.SOUTHEAST: self._get_height(point + ivec2(1, -1)),
                ExtendedCardinal.SOUTHWEST: self._get_height(point + ivec2(1, 1))
                }
        return info
