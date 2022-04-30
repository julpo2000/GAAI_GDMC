import random
from glm import ivec2
import numpy as np
from mc.vectorUtil import Rect

from util.polar_coords import PolarCoords
from .agent import Agent
from util.range import Range
from mc.vectorUtil import to_unit_vector, perpendicular


class PlotAgent(Agent):
    def __init__(self, world, plot_size: Range, minimum_road_dist: int, search_radius: Range):
        super().__init__(world)
        self.plot_size = plot_size
        self.minimum_road_dist = minimum_road_dist
        self.plots = []
        self.search_radius = search_radius

        self.max_distance_from_road = 5
        self.minimal_house_width = 10
        self.minimal_house_depth = 10
        self.maximal_house_depth = 20

    def step(self) -> None:
        # try 20 times to find a good plot
        new_plot = None
        for i in range(20):
            new_plot = self.intelligent_plot()
            if new_plot:
                break
        if new_plot is None:
            print("was unable to find new plot")
            return
        if self.collides(new_plot):
            return
        if not self.is_serviced(new_plot):
            return

        self.commit_plot(new_plot)

    def random_plot(self):
        plot_size_x = random.randint(self.plot_size.min, self.plot_size.max)
        plot_size_y = random.randint(self.plot_size.min, self.plot_size.max)
        plot_size = ivec2(plot_size_x, plot_size_y)
        plot_center = self.random_start_point()
        plot_start = plot_center - plot_size / 2
        return Rect(plot_start, plot_size)

    def intelligent_plot(self):
        random_road_nodes = random.choice(self.world.road_agents).nodes
        if len(random_road_nodes) < 2:
            return

        # find road section to build next to
        node1_index = random.randrange(len(random_road_nodes))
        node2_index = node1_index + 1 if node1_index + 1 < len(random_road_nodes) else node1_index - 1
        node1 = random_road_nodes[node1_index]
        node2 = random_road_nodes[node2_index]

        road_vector = node2 - node1
        road_direction = to_unit_vector(road_vector)

        # select spot on road to build at
        random_point_on_road = node1 + road_direction * random.randrange(max(abs(road_vector)))

        if self.world.road_map.get(random_point_on_road) == 0:
            print("point was not on road :(")
            return

        perpendicular_to_road = perpendicular(road_direction)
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
            return

        # check how long the side of the house facing the road can be
        up_space = 0
        down_space = 0
        for i in range(self.max_distance_from_road):
            road_edge += i * build_direction
            up_space, down_space = self.check_road_direction_plot_length(road_edge, road_direction)
            if up_space + down_space >= self.minimal_house_width:
                break
            # print("road not straight enough")
            return

        road_direction_length = up_space + down_space
        corner1 = road_edge - down_space * road_direction

        # check how "deep" the house can be in the direction away from the road
        anti_road_direction_length = self.check_availible_plot_size(corner1, road_direction, build_direction,
                                                                    road_direction_length, self.maximal_house_depth)

        if anti_road_direction_length < self.minimal_house_depth:
            # print("house depth too low")
            return

        # total plot size
        plot_size = road_direction_length * abs(road_direction) + anti_road_direction_length * abs(build_direction)
        print("plot size: ", plot_size)

        # finding corner with smallest coords so we can define the rect.
        bottom_left_corner = road_edge
        if min(build_direction) < 0:
            bottom_left_corner += plot_size*build_direction
        if min(road_direction) < 0:
            bottom_left_corner += up_space*road_direction

        return Rect(bottom_left_corner, plot_size)

    def check_road_direction_plot_length(self, road_edge, road_direction):
        up_space = 0
        for i in range(1, 10):
            if self.world.road_map.get(road_edge + road_direction * i) == 1 or self.world.plot_map.get(
                    road_edge + road_direction * i) == 1:
                break
            up_space = i

        down_space = 0
        for i in range(1, 10):
            if self.world.road_map.get(road_edge - road_direction * i) == 1 or self.world.plot_map.get(
                    road_edge - road_direction * i) == 1:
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

    def random_start_point(self) -> ivec2:
        random_road = random.choice(self.world.road_agents).nodes
        random_node = random.choice(random_road)
        theta = np.random.uniform()
        r = random.randint(self.search_radius.min, self.search_radius.max)
        point = random_node + ivec2(PolarCoords(r, theta).to_cartesian())
        return point

    def collides(self, new_plot):
        sum = 0
        sum += self.world.plot_map.get_rect_sum(new_plot)
        sum += self.world.road_map.get_rect_sum(new_plot)
        return sum > 0

    def is_serviced(self, new_plot):
        return self.world.road_map.rect_dist_to_non_zero(new_plot, self.minimum_road_dist) <= self.minimum_road_dist

    def commit_plot(self, new_plot):
        self.plots.append(new_plot)
        self.world.plot_map.set_rect(new_plot, 1)



        
        