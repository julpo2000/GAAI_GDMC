import math
import random
from copy import deepcopy
from operator import itemgetter

from skimage.segmentation import flood_fill
from glm import ivec2
import numpy as np
from scipy import ndimage

from agents.wall_agent import WALL_STEP
from mc.map_matrix import NormalMappedMatrix
from mc.static_block_lists import FROZEN_WATER
from mc.vectorUtil import Rect, sum_of_rect, UP, find_rectangles_in_array

from util.polar_coords import PolarCoords
from .agent import Agent
from util.range import Range
from mc.vectorUtil import to_basis_vector, perpendicular

from .plot import Plot
import matplotlib.pyplot as plt


import matplotlib.pyplot as plt


class ExtraBuildingsPlotAgent(Agent):
    def __init__(self, world, exact_plot_size: ivec2):
        super().__init__(world)
        self.non_buildable_area = NormalMappedMatrix(true_world_rect=self.world.build_rect)
        self.possible_rects = []

        self.exact_plot_size = exact_plot_size

    def step(self, n) -> None:
        if n % 10 != 0 or n < WALL_STEP + 1:
            return
        self.non_buildable_area.map = deepcopy(self.world.plot_map.map)
        self.non_buildable_area.map += self.world.road_map.map
        self.non_buildable_area.map += self.world.wall_map.map
        self.non_buildable_area.map += self.world.water_plot_map.map
        self.non_buildable_area.map += self.world.world_data.structure_map
        self.non_buildable_area.map += self.world.world_data.water_map

        buildable_area = 1 - np.clip(self.non_buildable_area.map, 0, 1)
        small_slope_area = np.clip(deepcopy(self.world.world_data.slope_map), 0, 0.9)
        small_slope_area[small_slope_area < 0.15] = 1
        small_slope_area[small_slope_area < 1] = 0

        flat_buildable_area = buildable_area * small_slope_area

        self.possible_rects = find_rectangles_in_array(flat_buildable_area, exact_size=self.exact_plot_size) +\
                              find_rectangles_in_array(flat_buildable_area, exact_size=self.exact_plot_size.yx)

        if len(self.possible_rects) < 1:
            print("no spots for extra buildings left")
            return

        # try 100 times to find a good plot
        options = []
        for i in range(100):
            new_plot, evaluation = self.find_plot()
            if new_plot:
                options.append((new_plot, evaluation))

        if len(options) == 0:
            print("was unable to find new extra buildings plot")
            return

        (best_plot, best_eval) = max(options, key=itemgetter(1))
        self.commit_plot(best_plot)

    def find_plot(self):
        rect = random.choice(self.possible_rects)
        evaluation = self.evaluate_location(rect)
        height = self.world.world_data.get_average_height_in_rect(rect)

        return Plot(rect, door=None, road_id=None, height=height, road_edge=None), evaluation

    def commit_plot(self, new_plot):
        self.world.add_extra_plot(new_plot)

    def evaluate_location(self, rect):

        # preference to be on flat terrain
        flatness_score = -sum_of_rect(rect, self.world.world_data.slope_map)

        score = flatness_score
        return score



