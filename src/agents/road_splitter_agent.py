import math
import random
from typing import List
from glm import ivec2, vec2
import numpy as np

from agents.plot import RoadPiece
from agents.road_extender_agent import RoadExtenderAgent
from mc.vectorUtil import distance, distance2, line_to_pixels, to_basis_vector, perpendicular

from util.polar_coords import PolarCoords

from util.range import Range

from .road_agent import RoadAgent
from .building import Building


class RoadSplitterAgent(RoadAgent):
    def __init__(self, world, road_length_range: Range, split_distance: int, split_angle: float,
                 service_distance: int, road_width: int, start_loc, minimum_eval: float):
        super().__init__(world)
        self.road_length_range = road_length_range
        self.split_angle = split_angle
        self.split_distance = split_distance
        self.splits = []
        self.service_distance = service_distance
        self.road_width = road_width
        self.max_split_attemps = 10
        self.start_nodes = (start_loc, start_loc + ivec2(10, 0))
        self.minimum_eval = minimum_eval

    def step(self, _):
        # Process existing roads.
        for agent in self.world.road_agents:
            agent.step(_)
        # Add new roads.
        if len(self.world.road_agents) == 0:
            agent = RoadExtenderAgent(self.world, self.road_length_range, nodes=self.start_nodes,
                                      pixels=tuple(line_to_pixels(Range(self.start_nodes[0], self.start_nodes[1]),
                                                                  width=self.road_width)), road_width=self.road_width,
                                      minimum_eval=self.minimum_eval)
            self.world.road_agents.append(agent)
        else:
            attempt = 0
            while attempt < self.max_split_attemps:
                # rand_road_nodes = random.choice(self.world.road_agents).nodes
                random_road = random.choice(self.world.roads)
                random_road_pieces = random_road.road_pieces

                if len(random_road_pieces) < 2:
                    return None

                rand_i = random.randint(0, len(random_road_pieces) - 2)
                prev_piece = random_road_pieces[rand_i]
                next_piece = random_road_pieces[rand_i+1]

                split_node = prev_piece.nodes[1]

                for n in [prev_piece.nodes[0], split_node, next_piece.nodes[1]]:
                    if n in self.splits:
                        return None

                if self.dist_to_nearest_split(split_node) < self.split_distance:
                    attempt += 1
                    continue

                segment_1 = prev_piece.get_road_vector()
                segment_2 = next_piece.get_road_vector()
                new_segment = self.random_segment(segment_1, segment_2)
                if not new_segment:
                    attempt += 1
                    continue
                new_node = new_segment + prev_piece.nodes[1]

                if not self.is_in_build_area(new_node):
                    attempt += 1
                    continue

                if self.is_serviced(new_node):
                    attempt += 1
                    continue

                road_pixels = line_to_pixels(Range(prev_piece.nodes[1], new_node), self.road_width - 1)

                evaluation = self.evaluate_location(road_pixels)
                if evaluation < self.minimum_eval:
                    attempt += 1
                    continue

                if not self.collides(road_pixels, bulldoze=True):
                    new_agent = RoadExtenderAgent(self.world, self.road_length_range, nodes=(split_node, new_node),
                                                  pixels=tuple(road_pixels), road_width=self.road_width - 1,
                                                  minimum_eval=self.minimum_eval)

                    self.world.road_agents.append(new_agent)
                    self.splits.append(split_node)
                    return

    # def road_segment_from_nodes(self, begin, end):
    #     segment = vec2(end) - vec2(begin) # Need floats
    #     polar_segment = from_cartesian()
    #     return polar_segment

    def random_segment(self, segment_1: ivec2, segment_2: ivec2):
        new_segment_length = np.random.uniform(self.road_length_range.min, self.road_length_range.max)

        direction1 = to_basis_vector(segment_1)
        direction2 = to_basis_vector(segment_1)

        random_side = random.getrandbits(1) * 2 - 1

        if direction1 == direction2:
            new_direction = random_side * perpendicular(direction1)
        else:
            return None

        return new_segment_length * new_direction

    def dist_to_nearest_split(self, split):
        nearest = math.inf
        for s in self.splits:
            dist = abs(s.x - split.x)**2 + abs(s.y - split.y)
            if dist < nearest:
                nearest = dist
        return nearest
