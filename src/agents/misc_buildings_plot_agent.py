import math
import random
from copy import deepcopy
from operator import itemgetter
from glm import ivec2
import numpy as np
from agents.wall_agent import WALL_STEP
from mc.map_matrix import NormalMappedMatrix
from mc.vectorUtil import Rect, sum_of_rect, UP, find_rectangles_in_array
from .agent import Agent
from .plot import Plot


class MiscBuildingsPlotAgent(Agent):
    def __init__(self, world, exact_plot_size: ivec2, plot_name: str, start_step: int = WALL_STEP, every_n_steps: int = 5,
                 inside_wall_only: bool = False, outside_wall_only: bool = False, water_only: bool = False, max_buildings: int = math.inf,
                 flat_only: bool = False, min_slope_eval: float = -math.inf, custom_eval_func=None):
        super().__init__(world)
        self.non_buildable_area = NormalMappedMatrix(true_world_rect=self.world.build_rect)
        self.possible_rects = []

        self.exact_plot_size = exact_plot_size
        self.plot_name = plot_name

        self.start_step = start_step
        self.every_n_steps = every_n_steps
        self.max_buildings = max_buildings

        self.inside_wall_only = inside_wall_only
        self.outside_wall_only = outside_wall_only
        self.water_only = water_only
        self.flat_only = flat_only
        self.min_slope_eval = min_slope_eval
        self.custom_eval_func = custom_eval_func

    def step(self, n) -> None:
        if n % self.every_n_steps != 0 or n < self.start_step:
            return

        current_amount = len([x for x in self.world.misc_plots if x.name == self.plot_name])
        if current_amount >= self.max_buildings:
            return

        self.non_buildable_area.map = deepcopy(self.world.plot_map.map)
        self.non_buildable_area.map += self.world.road_map.map
        self.non_buildable_area.map += self.world.wall_map.map
        self.non_buildable_area.map += self.world.water_plot_map.map
        self.non_buildable_area.map += self.world.world_data.structure_map

        if not self.water_only:
            self.non_buildable_area.map += self.world.world_data.water_map
            buildable_area = 1 - np.clip(self.non_buildable_area.map, 0, 1)
        else:
            buildable_area = self.world.world_data.water_map - np.clip(self.non_buildable_area.map, 0, 1)

        if self.inside_wall_only:
            buildable_area *= self.world.walled_in_map.map
        if self.outside_wall_only:
            buildable_area *= (1 - self.world.walled_in_map.map)

        if self.flat_only:
            small_slope_area = np.clip(deepcopy(self.world.world_data.slope_map), 0, 0.9)
            small_slope_area[small_slope_area < 0.15] = 1
            small_slope_area[small_slope_area < 1] = 0
            buildable_area *= small_slope_area.astype(int)

        # find all possible rects, also all rotated rects if it is not a square
        self.possible_rects = find_rectangles_in_array(buildable_area, exact_size=self.exact_plot_size)
        if self.exact_plot_size != self.exact_plot_size.yx:
            self.possible_rects += find_rectangles_in_array(buildable_area, exact_size=self.exact_plot_size.yx)

        # no possible placements left
        if len(self.possible_rects) < 1:
            print("no spots for ", self.plot_name, " left")
            return

        # try 100 times to find a good plot
        options = []
        for i in range(100):
            new_plot, evaluation = self.find_plot()
            if new_plot:
                options.append((new_plot, evaluation))

        if len(options) == 0:
            print("was unable to find new", self.plot_name, "plot")
            return

        (best_plot, best_eval) = max(options, key=itemgetter(1))
        if best_eval > self.min_slope_eval:
            self.commit_plot(best_plot)

    def find_plot(self):
        rect = random.choice(self.possible_rects)

        evaluation = self.slope_eval_location(rect)
        if evaluation < self.min_slope_eval:
            return None, None

        if self.custom_eval_func is not None:
            evaluation = self.custom_eval_func(self, rect)

            if evaluation == -math.inf:
                return None, None

        height = self.world.world_data.get_average_height_in_rect(rect)

        return Plot(rect, door=None, road_id=None, height=height, road_edge=None, name=self.plot_name), evaluation

    def commit_plot(self, new_plot):
        self.world.add_misc_plot(new_plot)

    def slope_eval_location(self, rect):
        # preference to be on flat terrain
        flatness_score = -sum_of_rect(rect, self.world.world_data.slope_map) / rect.area
        return flatness_score



