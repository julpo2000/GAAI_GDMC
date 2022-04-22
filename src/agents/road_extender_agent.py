import random
from typing import List
from glm import ivec2, vec2
import numpy as np
from util.polar_coords import PolarCoords

from util.range import Range

from .agent import Agent
from .building import Building


class RoadExtenderAgent(Agent):
    def __init__(self, world, search_radius: Range, valid_angles: Range, start: ivec2):
        super().__init__(world)
        self.search_radius  = search_radius
        self.valid_angles   = valid_angles
        self.nodes: List[ivec2] = [start]
        self.road_pixels = [start]
        self.world.road_map.set(start, 1)

    def random_segment(self, neighbour: PolarCoords = None):
        r = np.random.uniform(self.search_radius.min, self.search_radius.max)
        
        if neighbour:
            theta = np.random.uniform(0, 1 - (2 * self.valid_angles.min))
            theta += neighbour.theta + self.valid_angles.min
        else:
            theta = np.random.uniform()
        return ivec2(PolarCoords(r, theta).to_cartesian())

    def new_road_pixels(self, line: Range[ivec2]):
        pixels = []
        delta = vec2(line.max - line.min)
        max_delta = int(max(abs(delta)))
        for i in range(max_delta + 1):
            pixel = vec2(line.min) + ( (i * delta) / max_delta )
            pixel = ivec2(round(pixel.x), round(pixel.y))
            pixels.append(pixel)
        return pixels

    def step(self):
        if len(self.nodes) > 1:
            if bool(random.getrandbits(1)):
                end_node = self.nodes[0]
                neighbour_node = self.nodes[1]
            else:
                end_node = self.nodes[-1]
                neighbour_node = self.nodes[-2]

            neighbour_segment = vec2(neighbour_node) - vec2(end_node) # Need floats
            polar_neighbour_segment = PolarCoords.from_cartesian(neighbour_segment)
            new_segment: ivec2 = end_node + self.random_segment(polar_neighbour_segment)
        else:
            end_node = self.nodes[0]
            new_segment: ivec2 = end_node + self.random_segment()



        road_pixel_range: Range[ivec2] = Range(end_node, new_segment)

        road_pixels = self.new_road_pixels(road_pixel_range)

        if True: #not self.world.road_map.line_collides(end_node, new_segment):
            for i, px in enumerate(road_pixels):
                self.world.road_map.set(px, 1)
                if i > 0:
                    self.road_pixels.append(px)
            
            if end_node is self.nodes[-1]:
                self.nodes.append(new_segment)
            else: 
                self.nodes.insert(0, new_segment)






    def evaluate_location(self, building: Building):
        return np.random.uniform()
