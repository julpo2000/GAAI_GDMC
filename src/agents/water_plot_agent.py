import math
import random
from copy import deepcopy
from operator import itemgetter

from skimage.segmentation import flood_fill
from glm import ivec2
import numpy as np
from scipy import ndimage

from mc.map_matrix import NormalMappedMatrix
from mc.static_block_lists import FROZEN_WATER
from gdpc.vector_tools import Rect, UP
from mc.legacy_functions import sum_of_rect, to_axis_vector, find_rectangles_in_array

from util.polar_coords import PolarCoords
from .agent import Agent
from util.range import Range
from gdpc.vector_tools import perpendicular

from .plot import Plot
import matplotlib.pyplot as plt


class WaterPlotAgent(Agent):
    def __init__(self, world, wall_step: int, exact_plot_size: ivec2):
        super().__init__(world)
        self.non_buildable_area = NormalMappedMatrix(true_world_rect=self.world.build_rect)
        self.possible_rects = []

        self.exact_plot_size = exact_plot_size
        self.wall_step       = wall_step

    def step(self, n) -> None:
        if n % 3 != 0 or n < self.wall_step + 5:
            return
        self.non_buildable_area.map = deepcopy(self.world.plot_map.map)
        self.non_buildable_area.map += self.world.road_map.map
        self.non_buildable_area.map += self.world.wall_map.map
        self.non_buildable_area.map += self.world.world_data.structure_map
        self.non_buildable_area.map += self.world.water_plot_map.map

        self.non_buildable_area.map = ndimage.binary_dilation(self.non_buildable_area.map, iterations=1)

        buildable_water = np.clip(self.world.world_data.water_map - self.non_buildable_area.map, 0, 1)

        self.possible_rects = find_rectangles_in_array(buildable_water, exact_size=self.exact_plot_size) +\
                              find_rectangles_in_array(buildable_water, exact_size=ivec2(self.exact_plot_size.y, self.exact_plot_size.x))

        # only place boats if there is plenty of room for multiple boats, weighted against over-boat-population
        if len(self.possible_rects) <= (20*len(self.world.water_plots))**2:
            print("not enough water around for water plots")
            return

        # try 50 times to find a good plot
        options = []
        for i in range(50):
            new_plot, evaluation = self.find_plot()
            if new_plot:
                options.append((new_plot, evaluation))

        if len(options) == 0:
            print("was unable to find new water plot")
            return

        (best_plot, best_eval) = max(options, key=itemgetter(1))
        if best_eval > -100:
            self.commit_plot(best_plot)

    def find_plot(self):
        rect = random.choice(self.possible_rects)
        evaluation = self.evaluate_location(rect)
        height = self.world.world_data.get_average_height_in_rect(rect) - 1

        return Plot(rect, door=None, road_id=None, height=height, road_edge=None, name="boat1"), evaluation

    def commit_plot(self, new_plot: Plot):
        new_plot.generate_family_name()
        self.world.add_water_plot(new_plot)

    def evaluate_location(self, rect):
        # don't build on frozen water
        for block in rect.inner:
            if self.world.world_data.surface_blocks[block.x][block.y].id in FROZEN_WATER:
                return -math.inf

        # don't build on small pools (at least > 250 blocks of water)
        filled = flood_fill(self.world.world_data.water_map, seed_point=tuple(rect.middle), new_value=69)
        rect_locations = np.where(filled == 69)
        if len(rect_locations[0]) < 250:
            return -math.inf

        # preference for rivers
        river_score = sum_of_rect(rect, self.world.world_data.river_map)

        # preference to be closer to inhabited area
        distance_to_town_score = -self.world.road_map.point_dist_to_non_zero(rect.middle)

        # preference to stay clear of other boats
        distance_to_other_boats_score = 5*self.world.water_plot_map.point_dist_to_non_zero(rect.middle)

        score = river_score + distance_to_town_score + distance_to_other_boats_score
        return score
