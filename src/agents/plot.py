from dataclasses import dataclass, field
from glm import ivec2

from mc.vectorUtil import Rect, to_basis_vector, addY
from typing import Optional, List, Tuple
from mc.worldData import WorldData


@dataclass
class Plot:
    rect: Rect
    door: ivec2
    road_id: int
    height: int


@dataclass(frozen=True)
class RoadPiece:
    nodes: Tuple[ivec2, ivec2]
    pixels: Tuple[ivec2]

    def __hash__(self):
        return hash(self.nodes[1])

    def get_road_vector(self):
        return self.nodes[1] - self.nodes[0]


@dataclass
class Road:
    id: int
    # nodes: List[ivec2]
    # pixels: List[ivec2]
    width: int
    road_pieces: List[RoadPiece] = field(default_factory=list)

    def get_head_node(self):
        return self.road_pieces[-1].nodes[1]

    def get_tail_node(self):
        return self.road_pieces[0].nodes[0]

    def generate_road_pixel_heights(self, world_data: WorldData, offset: ivec2):
        final_placements = []

        for piece in self.road_pieces:
            node1 = piece.nodes[0] + offset
            node2 = piece.nodes[1] + offset
            start_height = world_data.heightmap[node1.x, node1.y] - 1
            end_height = world_data.heightmap[node2.x, node2.y] - 1
            road_vector = node2 - node1
            road_length = max(max(abs(road_vector)), 1)
            road_direction = to_basis_vector(road_vector)
            incline = (end_height - start_height)/road_length

            for k in range(road_length):
                for pixel in piece.pixels:
                    offset_pixel = pixel + offset
                    if max(abs(offset_pixel*road_direction)) == max(abs(node1*road_direction) + k*road_direction):
                        final_placements.append(addY(offset_pixel, round(start_height + incline*k)))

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

    def get_road_piece_by_node(self, node):
        for piece in self.road_pieces:
            if piece.nodes[0] == node or piece.nodes[1] == node:
                return piece
        raise KeyError("node not found in roadpiece nodes")



