import math
from dataclasses import dataclass, field
from operator import itemgetter

from glm import ivec2, ivec3

from mc.vectorUtil import Rect, to_basis_vector, addY
from typing import Optional, List, Tuple
from mc.worldData import WorldData
import numpy as np


@dataclass
class Plot:
    rect: Rect
    door: ivec2
    road_id: int
    height: int
    road_edge: ivec2


@dataclass(frozen=True)
class RoadPiece:
    nodes: Tuple[ivec2, ivec2]
    pixels: Tuple[ivec2]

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


@dataclass
class Road:
    id: int
    width: int
    road_pieces: List[RoadPiece] = field(default_factory=list)

    block_pallete = [
        ["grass_block", "grass_path", "coarse_dirt"],
        ["gravel", "light_gray_concrete_powder"],
        ["dead_tube_coral_block", "dead_bubble_coral_block", "dead_fire_coral_block", "dead_brain_coral_block", "dead_horn_coral_block"],
        ["andesite", "polished_andesite", "stone"],
        ["stone_bricks", "stone", "cobblestone"]
        ]

    def get_head_node(self):
        return self.road_pieces[-1].nodes[1]

    def get_tail_node(self):
        return self.road_pieces[0].nodes[0]

    def get_road_piece_by_node(self, node):
        for piece in self.road_pieces:
            if piece.nodes[0] == node or piece.nodes[1] == node:
                return piece
        raise KeyError("node not found in roadpiece nodes")

    def generate_road_pixel_heights(self, world_data: WorldData):
        all_height_maps = []
        all_pixel_maps = []
        all_sizes = []

        for piece in self.road_pieces:
            height_map, pixel_mask, sizes = piece.get_height_map(world_data)
            all_height_maps.append(height_map)
            all_pixel_maps.append(pixel_mask)
            all_sizes.append(sizes)

        min_x = min(all_sizes, key=itemgetter(0))[0]
        max_x = max(all_sizes, key=itemgetter(1))[1]
        min_y = min(all_sizes, key=itemgetter(2))[2]
        max_y = max(all_sizes, key=itemgetter(3))[3]
        x_size = max_x - min_x + 1
        y_size = max_y - min_y + 1

        actual_min_y = math.inf
        for size in all_sizes:
            if size[2] < actual_min_y:
                actual_min_y = size[2]

        total_height_map = np.zeros((x_size, y_size))
        total_pixel_mask = np.zeros((x_size, y_size))

        for i, map in enumerate(all_height_maps):
            total_height_map[all_sizes[i][0] - min_x:-min_x + all_sizes[i][1] + 1,
                             all_sizes[i][2] - min_y:-min_y + all_sizes[i][3] + 1] += map

            total_pixel_mask[all_sizes[i][0] - min_x:-min_x + all_sizes[i][1] + 1,
                             all_sizes[i][2] - min_y:-min_y + all_sizes[i][3] + 1] += all_pixel_maps[i]

        final_height_map = np.around(np.divide(total_height_map, total_pixel_mask, out=np.zeros_like(total_height_map), where=total_pixel_mask!=0), decimals=0)

        final_placements = []
        for x in range(x_size):
            for y in range(y_size):
                height = final_height_map[x, y]
                if height > 0:
                    final_placements.append(ivec3(min_x + x, height, min_y + y))

        return final_placements

    def get_pixel_height(self, node1, node2, pixel, world_data):
        start_height = world_data.heightmap[node1.x, node1.y] - 1
        end_height = world_data.heightmap[node2.x, node2.y] - 1
        road_vector = node2 - node1
        road_length = max(abs(road_vector))
        road_direction = to_basis_vector(road_vector)
        incline = (end_height - start_height) / road_length
        for k in range(road_length):
            if max(abs(pixel * road_direction)) == max(abs(node1 * road_direction) + k * road_direction):
                return round(start_height + k*incline)
        raise KeyError("pixel not on road ")



