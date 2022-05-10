import math
import random
from operator import itemgetter

from glm import ivec2
import numpy as np
from mc.vectorUtil import Rect

from util.polar_coords import PolarCoords
from .agent import Agent
from util.range import Range
from mc.vectorUtil import to_unit_vector, perpendicular

from .plot import Plot
import matplotlib.pyplot as plt


class PlotAgent(Agent):
    def __init__(self, world, minimal_plot_size: ivec2, minimum_eval: float):
        super().__init__(world)
        self.minimum_road_dist = 10
        self.minimum_eval = minimum_eval

        self.max_distance_from_road = 5
        self.minimal_house_width = minimal_plot_size.x
        self.minimal_house_depth = minimal_plot_size.y
        self.maximal_house_depth = 20

    def step(self) -> None:
        # try 20 times to find a good plot
        options = []
        for i in range(20):
            new_plot, evaluation = self.intelligent_plot()
            if new_plot:
                if self.collides(new_plot):
                    continue
                if not self.is_serviced(new_plot):
                    continue
                options.append((new_plot, evaluation))

        if len(options) == 0:
            print("was unable to find new plot")
            return

        (best_plot, best_eval) = max(options, key=itemgetter(1))
        print("best plot eval: ", best_eval)
        if best_eval > self.minimum_eval:
            print("making plot")
            self.commit_plot(best_plot)

    def intelligent_plot(self):
        random_road = random.choice(self.world.roads)
        random_road_nodes = random_road.nodes
        if len(random_road_nodes) < 2:
            return None, 0

        # find road section to build next to
        node1_index = random.randrange(len(random_road_nodes))
        node2_index = node1_index + 1 if node1_index + 1 < len(random_road_nodes) else node1_index - 1
        node1 = random_road_nodes[node1_index]
        node2 = random_road_nodes[node2_index]

        road_id = random_road.id

        road_vector = node2 - node1
        road_direction = to_unit_vector(road_vector)

        # select spot on road to build at
        random_point_on_road = node1 + road_direction * random.randrange(max(abs(road_vector)))

        perpendicular_to_road = perpendicular(road_direction)

        offset = self.world.plot_map.rect.middle
        height = random_road.get_pixel_height(node1=node1 + offset, node2=node2 + offset,
                                              pixel=random_point_on_road + offset,
                                              world_data=self.world.world_data)
        if self.world.road_map.get(random_point_on_road) == 0:
            for i in range(-4, 5):
                if self.world.road_map.get(random_point_on_road + perpendicular_to_road * i) == 1:
                    random_point_on_road = random_point_on_road + perpendicular_to_road * i
                    break
            if self.world.road_map.get(random_point_on_road) == 0:
                return None, 0

        side = random.getrandbits(1)*2 - 1
        build_direction = side * perpendicular_to_road

        # find spot just next to the road
        road_edge = ivec2(0, 0)
        for i in range(10):
            if self.world.road_map.get(random_point_on_road + i * build_direction) == 0:
                road_edge = random_point_on_road + i * build_direction
                break
        if road_edge == ivec2(0, 0):
            # print("unable to find spot next to road")
            return None, 0

        # check how long the side of the house facing the road can be
        up_space = 0
        down_space = 0
        for i in range(0, self.max_distance_from_road):
            up_space, down_space = self.check_road_direction_plot_length(road_edge + i * build_direction, road_direction)
            if up_space + down_space >= self.minimal_house_width:
                road_edge += i * build_direction
                break

        if up_space + down_space < self.minimal_house_width:
            return None, 0

        road_direction_length = up_space + down_space + 1
        corner1 = road_edge - down_space * road_direction

        # check how "deep" the house can be in the direction away from the road
        max_build_depth = self.check_availible_plot_size(corner1, road_direction, build_direction,
                                                                    road_direction_length, self.maximal_house_depth)

        if max_build_depth < self.minimal_house_depth:
            # print("house depth too low")
            return None, 0

        best_rect = None
        best_evaluation = -math.inf

        for i in range(self.minimal_house_depth, max_build_depth):
            # total plot size
            plot_size = road_direction_length * abs(road_direction) + max_build_depth * abs(build_direction)

            # finding corner with smallest coords so we can define the rect.
            corner_offset = ivec2(0, 0)

            if min(build_direction) < 0:
                corner_offset += (plot_size - 1)*build_direction
            if min(road_direction) < 0:
                corner_offset += up_space*road_direction + down_space * road_direction

            plot_rect = Rect(corner1 + corner_offset, plot_size)

            evaluation = self.evaluate_location(plot_rect, height)

            if evaluation > best_evaluation:
                best_rect = plot_rect
                best_evaluation = evaluation

        if best_rect is None:
            return None, 0

        return Plot(best_rect, door=road_edge, road_id=road_id, height=height), best_evaluation

    def check_road_direction_plot_length(self, road_edge, road_direction):
        up_space = 0
        for i in range(1, 10):
            if not self.is_in_build_area(road_edge + road_direction * i):
                up_space = i - 1
                break

            if self.world.road_map.get(road_edge + road_direction * i) > 0 or self.world.plot_map.get(
                    road_edge + road_direction * i) > 0:
                break
            up_space = i

        down_space = 0
        for i in range(1, 10):
            if not self.is_in_build_area(road_edge - road_direction * i):
                down_space = i - 1
                break

            if self.world.road_map.get(road_edge - road_direction * i) > 0 or self.world.plot_map.get(
                    road_edge - road_direction * i) > 0:
                break
            down_space = i

        return up_space, down_space

    def check_availible_plot_size(self, start_loc, road_direction, build_direction, parallel_side_size, max_perpendicular_length):
        for i in range(1, max_perpendicular_length):
            for k in range(parallel_side_size):
                if not self.is_in_build_area(start_loc + road_direction * k + build_direction * i):
                    return i - 1
                if self.world.road_map.get(start_loc + road_direction * k + build_direction * i) or\
                        self.world.plot_map.get(start_loc + road_direction * k + build_direction*i) == 1 :
                    return i
        return max_perpendicular_length

    def collides(self, new_plot):
        sum = 0
        sum += self.world.plot_map.get_rect_sum(new_plot.rect)
        sum += self.world.road_map.get_rect_sum(new_plot.rect)
        return sum > 0

    def is_serviced(self, new_plot):
        return self.world.road_map.rect_dist_to_non_zero(new_plot.rect, self.minimum_road_dist) <= self.minimum_road_dist

    def commit_plot(self, new_plot):
        self.world.add_plot(new_plot)

    def evaluate_location(self, rect: Rect, height):
        offset_rect = Rect(offset=rect.offset + self.world.plot_map.rect.middle, size=rect.size)
        plot_size = rect.size[0]*rect.size[1]

        slope_score = -self.world.world_data.get_slope_in_rect(offset_rect) / plot_size
        water_blocks = -self.world.world_data.get_water_blocks_in_rect(offset_rect) * 0.1
        size_score = plot_size * 0.001
        height_score = - 0.5 * abs(self.world.world_data.get_average_height_in_rect(offset_rect) - height - 1)
        # print("height score: ", height_score)
        # if water_blocks > 0:
        #     # print("plot hit water :( - ", water_blocks)
        #     return -math.inf

        score = slope_score + water_blocks + size_score + height_score
        return score





        
        