from typing import Optional, List, Tuple
from enum import Enum, auto
from dataclasses import dataclass, field
from operator import itemgetter

import numpy as np
from glm import ivec2, ivec3

from mc.vectorUtil import Rect
from mc.worldData import WorldData

from names.generate_names import generate_streetname, generate_surname


class BuildingType(Enum):
    Commerce      = auto()
    Entertainment = auto()
    Farm          = auto()
    Industry      = auto()
    Residential   = auto()


@dataclass
class Plot:
    rect: Rect
    door: Optional[ivec2]
    road_id: Optional[int]
    height: int
    road_edge: Optional[ivec2]
    name: str
    critical: bool = False
    building_type: Optional[BuildingType] = None
    house_number: Optional[int] = None
    family_name: Optional[str] = None
    year_built: Optional[int] = None

    def generate_family_name(self):
        self.family_name = generate_surname()


@dataclass
class RoadPiece:
    nodes: Tuple[ivec2, ivec2]
    pixels: Tuple[ivec2]
    center_pixels: Optional[Tuple[ivec2]] = None

    is_special_road: bool = False
    is_bridge: bool = False

    def __hash__(self):
        return hash(self.nodes[1])

    def get_road_vector(self):
        return self.nodes[1] - self.nodes[0]

    def get_height_map(self, world_data: WorldData):
        # yes this code is a nightmare, don't worry about it. Separate x and y direction gradients combined onto a map
        min_x = min(self.pixels, key=itemgetter(0)).x
        max_x = max(self.pixels, key=itemgetter(0)).x
        min_y = min(self.pixels, key=itemgetter(1)).y
        max_y = max(self.pixels, key=itemgetter(1)).y
        x_size = max_x - min_x + 1
        y_size = max_y - min_y + 1

        road_vector = self.get_road_vector()

        bigger_x = max(self.nodes, key=itemgetter(0))
        smaller_x = min(self.nodes, key=itemgetter(0))
        bigger_y = max(self.nodes, key=itemgetter(1))
        smaller_y = min(self.nodes, key=itemgetter(1))

        height_values_x = [world_data.heightmap[smaller_x.x, smaller_x.y], world_data.heightmap[bigger_x.x, bigger_x.y]]
        height_values_y = [world_data.heightmap[smaller_y.x, smaller_y.y], world_data.heightmap[bigger_y.x, bigger_y.y]]

        x_interp = np.interp(range(x_size), [smaller_x.x - min_x, bigger_x.x - min_x], height_values_x)
        y_interp = np.interp(range(y_size), [smaller_y.y - min_y, bigger_y.y - min_y], height_values_y)

        # if road is heavily in same direction only use that gradient, else combine the two gradients
        if abs(road_vector.x) > 3 * abs(road_vector.y):
            y_interp = np.zeros(y_size)
        elif abs(road_vector.y) > 3 * abs(road_vector.x):
            x_interp = np.zeros(x_size)
        else:
            road_length = abs(road_vector.x) + abs(road_vector.y)
            x_interp *= abs(road_vector.x) / road_length
            y_interp *= abs(road_vector.y) / road_length

        height_map = np.zeros((x_size, y_size))

        for y in range(y_size):
            height_map[:, y] += x_interp

        for x in range(x_size):
            height_map[x, :] += y_interp

        pixel_mask = np.zeros((x_size, y_size))
        for px in self.pixels:
            pixel_mask[px.x - min_x, px.y - min_y] = 1

        height_map = height_map * pixel_mask
        return height_map, pixel_mask, (min_x, max_x, min_y, max_y)

    def get_pixel_height(self, world_data, pixel):
        height_map, pixel_mask, dimensions = self.get_height_map(world_data)
        height = height_map[pixel.x - dimensions[0], pixel.y - dimensions[2]]
        return round(height)

    def get_final_pixel_heights(self, world_data: WorldData):
        height_map, pixel_mask, (min_x, max_x, min_y, max_y) = self.get_height_map(world_data)
        height_map = np.around(height_map, decimals=0)

        final_placements: List[ivec3] = []
        for x in range(height_map.shape[0]):
            for y in range(height_map.shape[1]):
                height = height_map[x, y]
                if height > 0:
                    final_placements.append(ivec3(min_x + x, height - 1, min_y + y))
        return final_placements


@dataclass
class Road:
    id: int
    width: int
    road_pieces: List[RoadPiece] = field(default_factory=list)
    name: str = field(default_factory=generate_streetname)
    n_houses: int = 1

    block_palletes_inside_wall = [
        # ["grass_block", "grass_path", "coarse_dirt"],
        ["dead_tube_coral_block", "dead_bubble_coral_block", "dead_fire_coral_block", "dead_brain_coral_block", "dead_horn_coral_block"],
        ["andesite", "polished_andesite", "stone"],
        ["stone_bricks", "stone", "cobblestone"]
    ]
    block_palletes_outside_wall = [
        25 * ["grass_path"] + ["cobblestone", "mossy_cobblestone"]
    ]

    def get_head_node(self):
        return self.road_pieces[-1].nodes[1]

    def get_tail_node(self):
        return self.road_pieces[0].nodes[0]

    def get_all_nodes(self):
        all_nodes = [self.get_tail_node()]
        for road_piece in self.road_pieces:
            all_nodes.append(road_piece.nodes[1])
        return all_nodes

    def get_road_piece_by_node(self, node):
        for piece in self.road_pieces:
            if piece.nodes[0] == node or piece.nodes[1] == node:
                return piece
        raise KeyError("node not found in roadpiece nodes")
