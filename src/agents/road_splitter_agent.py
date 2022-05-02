import math
import random
from typing import List
from glm import ivec2, vec2
import numpy as np
from agents.road_extender_agent import RoadExtenderAgent
from mc.vectorUtil import distance, distance2, line_to_pixels

from util.polar_coords import PolarCoords

from util.range import Range

from .road_agent import RoadAgent
from .building import Building


class RoadSplitterAgent(RoadAgent):
    def __init__(self, world, search_radius: Range, angle_range, split_distance: int, split_angle: float,
                 service_distance: int, road_width: int, start_loc, minumum_eval: float):
        super().__init__(world)
        self.search_radius  = search_radius
        self.angle_range   = angle_range
        self.split_angle = split_angle
        self.split_distance = split_distance
        self.splits: ivec2 = []
        self.service_distance = service_distance
        self.road_width = road_width
        self.max_split_attemps = 10
        self.start_loc = start_loc
        self.minimum_eval = minumum_eval

    def step(self):
        # Process existing roads.
        for agent in self.world.road_agents:
            agent.step()
        # Add new roads.
        if len(self.world.road_agents) == 0:
            agent = RoadExtenderAgent(self.world, self.search_radius, self.angle_range, self.start_loc,
                                      self.road_width, self.minimum_eval)
            self.world.road_agents.append(agent)
        else:
            attempt = 0
            while attempt < self.max_split_attemps:
                rand_road_nodes = random.choice(self.world.road_agents).nodes
                if len(rand_road_nodes) >= 3:
                    rand_i = random.randint(1, len(rand_road_nodes) - 2)
                    prev_node = rand_road_nodes[rand_i-1]
                    node = rand_road_nodes[rand_i]
                    next_node = rand_road_nodes[rand_i+1]
                    for n in [prev_node, node, next_node]:
                        if n in self.splits:
                            return None
                    if self.dist_to_nearest_split(node) < self.split_distance:
                        attempt += 1
                        continue

                    segment_1 = self.road_segment_from_nodes(node, prev_node)
                    segment_2 = self.road_segment_from_nodes(node, next_node)
                    new_segment = self.random_segment(segment_1, segment_2)
                    if not new_segment:
                        attempt += 1
                        continue
                    new_segment += node

                    if not self.is_in_build_area(new_segment):
                        # print("not in build area")
                        attempt += 1
                        continue

                    if self.is_serviced(new_segment) or self.too_distant_from_plots(new_segment):
                        # print("splitter serviced or too distant")
                        attempt += 1
                        continue

                    road_pixel_range: Range[ivec2] = Range(node, new_segment)
                    road_pixels = line_to_pixels(road_pixel_range, self.road_width - 1)

                    evaluation = self.evaluate_location(road_pixels)
                    if evaluation < self.minimum_eval:
                        attempt += 1
                        continue

                    if not self.collides(road_pixels, bulldoze=True):
                        new_agent = RoadExtenderAgent(self.world, self.search_radius, self.angle_range, node,
                                                      self.road_width - 1, self.minimum_eval)
                        for px in road_pixels[1:]:
                            new_agent.world.road_map.set(px, 1)
                            new_agent.road_pixels.append(px)

                        new_agent.nodes.append(new_segment)
                        self.world.road_agents.append(new_agent)
                        self.world.road_nodes.append(new_segment)
                        self.splits.append(node)
                        return

                attempt += 1

    def road_segment_from_nodes(self, begin, end):
        segment = vec2(end) - vec2(begin) # Need floats
        polar_segment = PolarCoords.from_cartesian(segment)
        return polar_segment

    def random_segment(self, segment_1: PolarCoords, segment_2: PolarCoords):
        r = np.random.uniform(self.search_radius.min, self.search_radius.max)

        # Segment 1 must always be smaller
        if segment_2.theta < segment_1.theta:
            segment_1, segment_2 = segment_2, segment_1

        max_theta = segment_2.theta - segment_1.theta

        if np.random.uniform() > 0.5:
            base_segment = segment_1
        else:
            max_theta = 1 - max_theta
            base_segment = segment_2

        if (max_theta < 2 * self.split_angle):
                return None
        theta = np.random.uniform(max_theta - 2 * self.split_angle)
        theta += base_segment.theta + self.split_angle
        theta = self.push_angle_back_to_grid(theta)

        return ivec2(PolarCoords(r, theta).to_cartesian())

    def dist_to_nearest_split(self, split):
        nearest = math.inf
        for s in self.splits:
            dist = distance2(s, split)
            if dist < nearest:
                nearest = dist
        return nearest


