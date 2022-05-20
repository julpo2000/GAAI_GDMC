import random
from typing import List
from glm import ivec2, vec2
import numpy as np
from mc.vectorUtil import line_to_pixels, to_basis_vector, perpendicular

from util.polar_coords import PolarCoords, from_cartesian

from util.range import Range

from .road_agent import RoadAgent
from .building import Building
from .plot import Road, RoadPiece


class RoadExtenderAgent(RoadAgent):
    def __init__(self, world, extension_range, nodes, pixels, road_width, minimum_eval, road: Road = None):
        super().__init__(world)
        self.extension_range = extension_range
        self.road_width = road_width
        self.attempts = 10
        self.minimum_eval = minimum_eval

        if road is None:
            self.nodes: List[ivec2] = nodes
            self.id = len(self.world.roads) + 1
            road_piece = RoadPiece(nodes=nodes, pixels=pixels)
            self.road = Road(id=self.id, width=self.road_width)
            self.road.road_pieces.append(road_piece)
            self.world.roads.append(self.road)
            self.world.process_new_road_pixels(new_pixels=pixels)
        else:
            self.nodes: List[ivec2] = road.get_all_nodes()
            self.id = road.id
            self.road = road
            self.world.roads.append(self.road)
            self.world.process_new_road_pixels(new_pixels=pixels)


    def step(self, _):
        attempt = 0
        while attempt < self.attempts:
            if bool(random.getrandbits(1)):
                append_at_head = True
                road_piece = self.road.road_pieces[-1]
                start_node = road_piece.nodes[1]
            else:
                append_at_head = False
                road_piece = self.road.road_pieces[0]
                start_node = road_piece.nodes[0]

            road_vector = road_piece.get_road_vector()

            extension_length = np.random.uniform(self.extension_range.min, self.extension_range.max)
            skewness = random.randrange(round(0.4*extension_length))
            random_diversion = skewness * (random.getrandbits(1) * 2 - 1) * perpendicular(to_basis_vector(road_vector))

            if append_at_head:
                new_node = start_node + extension_length*to_basis_vector(road_vector) + random_diversion
            else:
                new_node = start_node - extension_length*to_basis_vector(road_vector) + random_diversion

            if not self.is_in_build_area(new_node):
                attempt += 1
                continue

            if self.is_serviced(new_node):
                attempt += 1
                continue

            road_pixels = line_to_pixels(Range(start_node, new_node), self.road_width)

            evaluation = self.evaluate_location(road_pixels, nodes=[start_node, new_node])
            if evaluation < self.minimum_eval:
                attempt += 1
                continue

            if not self.collides(road_pixels):
                self.world.process_new_road_pixels(road_pixels)
                if append_at_head:
                    piece = RoadPiece(nodes=(start_node, new_node), pixels=road_pixels)
                    self.road.road_pieces.append(piece)
                else:
                    piece = RoadPiece(nodes=(new_node, start_node), pixels=road_pixels)
                    self.road.road_pieces.insert(0, piece)
                return
            else:
                attempt += 1
