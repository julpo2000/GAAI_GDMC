import random
from typing import List
from glm import ivec2, vec2
import numpy as np
from mc.vectorUtil import line_to_pixels

from util.polar_coords import PolarCoords

from util.range import Range

from .road_agent import RoadAgent
from .building import Building
from .plot import Road


class RoadExtenderAgent(RoadAgent):
    def __init__(self, world, search_radius: Range, angle_range: int, start: ivec2, road_width: int, minimum_eval: float):
        super().__init__(world)
        self.search_radius  = search_radius
        self.angle_range   = angle_range
        self.nodes: List[ivec2] = [start]
        self.road_pixels = [start]
        self.world.road_map.set(start, 1)
        self.road_width = road_width
        self.attempts = 10
        self.minimum_eval = minimum_eval

        self.id = len(self.world.roads) + 1
        self.world.roads.append(Road(id=self.id, nodes=self.nodes, pixels=self.road_pixels, width=self.road_width))

    def random_segment(self, neighbour: PolarCoords = None):
        r = np.random.uniform(self.search_radius.min, self.search_radius.max)
        
        if neighbour:
            theta = np.random.uniform(-self.angle_range, self.angle_range) # + random.choice([0, 0.25, 0.5])
            theta += neighbour.theta
            theta = self.push_angle_back_to_grid(theta)

        else:
            theta = random.choice([0, 0.25, 0.5, 0.75])
        return ivec2(PolarCoords(r, theta).to_cartesian())

    def step(self):
        attempt = 0
        while attempt < self.attempts:
            if len(self.nodes) > 1:
                if bool(random.getrandbits(1)):
                    end_node = self.nodes[0]
                    neighbour_node = self.nodes[1]
                else:
                    end_node = self.nodes[-1]
                    neighbour_node = self.nodes[-2]

                neighbour_segment = vec2(end_node) - vec2(neighbour_node) # Need floats
                polar_neighbour_segment = PolarCoords.from_cartesian(neighbour_segment)
                new_segment: ivec2 = end_node + self.random_segment(polar_neighbour_segment)
            else:
                end_node = self.nodes[0]
                new_segment: ivec2 = end_node + self.random_segment()

            if not self.is_in_build_area(new_segment):
                attempt += 1
                continue

            if self.is_serviced(new_segment):
                attempt += 1
                continue

            if self.too_distant_from_plots(new_segment):
                attempt += 1
                continue

            road_pixel_range: Range[ivec2] = Range(end_node, new_segment)

            road_pixels = line_to_pixels(road_pixel_range, self.road_width)

            evaluation = self.evaluate_location(road_pixels)
            if evaluation < self.minimum_eval:
                attempt += 1
                continue

            if not self.collides(road_pixels): #True: #not self.world.road_map.line_collides(end_node, new_segment):
                for i, px in enumerate(road_pixels):
                    self.world.road_map.set(px, 1)
                    self.road_pixels.append(px)

                if end_node is self.nodes[-1]:
                    self.nodes.append(new_segment)
                else:
                    self.nodes.insert(0, new_segment)

                self.world.road_nodes.append(new_segment)
                self.world.assign_pixels_to_road(self.id, road_pixels)
                return
            else:
                attempt += 1

