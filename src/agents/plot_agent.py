import math
import random
from copy import deepcopy
from operator import itemgetter

from glm import ivec2

from gdpc.vector_tools import perpendicular
from mc.map_matrix import NormalMappedMatrix
from gdpc.vector_tools import Rect
from mc.legacy_functions import sum_of_rect, to_axis_vector
from structures import house

from agents.agent import Agent
from agents.plot import Plot, Road


class PlotAgent(Agent):
    def __init__(self, world, minimal_plot_size: ivec2, minimum_eval: float):
        super().__init__(world)
        self.minimum_road_dist = 10
        self.minimum_eval = minimum_eval

        self.max_distance_from_road = 5
        self.minimal_house_width = minimal_plot_size.x
        self.minimal_house_depth = minimal_plot_size.y
        self.maximal_house_depth = 20

        self.non_buildable_area = NormalMappedMatrix(true_world_rect=self.world.build_rect)

    def step(self, n) -> None:
        self.non_buildable_area.map = deepcopy(self.world.plot_map.map)
        self.non_buildable_area.map += self.world.road_map.map
        self.non_buildable_area.map += self.world.wall_map.map
        self.non_buildable_area.map += self.world.water_plot_map.map
        self.non_buildable_area.map += self.world.world_data.structure_map

        # try 200 times to find a good plot
        options = []
        for _ in range(200):
            new_plot, evaluation = self.intelligent_plot()
            if new_plot:
                options.append((new_plot, evaluation))

        if len(options) == 0:
            print("was unable to find new plot")
            return

        (best_plot, best_eval) = max(options, key=itemgetter(1))
        # print("best plot eval: ", best_eval)
        if best_eval > self.minimum_eval:
            best_plot.year_built = self.world.start_year + n
            print("making plot")
            self.commit_plot(best_plot)

    def intelligent_plot(self):
        random_road = random.choice(self.world.roads)

        if len(random_road.road_pieces) < 1:
            return None, 0

        random_road_piece = random.choice(random_road.road_pieces)
        if len(random_road_piece.pixels) < 10:
            return None, 0

        road_id = random_road.id

        node1 = random_road_piece.nodes[0]
        node2 = random_road_piece.nodes[1]
        road_vector = node2 - node1
        road_direction = to_axis_vector(road_vector)

        # select spot on road to build at
        random_point_on_road = random.choice(random_road_piece.pixels)

        perpendicular_to_road = perpendicular(road_direction)

        # decide which side of the road to build on
        side = random.getrandbits(1)*2 - 1
        build_direction = side * perpendicular_to_road

        # find spot just next to the road
        road_edge = ivec2(0, 0)
        for i in range(20):
            if random_point_on_road + i * build_direction in random_road_piece.pixels:
                road_edge = random_point_on_road + i * build_direction
            else:
                break
        if road_edge == ivec2(0, 0):
            # print("unable to find spot next to road")
            return None, 0

        door_location = road_edge + build_direction

        # check how long the side of the house facing the road can be
        up_space = 0
        down_space = 0
        for i in range(0, self.max_distance_from_road):
            up_space, down_space = self.check_road_direction_plot_length(door_location + i * build_direction, road_direction)
            if up_space + down_space >= self.minimal_house_width:
                door_location += i * build_direction
                break

        if up_space + down_space < self.minimal_house_width or up_space < 2 or down_space < 2:
            return None, 0

        road_direction_length = up_space + down_space + 1
        corner1 = door_location - down_space * road_direction

        # Limit the plot shape to be just right for our standard house, to improve density.
        # This size is also 1 block away from perfect for the cellular commerce buildings.
        # Explicitly depending on a specific build here is absolutely terrible, I know.
        road_direction_crop = (road_direction_length - 2*house.WALL_PROTRUSION - 1) % (house.BLOCK_LENGTH-1)
        road_direction_length -= road_direction_crop
        corner1 += road_direction_crop//2 * road_direction

        # check how "deep" the house can be in the direction away from the road
        max_build_depth = self.check_availible_plot_size(corner1, road_direction, build_direction,
                                                                    road_direction_length, self.maximal_house_depth)

        if max_build_depth < self.minimal_house_depth:
            # print("house depth too low")
            return None, 0

        height = random_road_piece.get_pixel_height(self.world.world_data, road_edge)

        best_rect = None
        best_evaluation = -math.inf

        for build_depth in range(self.minimal_house_depth, max_build_depth):
            # total plot size
            plot_size = road_direction_length * abs(road_direction) + build_depth * abs(build_direction)

            # finding corner with smallest coords so we can define the rect.
            corner_offset = ivec2(0, 0)

            if min(build_direction) < 0:
                corner_offset += (plot_size - 1) * build_direction
            if min(road_direction) < 0:
                corner_offset += (plot_size - 1) * road_direction

            plot_rect = Rect(corner1 + corner_offset, plot_size)

            evaluation = self.evaluate_location(plot_rect, height)

            if evaluation > best_evaluation:
                best_rect = plot_rect
                best_evaluation = evaluation

        if best_rect is None:
            return None, 0

        return Plot(best_rect, door=door_location, road_id=road_id, height=height, road_edge=road_edge, name="street_building"), best_evaluation

    def check_road_direction_plot_length(self, road_edge, road_direction):
        up_space = 0
        for i in range(1, 10):
            if not self.is_in_build_area(road_edge + road_direction * i):
                up_space = i - 1
                break

            if self.non_buildable_area.get(road_edge + road_direction * i) > 0:
                break
            up_space = i

        down_space = 0
        for i in range(1, 10):
            if not self.is_in_build_area(road_edge - road_direction * i):
                down_space = i - 1
                break

            if self.non_buildable_area.get(road_edge + road_direction * i) > 0:
                break
            down_space = i

        return up_space, down_space

    def check_availible_plot_size(self, start_loc, road_direction, build_direction, parallel_side_size, max_perpendicular_length):
        for i in range(1, max_perpendicular_length):
            for k in range(parallel_side_size):
                if not self.is_in_build_area(start_loc + road_direction * k + build_direction * i):
                    return i - 1
                if self.non_buildable_area.get(start_loc + road_direction * k + build_direction * i) > 0:
                    return i
        return max_perpendicular_length

    def commit_plot(self, new_plot: Plot):
        new_plot.generate_family_name()
        road: Road = self.world.roads[new_plot.road_id - 1]
        new_plot.house_number = road.n_houses
        road.n_houses += 1
        self.world.add_plot(new_plot)

    def evaluate_location(self, rect, height):
        plot_size = rect.size[0]*rect.size[1]

        slope_score = -sum_of_rect(rect, self.world.world_data.slope_map) * 5 / plot_size
        water_score = -sum_of_rect(rect, self.world.world_data.water_map) * 10 / plot_size
        size_score = plot_size * 0.002
        height_score = - 0.5 * abs(self.world.world_data.get_average_height_in_rect(rect) - height)
        # if water_blocks > 0:
        #     # print("plot hit water :( - ", water_blocks)
        #     return -math.inf

        # print("slope score: ", slope_score, ", water score: ", water_blocks, ", size_score: ", size_score, ", height score: ", height_score)
        score = slope_score + water_score + size_score + height_score
        return score
